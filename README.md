# Controle Fuzzy de Temperatura de um Pinteiro

Projeto 2 da disciplina **C213 – Sistemas Embarcados** (Inatel, 2026).

Controlador fuzzy Mamdani que regula a temperatura de um pinteiro aquecido por uma lâmpada (campânula). O controlador e o modelo térmico rodam em um **ESP32 simulado no Wokwi**. O ESP32 se comunica por **MQTT** com um **dashboard no Node-RED**, que permite trocar o setpoint, simular perturbações na temperatura ambiente e gravar os dados de cada teste em CSV.

**Integrantes:** Julia, Maria Rita e Raissa

- Simulação no Wokwi: https://wokwi.com/projects/482067684419435521
- Vídeo de apresentação: *[link a inserir]*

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
├── wokwi_simulacao/     código do ESP32 (sketch.ino), circuito (diagram.json) e bibliotecas
├── dashboard/           fluxo do Node-RED e contrato dos tópicos MQTT
├── dados/               CSVs gravados pelo dashboard, um por teste
├── graficos/            scripts Python que geram os gráficos do relatório
└── imagens/             gráficos gerados
```

---

## Como executar

### 1. Simulação do ESP32

Abra o [projeto no Wokwi](https://wokwi.com/projects/482067684419435521) e clique em **Start**. As bibliotecas PubSubClient e ArduinoJson são instaladas automaticamente (`libraries.txt`).

Para recriar o projeto do zero, crie um projeto ESP32 no Wokwi e copie os arquivos da pasta `wokwi_simulacao/`.

### 2. Dashboard no Node-RED

1. Instale o Node-RED e o pacote **node-red-dashboard** (menu → *Gerenciar paleta* → *Instalar*).
2. Importe `dashboard/fluxo_dashboard_c13.json` (menu → *Importar*).
3. Ajuste o caminho da pasta `dados/` no fluxo para o local do repositório na sua máquina.
4. Clique em **Implementar** e abra o dashboard em `http://localhost:1880/ui`.

Os tópicos MQTT estão descritos em `dashboard/contrato_mqtt_dashboard.md`. Todos usam o prefixo `inatel/2026/c13/campanula/`:

| Tópico | Direção | Conteúdo |
|---|---|---|
| `cmd/sp1`, `cmd/sp2`, `cmd/sp3` | Dashboard → ESP32 | valores dos setpoints (°C) |
| `cmd/sp_ativo` | Dashboard → ESP32 | setpoint ativo (1, 2 ou 3) |
| `cmd/tamb` | Dashboard → ESP32 | temperatura ambiente (20 a 25 °C) |
| `dados` | ESP32 → Dashboard | JSON com `k`, `sp`, `temp`, `e`, `de`, `u`, `tamb` |
| `estado` | ESP32 → Dashboard | configuração aplicada pelo ESP32 |
| `status` | ESP32 → Dashboard | `online` / `offline` (Last Will) |

> Os comandos são publicados com *retain*. Antes de um teste oficial, confira se os setpoints estão em 29/32/35 °C e a Tamb em 20 °C.

### 3. Gráficos

```bash
pip install numpy matplotlib
python graficos/graficos_resultados.py
python graficos/plot_casos_apendice.py
python graficos/func_pertinencia.py
python graficos/exemplo_centroide.py
```

Os scripts leem os CSVs de `dados/` e salvam as figuras em `imagens/`.

---

## Resultados

| Setpoint | Tempo de acomodação (±2%) | Sobressinal | Erro em regime |
|---|---|---|---|
| 29 °C | 11 s | 0% | −0,41 °C |
| 32 °C | 13 s | 0% | 0,00 °C |
| 35 °C | 18 s | 0% | +0,41 °C |

No teste de perturbação (Tamb de 20 para 25 °C com SP2 ativo), o controlador reduziu a potência de 50% para 32,28% e a temperatura se estabilizou em 32,75 °C. Sem controle, com a lâmpada fixa em 50%, ela iria para 37 °C.

O erro em regime nos SP1 e SP3 é esperado, já que o controlador é do tipo PD e não tem ação integral.