# Notebooks do projeto — 3 bases

O projeto cruza três bases. Cada uma tem **uma pasta de notebooks** e **uma pasta de dados** com o mesmo nome:

| Base | Notebooks | Dados brutos (`raw`) | Dados tratados (`clean`) | Responsável |
|---|---|---|---|---|
| State of Data Brazil (Data Hackers) | [`state_of_data/`](state_of_data/) | `data/raw/2021/` … `data/raw/2025-2026/` (estrutura original do repo) + `data/state_of_data.csv` | `data/harmonized/` | Luis |
| Google Trends | [`google_trends/`](google_trends/) | `data/raw/google_trends/` | `data/clean/google_trends/` | Luis |
| Stack Overflow Developer Survey | [`stack_overflow/`](stack_overflow/) | `data/raw/stack_overflow/` | `data/clean/stack_overflow/` | colega |

```
data/
├── raw/
│   ├── 2021/ … 2025-2026/        # State of Data (original, NÃO mover: scripts/sod dependem disso)
│   ├── google_trends/
│   │   ├── lotes/                # 15 consultas UF × ano (tech, mercado, cultura)
│   │   ├── v2/                   # séries por UF (serie_XX.csv) e nível entre UFs (nivel_*.csv)
│   │   └── trends_uf_ano_raw.csv
│   └── stack_overflow/           # so_{ano}.csv + schema_{ano}.csv, 2021–2025 (não versionados, ver README da pasta)
├── clean/
│   ├── google_trends/trends_uf_ano_v2.csv
│   ├── state_of_data_trends/     # State of Data enriquecido + Google Trends (merge por UF × ano)
│   ├── p2_ano_escolaridade.csv   # P2: State of Data × Stack Overflow por ano × escolaridade, prêmio bruto e ajustado
│   ├── p2_escolaridade_experiencia.csv # P2: prêmio por escolaridade × faixa de experiência (2021–2025)
│   ├── state_of_data_integrado.csv # 1 linha por respondente + referência salarial do Stack Overflow
│   └── stack_overflow/
│       ├── so_ano_escolaridade.csv   # 25 linhas: ano × escolaridade (chave do merge da P2)
│       ├── so_funil_filtros.csv      # respondentes por etapa dos filtros (metodologia)
│       └── parametros_salario.csv    # deflator IPCA e piso usados no salário
├── harmonized/                   # State of Data harmonizado entre edições
└── state_of_data.csv             # State of Data consolidado

notebooks/
├── state_of_data/
│   ├── stade_of_data.ipynb       # exploração / consolidação
│   └── silver/
│       ├── Transform.ipynb       # camada silver: limpeza, nulos, colunas das perguntas de negócio
│       └── Enriquecimento.ipynb  # enriquecimento + merge com o Google Trends
├── google_trends/extracao.ipynb  # extração via pytrends + tabela UF × ano
└── stack_overflow/
    └── stack_overflow_etl.ipynb  # download, filtros, salário em R$, agregação ano × escolaridade e merge da P2 (seção 5)
```

## Convenção de caminhos (importante)

Nenhum notebook usa `../data`. Todos localizam a pasta `data/` subindo a partir da pasta atual,
então funcionam em qualquer subpasta e em qualquer máquina que clonar o repositório:

```python
from pathlib import Path
DATA = next(p / "data" for p in [Path.cwd(), *Path.cwd().parents]
            if (p / "data" / "state_of_data.csv").exists())
```

Use o mesmo trecho nos notebooks novos.
