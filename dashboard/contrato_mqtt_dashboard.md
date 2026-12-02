# Contrato MQTT — Dashboard (4.9) e Resultados (4.10)

**Trabalho Final C13 — Controle fuzzy do aquecedor de pinteiro**

## Broker

| | |
|---|---|
| Endereço | `broker.hivemq.com` |
| Porta | `1883` (sem login) |
| Reserva | `test.mosquitto.org` (se o HiveMQ cair) |

> Cada cliente precisa de um **client ID único**, senão o broker derruba um deles. No Node-RED, deixe o campo Client ID **vazio** para ele gerar um aleatório.

**Prefixo dos tópicos:** `inatel/2026/c13/campanula/`

Exemplo de tópico completo: `inatel/2026/c13/campanula/cmd/sp1`

## Tópicos

| Tópico | Direção | Conteúdo | Retain | Quando |
|---|---|---|---|---|
| `cmd/sp1` | Dashboard → ESP | número em °C (ex.: `29`) | sim | ao alterar |
| `cmd/sp2` | Dashboard → ESP | número em °C (ex.: `32`) | sim | ao alterar |
| `cmd/sp3` | Dashboard → ESP | número em °C (ex.: `35`) | sim | ao alterar |
| `cmd/sp_ativo` | Dashboard → ESP | `1`, `2` ou `3` | sim | ao trocar |
| `cmd/tamb` | Dashboard → ESP | número em °C, de 20 a 25 (perturbação) | sim | ao alterar |
| `dados` | ESP → Dashboard | JSON da amostra | não | a cada amostra |
| `estado` | ESP → Dashboard | JSON da configuração aplicada | sim | quando mudar |
| `status` | ESP → Dashboard | `online` / `offline` (Last Will) | sim | ao conectar/cair |

## JSON do tópico `dados`

```json
{"k": 152, "sp": 32.0, "temp": 31.62, "e": 0.38, "de": -0.05, "u": 51.4, "tamb": 20.0}
```

| Campo | Significado | Unidade |
|---|---|---|
| `k` | número da amostra (eixo do tempo) | — |
| `sp` | setpoint ativo | °C |
| `temp` | temperatura da planta | °C |
| `e` | erro | °C |
| `de` | variação do erro | °C/amostra |
| `u` | potência da lâmpada | % |
| `tamb` | temperatura ambiente | °C |

Números sem aspas, com ponto decimal e arredondados em 2 casas (o Node-RED já lê como número).

## JSON do tópico `estado`

```json
{"sp1": 29, "sp2": 32, "sp3": 35, "sp_ativo": 2, "tamb": 20.0}
```

É a confirmação de que o ESP aplicou o comando. O dashboard deve mostrar esses valores (o que está valendo no ESP), e não só o que foi digitado.

## Valores e faixas (para widgets, eixos e gauges)

**Setpoints padrão:** SP1 = 29 °C · SP2 = 32 °C · SP3 = 35 °C

**Limite dos SPs:** aceitar só de 20 a 40 °C (o ESP também ignora valores fora disso).

| Variável | Faixa |
|---|---|
| Temperatura (`temp`) | 20 a 40 °C |
| Potência (`u`) | 0 a 100 % |
| Erro (`e`) | −11 a +15 °C |
| Variação do erro (`de`) | −2,5 a +2,5 °C/amostra |
| Temperatura ambiente (`tamb`) | 20 a 25 °C |

**Convenção de sinal:** `e = SP − T`

- erro positivo → pinteiro frio (precisa aquecer)
- erro negativo → pinteiro quente (precisa reduzir)

> As faixas vêm da Tabela 1 (4.2) e da 4.5. Se a faixa de temperatura mudar, eu aviso.

## Para a 4.10 (resultados)

**Ts (tempo de uma amostra): 1 s** — cada mensagem do tópico `dados` corresponde a 1 s de simulação.

- Usar **`k × Ts`** como eixo do tempo nos gráficos e nas métricas, e não o relógio do computador: o Wokwi às vezes roda abaixo do tempo real.
- Gravar o tópico `dados` em **CSV**, **um arquivo por teste**, para calcular tempo de acomodação, sobressinal e erro em regime nos três SPs.
- Rodar cada SP **a partir do repouso** (reiniciar a simulação em 20 °C) ou **a partir do regime anterior já estabilizado**, para as métricas ficarem comparáveis.
- Os dados oficiais precisam vir do **ESP32 no Wokwi** (controlador fuzzy). O "ESP32 Virtual" do Node-RED usa outra lei de controle e deve ficar **desabilitado** nos testes oficiais e no vídeo.

## Testes antes da integração

Dá para usar o **MQTT Explorer**: eu publico dados falsos no tópico `dados` e você confere se o dashboard reage, e vice-versa com os comandos.