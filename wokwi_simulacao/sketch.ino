/*
  C213 - Projeto 2 | Julia, Maria Rita e Raissa

  Controle fuzzy de temperatura de um pinteiro aquecido por uma campânula (lâmpada),
  com o ESP32 simulado no Wokwi. O mesmo ESP32 roda o modelo térmico do pinteiro
  e o controlador fuzzy, e a cada segundo publica temperatura, erro, variação do
  erro e potência no broker MQTT público (HiveMQ).

  Pelo MQTT também é possível configurar os três setpoints, escolher o setpoint
  ativo e ajustar a temperatura ambiente (perturbação).
*/

#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>

// Etapa de configuração
const char* BROKER = "broker.hivemq.com";
const char* PREFIXO = "inatel/2026/c13/campanula/";
const unsigned long TS_MS = 1000;   // período de amostragem (Ts = 1 s)

const float A = 0.90;    // inércia
const float B = 0.024;   // ganho do atuador

// funções de pertinência
//                               NG                NP             Z           PP           PG
const float MF_E[5][4]  = {{-11,-11,-2,-1},   {-2,-1,-1,0},  {-1,0,0,1},  {0,1,1,2},  {1,2,15,15}};
const float MF_DE[5][4] = {{-2.5,-2.5,-2,-1}, {-2,-1,-1,0},  {-1,0,0,1},  {0,1,1,2},  {1,2,2.5,2.5}};

float muE[5], muDE[5];

//                            MB            B               M                A                MA
const float MF_U[5][4] = {{0,0,0,25},  {0,25,25,50},  {25,50,50,75},  {50,75,75,100},  {75,100,100,100}};

//termos de saída
enum { U_MB, U_B, U_M, U_A, U_MA };

// Tabela de regras
const int REGRAS[5][5] = {
  //  Δe:  NG     NP     Z      PP     PG
  /*NG*/ {U_MB,  U_MB,  U_MB,  U_B,   U_M },
  /*NP*/ {U_MB,  U_MB,  U_B,   U_M,   U_A },
  /*Z */ {U_MB,  U_B,   U_M,   U_A,   U_MA},
  /*PP*/ {U_B,   U_M,   U_A,   U_MA,  U_MA},
  /*PG*/ {U_M,   U_A,   U_MA,  U_MA,  U_MA}
};

float forca[5]; //vetor com a % de ativação de cada um na saída

float trapezio(float x, float a, float b, float c, float d ){
  if (x < a || x > d) return 0; //fora da funcao
  if (x >= b && x <= c) return 1; //no topo
  if (x < b) return (x - a) / (b - a); //subindo
  return (d - x) / (d - c); //descendo
}


String topico(const char* sufixo){
  return String (PREFIXO) + sufixo;
}

// arredonda para 2 casas decimais (só para publicar)
double arred2(float x){
  return round(x * 100.0) / 100.0;
}

//Estado do Sistema
float sp[3] = {29, 32, 35};
int spAtivo = 1;
float temp = 20, tamb = 20, u = 0;
float e = 0, eAnterior = 0, de = 0;
unsigned long k = 0;

WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);

// funções
void atualizarPlanta(){
  temp = A*temp + B*u + (1 - A)*tamb;

}
void leitura(){
  float spAtual = sp[spAtivo];
  e = spAtual - temp;
  if (k == 0){
    eAnterior = e; // evita um Δe gigante na primeira amostra
  }
  de = e - eAnterior;
  eAnterior = e;
}
void fuzzificar(){
  float eSat  = constrain(e,  -11, 15);
  float deSat = constrain(de, -2.5, 2.5);

  for (int i = 0; i < 5; i++){
    muE[i]  = trapezio(eSat,  MF_E[i][0],  MF_E[i][1],  MF_E[i][2],  MF_E[i][3]);
    muDE[i] = trapezio(deSat, MF_DE[i][0], MF_DE[i][1], MF_DE[i][2], MF_DE[i][3]);
  }
}
void inferir(){
  for (int s = 0; s < 5; s++){
    forca[s] = 0;
  }

  for (int i = 0; i < 5; i++){ //erro
    for (int j = 0; j < 5; j++){ //variação do erro
      float w = fminf(muE[i], muDE[j]); // "SE e é X E Δe é Y" -> mínimo
      int s = REGRAS[i][j];             // "ENTÃO u é Z"
      forca[s] = fmax(forca[s], w);     // várias regras no mesmo termo -> máximo
    }
  }
}
void defuzzificar(){
  float num = 0, den = 0;

  for (int n = 0; n <= 200; n++){  // u de 0 a 100% em passos de 0,5%
    float x = n * 0.5;
    float mu = 0;
    for (int s = 0; s < 5; s++){
      float corte = fminf(forca[s], trapezio(x, MF_U[s][0], MF_U[s][1], MF_U[s][2], MF_U[s][3]));
      mu = fmaxf(mu, corte);
    }
    num += x * mu;
    den += mu;
  }

  if (den > 0) u = num / den;
}
void atuar(){
  u = constrain(u, 0, 100);
}
void publicar(){
  JsonDocument doc;
  doc["k"] = k;
  doc["sp"] = sp[spAtivo];
  doc["temp"] = arred2(temp);
  doc["e"] = arred2(e);
  doc["de"] = arred2(de);
  doc["u"] = arred2(u);
  doc["tamb"] = arred2(tamb);

  char buffer[200];
  serializeJson(doc, buffer);
  mqtt.publish(topico("dados").c_str(), buffer);
  Serial.printf("k=%3lu | T=%6.2f | e=%6.2f | de=%6.2f | u=%6.2f\n", k, temp, e, de, u);
}

