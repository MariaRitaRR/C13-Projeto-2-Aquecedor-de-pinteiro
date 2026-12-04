# Controle Fuzzy de Temperatura de um Pinteiro

Projeto 2 da disciplina **C213 – Sistemas Embarcados** (Inatel, 2026).

Controlador fuzzy Mamdani que regula a temperatura de um pinteiro aquecido por uma lâmpada (campânula). O controlador e o modelo térmico rodam em um **ESP32 simulado no Wokwi**. O ESP32 se comunica por **MQTT** com um **dashboard no Node-RED**, que permite trocar o setpoint, simular perturbações na temperatura ambiente e gravar os dados de cada teste em CSV.

**Integrantes:** Julia Alves Alvarenga Pereira, Maria Rita Raposo Rosa e Raissa Rodrigues de Souza

- Relatório: [`relatorio/Controle_Fuzzy_de_Temperatura_de_um_Pinteiro_com_ESP32_e_Monitoramento_via_MQTT__3_.pdf`](relatorio/Controle_Fuzzy_de_Temperatura_de_um_Pinteiro_com_ESP32_e_Monitoramento_via_MQTT__3_.pdf)
- Simulação no Wokwi: https://wokwi.com/projects/482067684419435521
- Vídeo de apresentação: https://youtu.be/XVQXDARiPAQ?si=-LsYPfZ4Ml-7GywT

---

## Como funciona

```
Dashboard (Node-RED)  ──cmd/...──▶  broker.hivemq.com  ──▶  ESP32 (Wokwi)
        ▲                                                     │
        └──────────── dados / estado / status ◀───────────────┘
                                                  controlador fuzzy + planta
```

A cada amostra (Ts = 1 s), o ESP32 executa:

`leitura()` → `fuzzificar()` → `inferir()` → `defuzzificar()` → `atuar()` → `publicar()` → `atualizarPlanta()`

Não há sensor físico: a temperatura calculada pelo modelo da planta em `atualizarPlanta()` é lida no ciclo seguinte por `leitura()` como se fosse a medição de um sensor ideal, sem ruído nem atraso.

### Planta

Modelo discreto de primeira ordem:

```
T[k] = a·T[k−1] + b·u[k] + (1 − a)·Tamb      a = 0,90   b = 0,024   Tamb = 20 °C
```

O ganho `b` foi calibrado para que o SP2 (32 °C) seja mantido com 50% de potência. Em regime, `T = Tamb + 0,24·u`.

### Controlador

| Item | Valor |
|---|---|
| Tipo | Fuzzy Mamdani, estrutura PD |
| Entradas | erro `e = SP − T` (−11 a +15 °C) e variação do erro `Δe` (−2,5 a +2,5 °C/amostra) |
| Saída | potência da lâmpada `u` (0 a 100%) |
| Termos | NG, NP, Z, PP, PG (entradas) e MB, B, M, A, MA (saída) |
| Regras | 25 (matriz 5×5) |
| Inferência | mínimo (E) e máximo (agregação) |
| Defuzzificação | centroide discreto, passo de 0,5% |

### Setpoints

| Setpoint | Temperatura |
|---|---|
| SP1 | 29 °C |
| SP2 | 32 °C |
| SP3 | 35 °C |

---

## Estrutura do repositório

```
├── relatorio/           relatório final em PDF
├── wokwi_simulacao/     código do ESP32 (sketch.ino), circuito (diagram.json) e bibliotecas
├── dashboard/           fluxo do Node-RED e contrato dos tópicos MQTT
├── dados/               CSVs gravados pelo dashboard, um por teste
├── graficos/            scripts Python que geram os gráficos do relatório
└── imagens/             gráficos gerados e prints do dashboard
```

---

## Como executar

### 1. Simulação do ESP32

