# Notebooks do projeto — 3 bases

O projeto cruza três bases (o Google Trends saiu: media interesse de busca, não contratação; a demanda por UF agora vem do Novo CAGED). Cada uma tem **uma pasta de notebooks** e **uma pasta de dados** com o mesmo nome:

| Base | Notebooks | Dados brutos (`raw`) | Dados tratados (`clean`) | Responsável |
|---|---|---|---|---|
| State of Data Brazil (Data Hackers) | [`state_of_data/`](state_of_data/) | `data/raw/2021/` … `data/raw/2025-2026/` (estrutura original do repo) + `data/state_of_data.csv` | `data/harmonized/` | Luis |
| Novo CAGED (Ministério do Trabalho) | [`caged/`](caged/) | `data/raw/caged/mensal/` (agregado por mês; o bruto é apagado) | `data/clean/caged/` | Luis |
| Stack Overflow Developer Survey | [`stack_overflow/`](stack_overflow/) | `data/raw/stack_overflow/` | `data/clean/stack_overflow/` | colega |

```
data/
├── raw/
│   ├── 2021/ … 2025-2026/        # State of Data (original, NÃO mover: scripts/sod dependem disso)
│   ├── caged/mensal/             # Novo CAGED: contagem_*.parquet (UF × CBO por mês) e admissoes_ti_*.parquet (admissões em dados e TI)
│   └── stack_overflow/           # so_{ano}.csv + schema_{ano}.csv, 2021–2025 (não versionados, ver README da pasta)
├── clean/
│   ├── caged/                    # caged_uf_ano (admissões, saldo e salário de admissão em dados e TI por UF × ano) e caged_cbo_uf_ano; .csv + .parquet
│   ├── state_of_data/            # State of Data limpo (Transform) e enriquecido com o CAGED por UF × ano (Enriquecimento); .csv + .parquet
│   ├── p2_ano_escolaridade.csv/.parquet   # P2: State of Data × Stack Overflow por ano × escolaridade, prêmio bruto e ajustado
│   ├── p2_escolaridade_experiencia.csv/.parquet # P2: prêmio por escolaridade × faixa de experiência (2021–2025)
│   ├── state_of_data_integrado.csv/.parquet # 1 linha por respondente + referência salarial do Stack Overflow
│   └── stack_overflow/
│       ├── so_ano_escolaridade.csv   # 25 linhas: ano × escolaridade (chave do merge da P2)
│       ├── so_salarios_microdados.parquet # 4.591 devs com salário válido (P2 por profissão, reponderação)
│       ├── so_funil_filtros.csv      # respondentes por etapa dos filtros (metodologia)
│       └── parametros_salario.csv    # deflator IPCA e piso usados no salário
├── harmonized/                   # State of Data harmonizado entre edições
└── state_of_data.csv             # State of Data consolidado

notebooks/
├── state_of_data/
│   ├── stade_of_data.ipynb       # exploração / consolidação
│   └── silver/
│       ├── Transform.ipynb       # camada silver: limpeza, nulos, colunas das perguntas de negócio
│       └── Enriquecimento.ipynb  # flags de perfil + contexto por UF × ano (State of Data + Novo CAGED)
├── caged/caged_etl.ipynb         # Novo CAGED: download do FTP do PDET, agregação e tabela UF × ano
├── stack_overflow/
│   └── stack_overflow_etl.ipynb  # download, filtros, salário em R$, agregação ano × escolaridade e merge da P2 (seção 5)
└── analise/
    └── perguntas_p1_p2_p3.ipynb  # respostas da P1, P2 e P3: dados preparados com pydash, gráficos em Plotly; lê só os .parquet; figuras em figuras/ (PNG + PDF)
```

**Parquet:** o `Enriquecimento.ipynb` e a seção 5 do `stack_overflow_etl.ipynb` gravam cada saída em CSV e em Parquet. O Parquet guarda os tipos (categorias ordenadas, boolean, Int nullable) sem precisar do schema JSON e é ~14× menor. Precisa de `pyarrow`; o `caged_etl.ipynb` usa `py7zr` (descompactar o .7z do FTP); o notebook de análise usa `pydash` (preparação dos dados), `plotly` e `kaleido` (gráficos) (ver `requirements.txt`).

## Convenção de caminhos (importante)

Nenhum notebook usa `../data`. Todos localizam a pasta `data/` subindo a partir da pasta atual,
então funcionam em qualquer subpasta e em qualquer máquina que clonar o repositório:

```python
from pathlib import Path
DATA = next(p / "data" for p in [Path.cwd(), *Path.cwd().parents]
            if (p / "data" / "state_of_data.csv").exists())
```

Use o mesmo trecho nos notebooks novos.
