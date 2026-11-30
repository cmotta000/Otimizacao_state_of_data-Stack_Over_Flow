# Stack Overflow Developer Survey

Pasta dos notebooks da base do Stack Overflow. Visão geral das 3 bases e da estrutura: [`../README.md`](../README.md).

O notebook [`stack_overflow_etl.ipynb`](stack_overflow_etl.ipynb) faz tudo, do download à tabela final. Para gerar as saídas, basta rodá-lo do início ao fim.

## Onde fica cada coisa

| O quê | Onde |
|---|---|
| Notebook (download, filtros, tratamento, agregação) | `notebooks/stack_overflow/stack_overflow_etl.ipynb` |
| CSVs originais (baixados pelo notebook) | `data/raw/stack_overflow/so_{ano}.csv` e `schema_{ano}.csv`, para os anos de 2021 a 2025 |
| Entrega para o merge da P2 | `data/clean/stack_overflow/so_ano_escolaridade.csv` |
| Tabelas de apoio para a metodologia | `data/clean/stack_overflow/so_funil_filtros.csv` e `parametros_salario.csv` (deflator IPCA e piso por ano) |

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
| `so_n_salario` | quantos desses têm salário válido (só assalariados **pagos em reais**, acima de meio salário mínimo, dentro de p1–p99), ou seja, em quantas pessoas a mediana se baseia |
| `so_salario_mediano_brl` | mediana **nominal** em R$/mês, a partir do valor em reais digitado (`CompTotal`): o mensal entra como está (2021–2022) e o anual é dividido por 13,33. **Sem câmbio.** Compare com `salario_medio` do State of Data |
| `so_salario_mediano_real_brl` | mediana **real** em R$ de 2025/mês: a nominal × `deflator_ipca` do State of Data. Compare com `salario_medio_real` |
| `so_anos_experiencia_mediana` | anos de experiência profissional (`YearsCodePro`; `WorkExp` em 2025) |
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
2. **Mesmo público:** no State of Data, filtre `salario_valido == True` (sem empreendedores). Aqui o salário é só de assalariados (`Employed`) **pagos em reais**: quem mora no Brasil e recebe em dólar ou euro fica fora.
3. **Mesma experiência:** o dev do SO tem cerca do dobro da experiência do profissional do State of Data. Use `premio_ajustado_experiencia` ou a tabela por faixa de experiência, nunca só o prêmio bruto.
4. **Amostra:** use `so_salario_confiavel`.
5. **Dependência:** o notebook lê o `deflator_ipca` de `data/clean/state_of_data_trends/state_of_data_trends_enriquecido.csv`. Rode o `Enriquecimento.ipynb` antes.

O Stack Overflow não tem UF nem senioridade. O cruzamento é nacional, por ano + escolaridade, e a senioridade é aproximada pela faixa de anos de experiência.

## Merge da P2 (seção 5 do notebook)

A seção 5 junta as duas bases pela chave `ano` + `escolaridade` (+ `faixa_experiencia` no ajuste) e grava:

| Arquivo | Conteúdo |
|---|---|
| `data/clean/p2_ano_escolaridade.csv` | 25 linhas: mediana interpolada real do State of Data, mediana real do SO (a bruta e a reponderada pelo mix de experiência do SoD), `amostra_confiavel` (≥ 30 salários dos dois lados), `premio_dados_vs_tech` (bruto) e **`premio_ajustado_experiencia`** |
| `data/clean/p2_escolaridade_experiencia.csv` | Prêmio por escolaridade × faixa de experiência, 2021–2025 juntos. A faixa até 2 anos é a referência Júnior |
| `data/clean/state_of_data_integrado.csv` | 1 linha por respondente do State of Data, com `so_salario_mediano_real`, `so_salario_mediano_real_mesma_exp` e os gaps |
| `figuras/p2_dados_vs_tech.png` | Salário por faixa de experiência e prêmio ajustado por ano |

Leia a seção 5.7 antes de citar o prêmio. O prêmio **bruto** sai negativo porque o dev do SO tem o dobro de experiência (paradoxo de Simpson). Com a mesma experiência, dados ganha **de 10% a 26% a mais**, e cerca de 14% a mais na faixa de até 2 anos.