Abra o [projeto no Wokwi](https://wokwi.com/projects/482067684419435521) e clique em **Start**. As bibliotecas PubSubClient e ArduinoJson são instaladas automaticamente (`libraries.txt`).

Para recriar o projeto do zero, crie um projeto ESP32 no Wokwi e copie os arquivos da pasta `wokwi_simulacao/`.

O código também traz duas funções de teste, que não são chamadas no `loop()`: `testarFuzzificacao()` confere os graus de pertinência e `testarInferencia()` confere a cadeia completa, usada para validar a defuzzificação (Tabela 4 do relatório). Para usá-las, chame-as no `setup()`.

### 2. Dashboard no Node-RED

1. Instale o Node-RED e o pacote **node-red-dashboard** (menu → *Gerenciar paleta* → *Instalar*).
2. Importe `dashboard/fluxo_dashboard_c13.json` (menu → *Importar*).
3. No nó **Preparar linha CSV**, ajuste a constante `PASTA` para o caminho da pasta `dados/` do repositório na sua máquina.
4. Clique em **Implementar** e abra o dashboard em `http://localhost:1880/ui`.

Os tópicos MQTT estão descritos em `dashboard/contrato_mqtt_dashboard.md`. Todos usam o prefixo `inatel/2026/c13/campanula/`:

| Tópico | Direção | Conteúdo |
|---|---|---|
| `cmd/sp1`, `cmd/sp2`, `cmd/sp3` | Dashboard → ESP32 | valores dos setpoints (20 a 40 °C) |
| `cmd/sp_ativo` | Dashboard → ESP32 | setpoint ativo (1, 2 ou 3) |
| `cmd/tamb` | Dashboard → ESP32 | temperatura ambiente (20 a 25 °C) |
| `dados` | ESP32 → Dashboard | JSON com `k`, `sp`, `temp`, `e`, `de`, `u`, `tamb` |
| `estado` | ESP32 → Dashboard | configuração aplicada pelo ESP32 |
| `status` | ESP32 → Dashboard | `online` / `offline` (Last Will) |

Valores fora das faixas são ignorados pelo ESP32.

> Os comandos são publicados com *retain*. Antes de um teste oficial, confira se os setpoints estão em 29/32/35 °C e a Tamb em 20 °C.

### 3. Gráficos

```bash
pip install numpy matplotlib
python graficos/graficos_resultados.py
python graficos/plot_casos_apendice.py
python graficos/func_pertinencia.py
python graficos/exemplo_centroide.py
```

Os scripts leem os CSVs de `dados/` e salvam as figuras em `imagens/`. O `graficos_resultados.py` identifica cada teste pelo conteúdo do CSV (setpoint final e mudança de Tamb), então a pasta `dados/` deve ter um único arquivo por teste.

---

## Dados dos testes

| Arquivo | Teste |
|---|---|
| `dados/teste_sp1_29C.csv` | SP1 = 29 °C, partindo de 20 °C |
| `dados/teste_sp2_32C.csv` | SP2 = 32 °C, partindo de 20 °C |
| `dados/teste_sp3_35C.csv` | SP3 = 35 °C, partindo de 20 °C |
| `dados/teste_perturbacao_tamb25.csv` | SP2 ativo, Tamb de 20 para 25 °C em k = 43 |

Colunas: `k;sp;temp;e;de;u;tamb` (separador `;`, Ts = 1 s).

---

## Resultados

| Setpoint | Tempo de acomodação (±2%) | Sobressinal | Erro em regime |
|---|---|---|---|
| 29 °C | 11 s | 0% | −0,41 °C |
| 32 °C | 13 s | 0% | 0,00 °C |
| 35 °C | 18 s | 0% | +0,41 °C |

No teste de perturbação (Tamb de 20 para 25 °C com SP2 ativo), o controlador reduziu a potência de 50% para 32,28% e a temperatura se estabilizou em 32,75 °C. Sem controle, com a lâmpada fixa em 50%, ela iria para 37 °C.

O erro em regime nos SP1 e SP3 é esperado, já que o controlador é do tipo PD e não tem ação integral.