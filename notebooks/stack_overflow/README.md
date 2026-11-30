# Stack Overflow Developer Survey — ponto de partida

Pasta dos notebooks da base do Stack Overflow. Visão geral das 3 bases e da estrutura: [`../README.md`](../README.md).

## Onde colocar cada coisa

| O quê | Onde |
|---|---|
| Notebooks (extração, EDA, tratamento) | `notebooks/stack_overflow/` (esta pasta) |
| CSVs originais baixados | `data/raw/stack_overflow/<ano>/` — ex.: `data/raw/stack_overflow/2024/survey_results_public.csv` |
| Base tratada, pronta para cruzar | `data/clean/stack_overflow/` |

Fonte: https://survey.stackoverflow.co/ (um `.zip` por ano com `survey_results_public.csv` e `survey_results_schema.csv`).
Para alinhar com o State of Data e o Google Trends, use os anos **2021 a 2025**.

## Atenção: tamanho dos arquivos

O `survey_results_public.csv` de cada ano passa de 100 MB, limite do GitHub. Por isso o `.gitignore`
**não versiona** os CSVs/ZIPs de `data/raw/stack_overflow/` — cada pessoa baixa localmente.
A saída tratada em `data/clean/stack_overflow/` deve ser enxuta (só Brasil e colunas usadas) para poder ser commitada.

## Como ler os dados no notebook

```python
from pathlib import Path
import pandas as pd

DATA = next(p / "data" for p in [Path.cwd(), *Path.cwd().parents]
            if (p / "data" / "state_of_data.csv").exists())
RAW_SO = DATA / "raw" / "stack_overflow"
CLEAN_SO = DATA / "clean" / "stack_overflow"; CLEAN_SO.mkdir(parents=True, exist_ok=True)

so_2024 = pd.read_csv(RAW_SO / "2024" / "survey_results_public.csv", low_memory=False)
so_br = so_2024[so_2024["Country"] == "Brazil"]
```

## Perguntas de negócio que o Stack Overflow ajuda a responder

- **P2 — dados × SO:** comparar o profissional de dados brasileiro (State of Data) com o desenvolvedor
  brasileiro do Stack Overflow (salário, linguagens, ferramentas, modelo de trabalho).
- Chaves de cruzamento sugeridas: **ano** e categorias harmonizadas (cargo/senioridade, linguagem, faixa salarial).
  O Stack Overflow não tem UF, então o cruzamento com o Google Trends é só por ano/termo, não por estado.
