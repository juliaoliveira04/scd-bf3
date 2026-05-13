# Problema dos Generais Bizantinos – BF3

Projeto da disciplina **Sistemas Concorrentes e Distribuídos** (Prof. Sâmela Rocha).

Simula o **Problema dos Generais Bizantinos**: um conjunto de generais precisa decidir coletivamente entre **ATACAR** ou **RECUAR**, mesmo com a presença de generais traidores que podem enviar mensagens conflitantes.

## Estrutura

```
.
├── byzantine.py   # Lógica: simulação ingênua + algoritmo Oral Messages OM(m)
├── main.py        # Orquestração dos 5 cenários de teste
├── resumo.txt     # Saída resumida (sem -v)
└── saida_completa.txt  # Saída completa com todas as mensagens [LOG]
```

## Etapas implementadas

1. **Etapa 1 – Simulação ingênua** (`simulate_naive`)
   Cada tenente decide com base apenas na ordem recebida do comandante. Se o comandante for traidor, leais podem divergir → falha de consenso.

2. **Etapa 2 – Algoritmo Oral Messages OM(m)** (`OralMessages.om`)
   Algoritmo recursivo de Lamport, Shostak e Pease. Garante consenso entre generais leais quando `n ≥ 3m + 1`, onde `m` é o número de traidores.

## Requisitos

- Python 3.10+ (usa `dict[int, Order]`, `list[int]` e `match`-style typing)
- Nenhuma dependência externa

## Execução

```bash
python main.py                # resumo (sem listar cada mensagem)
python main.py -v             # log completo: quem enviou o quê para quem
python main.py -o saida.txt   # grava cópia da saída em arquivo
python main.py -v -o full.txt # log completo + arquivo
```

### Flags

| Flag | Descrição |
|---|---|
| `-v`, `--verbose` | Imprime cada linha `[LOG] G{a} → G{b}: ORDEM` |
| `-o FILE`, `--output FILE` | Grava cópia de toda a saída no arquivo |

## Cenários de teste

| # | Configuração | Resultado esperado |
|---|---|---|
| 1 | `n=4`, traidor=`[2]`, comandante leal | Consenso (ambas etapas) |
| 2 | `n=4`, traidor=`[0]` (comandante traidor) | Etapa 1 falha, OM consegue consenso |
| 3 | `n=5`, traidores=`[1,3]` (precisa `n≥7`) | Falha esperada – condição `3m+1` violada |
| 4 | `n=7`, traidores=`[1,3]` | Consenso (condição satisfeita) |
| 5 | `n=4`, sem traidores | Consenso total |

## Saída

Para cada cenário, o programa imprime:

- Configuração (n, traidores, comandante, ordem inicial)
- Verificação da condição `n ≥ 3m + 1`
- Logs das mensagens trocadas (com `-v`)
- **Decisão final de cada general**
- Indicação de **consenso entre os leais** (`SIM` / `NÃO`)

## Exemplo de log

```
[LOG] G0 → G1: ATACAR
[LOG] G0 → G2: ATACAR
[LOG] G0 → G3: ATACAR
[LOG] G0 → G1 → G2: ATACAR
[LOG] G0 → G2 → G1: RECUAR    # traidor G2 mente
...

G0 (comandante): ATACAR
G1: ATACAR
G2 *traidor*: ATACAR
G3: ATACAR

Consenso entre leais: SIM
```

## Algoritmo (resumo)

`OM(m, comandante, tenentes, v)`:

1. Se `m == 0`: cada tenente adota o valor recebido do comandante.
2. Senão:
   - Comandante envia `v` a cada tenente.
   - Cada tenente `j` age como comandante de `OM(m-1)` para os demais.
   - Cada tenente decide pela **maioria** dos valores recebidos.

Condição de funcionamento: `n ≥ 3m + 1`.