//conectar com wifi e mqtt
void conectarWiFi(){
  Serial.print("Conectando ao wifi ");
  WiFi.begin("Wokwi-GUEST", "", 6); //sem senha canal 6

  while (WiFi.status()!= WL_CONNECTED){
    delay(250);
    Serial.print(".");
  }

  Serial.println(" conectado!");
  Serial.println("IP: ");
  Serial.println(WiFi.localIP());
}
void conectarMQTT(){
  while (!mqtt.connected()){
    String id = "campanula-esp32-" + String(esp_random(), HEX);
    Serial.print("Conectando ao broker... ");

    if (mqtt.connect(id.c_str(), topico("status").c_str(), 1, true, "offline")){
      Serial.println("conectado!");
      mqtt.publish(topico("status").c_str(), "online", true);   // retain
      mqtt.subscribe(topico("cmd/#").c_str());                  // todos os comandos
      publicarEstado();
    } else {
      Serial.print("falhou, rc=");
      Serial.print(mqtt.state());
      Serial.println(" | tentando de novo em 2 s");
      delay(2000);
    }
  }
}


void publicarEstado(){
  JsonDocument doc;
  doc["sp1"] = sp[0];
  doc["sp2"] = sp[1];
  doc["sp3"] = sp[2];
  doc["sp_ativo"] = spAtivo + 1;
  doc["tamb"] = arred2(tamb);

  char buffer[128];
  serializeJson(doc, buffer);
  mqtt.publish(topico("estado").c_str(), buffer, true);
}

void callback(char* topicoRecebido, byte* payload, unsigned int tamanho){

  //copiar o payload para uma String
  String msg;
  for (unsigned int i = 0; i < tamanho; i++){
    msg += (char)payload[i];
  }
  String t = String (topicoRecebido);
  float valor = msg.toFloat();

  Serial.print("Recebido [" + t + "] = ");
  Serial.println(msg);

  //aplicar o comando
  if (t == topico("cmd/sp1") && valor >= 20 && valor <= 40) sp[0] = valor;
  else if (t == topico("cmd/sp2") && valor >= 20 && valor <= 40) sp[1] = valor;
  else if (t == topico("cmd/sp3") && valor >= 20 && valor <= 40) sp[2] = valor;
  else if( t == topico("cmd/sp_ativo")){
    int n = msg.toInt();
    if(n>=1 && n <= 3) spAtivo = n -1;
    else return;
  }
  else if (t == topico("cmd/tamb") && valor >= 20 && valor <= 25) tamb = valor; // perturbação
  else {
    Serial.println(" -> ignorado (tópico desconhecido ou valor fora da faixa)");
    return;
  }
  //confirmação com o dashboard
  publicarEstado();
}

// testes usados durante o desenvolvimento (não são chamados no loop; para usar, chamar no setup)
// confere os graus de pertinência para valores conhecidos de e e Δe
void testarFuzzificacao(){
  float testes[] = {0.5, -1.5, 1.2, 20, -0.46};
  for (float x : testes){
    e = x; de = x;
    fuzzificar();
    Serial.printf("x=%6.2f | e: %.2f %.2f %.2f %.2f %.2f | de: %.2f %.2f %.2f %.2f %.2f\n", x,
      muE[0], muE[1], muE[2], muE[3], muE[4], muDE[0], muDE[1], muDE[2], muDE[3], muDE[4]);
  }
  e = 0; de = 0;
}

// confere a cadeia completa (fuzzificação, inferência e defuzzificação): gerou a Tabela 4 do relatório
void testarInferencia(){
  float casos[][2] = {{0, 0}, {0.5, 0}, {20, 0}, {-20, 0}};
  for (auto& c : casos){
    e = c[0]; de = c[1];
    fuzzificar(); inferir(); defuzzificar();
    Serial.printf("e=%6.2f de=%5.2f -> u=%.2f%%\n", e, de, u);
  }
  e = 0; de = 0; u = 0;
}

void setup(){
  Serial.begin(115200);
  conectarWiFi();
  mqtt.setServer(BROKER, 1883);
  mqtt.setCallback(callback);
  mqtt.setKeepAlive(60);
}

void loop(){
  if (!mqtt.connected()){
    Serial.print("Conexão caiu, rc=");
    Serial.println(mqtt.state());
    conectarMQTT();
  }
  mqtt.loop();

  static unsigned long ultimo = 0;
  if (millis() - ultimo >= TS_MS){
    ultimo = millis();

    leitura();         // lê T[k] e calcula e, Δe
    fuzzificar();
    inferir();
    defuzzificar();
    atuar();           // satura u[k]
    publicar();        // publica T[k], e[k], u[k], todos do mesmo instante
    atualizarPlanta(); // calcula T[k+1]

    k++;
  }
}