# Stack Overflow Developer Survey

Pasta dos notebooks da base do Stack Overflow. Visão geral das 3 bases e da estrutura: [`../README.md`](../README.md).

O notebook [`stack_overflow_etl.ipynb`](stack_overflow_etl.ipynb) faz tudo, do download à tabela final. Para gerar as saídas, basta rodá-lo do início ao fim.

## Onde fica cada coisa

| O quê | Onde |
|---|---|
| Notebook (download, filtros, tratamento, agregação) | `notebooks/stack_overflow/stack_overflow_etl.ipynb` |
| CSVs originais (baixados pelo notebook) | `data/raw/stack_overflow/so_{ano}.csv` e `schema_{ano}.csv`, para os anos de 2021 a 2025 |
| Entrega para o merge da P2 | `data/clean/stack_overflow/so_ano_escolaridade.csv` |
| Tabelas de apoio para a metodologia | `data/clean/stack_overflow/so_funil_filtros.csv` e `cambio_usd_brl_anual.csv` |

Fonte: repositório oficial [StackExchange/Survey](https://github.com/StackExchange/Survey/tree/main/packages/archive), com `results.csv` e `schema.csv` por ano.
Os arquivos ficam no **Git LFS**: o botão *Raw* e o `git clone` sem LFS trazem um ponteiro de cerca de 130 bytes. O notebook baixa pelo link
`https://media.githubusercontent.com/media/StackExchange/Survey/main/packages/archive/{ano}/results.csv`
e não baixa de novo o que já existe.

## Atenção: tamanho dos arquivos

Cada `so_{ano}.csv` tem entre 80 e 160 MB, cerca de 650 MB no total. O limite do GitHub é 100 MB, por isso o `.gitignore`
**não versiona** os CSVs de `data/raw/stack_overflow/`. Cada pessoa baixa localmente rodando o notebook.
As saídas em `data/clean/stack_overflow/` são pequenas (alguns KB) e ficam versionadas.

## Saída: `so_ano_escolaridade.csv`

5 anos × 5 escolaridades = 25 linhas. A chave é `ano` + `escolaridade` (`sem_graduacao`, `graduacao_incompleta`, `graduacao`,
`pos_mestrado`, `doutorado`).

| Coluna | Descrição |
|---|---|
| `so_n` | respondentes (Brasil, trabalhando, com escolaridade) |
| `so_n_salario` | quantos desses têm salário válido (só assalariados, acima de meio salário mínimo, dentro de p1–p99), ou seja, em quantas pessoas a mediana se baseia |
| `so_salario_mediano_brl` | mediana **nominal** em R$/mês: `ConvertedCompYearly × câmbio de maio–junho ÷ 13,33`. Compare com `salario_medio` do State of Data |
| `so_salario_mediano_real_brl` | mediana **real** em R$ de 2025/mês: a nominal × `deflator_ipca` do State of Data. Compare com `salario_medio_real` |
| `so_pct_usa_ia` | % que usa IA (NaN em 2021–2022, quando a pergunta não existia) |
| `so_pct_remoto` | % em trabalho totalmente remoto (NaN em 2021) |
| `so_pct_python` | % que usa Python |
| `so_pct_perfil_dados` | % com cargo de dados. **Não compare 2021–2022 com 2023–2025**: o `DevType` passou de várias opções para uma só |
| `so_amostra_confiavel` | `so_n >= 30`: vale para os percentuais |
| `so_salario_confiavel` | `so_n_salario >= 30`: vale para as medianas de salário (é a flag da P2) |

## Para o merge com o State of Data

A `escolaridade_padrao` do State of Data não usa estas 5 chaves. Monte a chave a partir de `nivel_de_ensino`.
A tabela de equivalência está no fim do notebook.

Regras para a P2:

1. **Mesma unidade:** `so_salario_mediano_real_brl` com `salario_medio_real`, ou `so_salario_mediano_brl` com `salario_medio`. Nunca misture: em 2021 a diferença entre real e nominal é de 21%.
2. **Mesmo público:** no State of Data, filtre `salario_valido == True` (sem empreendedores). Aqui o salário é só de assalariados (`Employed`), pela mesma lógica.
3. **Amostra:** use `so_salario_confiavel` (doutorado 2024 e 2025 e sem_graduacao 2025 ficam com `False`).
4. **Dependência:** o notebook lê o `deflator_ipca` de `data/clean/state_of_data_trends/state_of_data_trends_enriquecido.csv`. Rode o `Enriquecimento.ipynb` antes.

O Stack Overflow não tem UF nem senioridade, então o cruzamento é nacional e só por ano + escolaridade.

## Merge da P2 (seção 5 do notebook)

A seção 5 junta as duas bases pela chave `ano` + `escolaridade` e grava:

| Arquivo | Conteúdo |
|---|---|
| `data/clean/p2_ano_escolaridade.csv` | 25 linhas. Mediana interpolada real do State of Data (`sod_salario_mediano_real`), mediana real do SO, `amostra_confiavel` (≥ 30 salários dos dois lados) e `premio_dados_vs_tech` |
| `data/clean/state_of_data_integrado.csv` | 1 linha por respondente do State of Data, com `so_salario_mediano_real` e `gap_salario_vs_so` |
| `figuras/p2_dados_vs_tech.png` | Barras de 2025 e linha do prêmio por ano |

Leia a seção 5.7 antes de citar o prêmio. Ele sai negativo na maioria dos cruzamentos, e boa parte disso é diferença de perfil (estagiários e Júnior no State of Data, devs mais experientes no SO), não da área.

