<div class="capa">
<h1 class="titulo">Para onde ir no começo da carreira: dados ou desenvolvimento?</h1>
<p class="sub">Formação, profissão e estado: State of Data Brazil × Stack Overflow Developer Survey × Novo CAGED, 2021–2025</p>
<p class="meta">Projeto final · Otimização Aplicada à Ciência de Dados · Dezembro de 2026<br>
Luis Miguel, Lucas Americano, Alexandre, Lucas Frigato, Leonardo e Rafael</p>
<p class="sumario"><b>Sumário:</b> 1. Resumo · 2. Perguntas de negócio · 3. Bases de dados · 4. Metodologia e ETL · 5. P1: escolaridade · 6. P2: dados × desenvolvimento · 7. P3: estados · 8. Síntese: para onde ir, em dados e em tech · 9. Limitações · 10. Referências</p>
</div>

## 1. Resumo

Este trabalho usa dados públicos para responder a uma pergunta prática: **para quem está começando, o que vale mais a pena (estudar o quê, seguir dados ou desenvolvimento) e para qual estado ir?** Ela foi dividida em três perguntas de negócio e uma síntese para o nível de entrada, separada em dois caminhos: o **mercado de dados** e o **mercado tech (devs)**.

| Pergunta | Resposta |
|---|---|
| **P1** · Como salário e senioridade variam por escolaridade? | O salário sobe a cada degrau (pós +32%, mestrado +60%, doutorado +70% sobre a graduação), mas boa parte disso vem de quem estudou mais também ser mais sênior. No mesmo nível, só **mestrado e doutorado** pagam a mais (+18% a +26%); a pós (especialização/MBA) fica entre 0% e +5%. |
| **P2** · Dados paga mais que desenvolvimento? | Sim, **+7,2%** com a mesma escolaridade e experiência. **Na entrada, quase empata**: engenharia, ciência de dados e ML/IA ficam perto do dev júnior (−4% a +10%); o analista ganha 24% menos. No Sênior, dados ganha de 30% a 52% a mais. |
| **P3** · Em quais estados a contratação em dados mais cresce e a concorrência é menor? | **DF** é o único nos dois critérios. **SP** tem a menor concorrência entre os grandes mercados, mas contratou 31% menos em 2025 do que em 2021. **SC** (+6%) e **RS** (−7%) foram os que mais sustentaram a contratação. |
| **Síntese** · Para onde ir no começo? | Nos dois caminhos: **terminar a graduação**. **Dados:** SP (volume e pouca concorrência), DF como alternativa, SC como aposta. **Devs:** SC (contratação de jovens crescendo e maior salário de admissão), SP pelo volume, RS como alternativa. |

O pano de fundo é um mercado que encolheu depois do pico de 2021. As admissões com carteira em ocupações de dados caíram de 110 mil (2021) para 78 mil (2025). Ainda assim, a fatia das vagas que vai para jovens de até 29 anos ficou estável, perto de 48%, e o salário de admissão se manteve.

## 2. Perguntas de negócio

Quem quer entrar na área costuma ter três dúvidas: quanto estudar, qual carreira escolher e onde procurar emprego. Cada dúvida virou uma pergunta, respondida com a base mais adequada.

| # | Pergunta | Por que importa para quem está começando | Bases |
|---|---|---|---|
| P1 | Como o salário e a senioridade variam por escolaridade? | Vale fazer pós, mestrado ou doutorado? | State of Data |
| P2 | Dados paga mais que desenvolvimento (dev brasileiro com a mesma escolaridade)? | Escolher dados ou desenvolvimento? E qual profissão de dados? | State of Data + Stack Overflow |
| P3 | Em quais estados a contratação em dados mais cresce e a concorrência é menor? | Para onde ir, ou de qual estado buscar vaga? | State of Data + Novo CAGED |
| Síntese | Para onde ir no começo, em dados e em desenvolvimento? | A recomendação final, separada por caminho | As três |

## 3. Bases de dados

As três bases cobrem os mesmos cinco anos, de 2021 a 2025.

| Base | O que é | Tamanho usado | Uso |
|---|---|---|---|
| **State of Data Brazil** (Data Hackers e Bain) | Pesquisa anual com profissionais de dados: faixa salarial, cargo, nível, escolaridade, UF, modelo de trabalho | 20.378 respondentes que vivem no Brasil; 13.649 profissionais de dados com vínculo de emprego e salário válido | P1, P2, P3, síntese (dados) |
| **Stack Overflow Developer Survey** | Pesquisa mundial com desenvolvedores; só os assalariados que moram no Brasil | 4.894 devs com salário válido, 263 deles pagos em moeda estrangeira | P2 e síntese |
| **Novo CAGED** (Ministério do Trabalho e Emprego) | Registro oficial de toda admissão e desligamento com carteira assinada, com ocupação (CBO) e UF | 60 meses, cerca de 3 GB brutos; 421.932 admissões em ocupações de dados | P3 e síntese (dados e devs) |

Nenhuma das pesquisas tem um identificador de pessoa em comum, então os cruzamentos são feitos por grupo. State of Data e Stack Overflow se juntam por escolaridade (P2). State of Data e CAGED se juntam por UF e ano, uma linha para uma linha (27 UFs × 5 anos = 135 linhas). Na síntese, as três bases são agregadas por ano e por escolaridade e juntadas com `pd.merge(..., validate="one_to_one")`, com conferência do número de linhas. A UF não entra no merge triplo porque o Stack Overflow só identifica o país.

## 4. Metodologia e ETL

Os notebooks rodam na ordem abaixo. Cada um lê apenas arquivos gravados pelos anteriores.

| # | Notebook | O que faz | Saída |
|---|---|---|---|
| 1 | `state_of_data/silver/Transform.ipynb` | Nomes de coluna por regex, limpeza de texto, categorias padronizadas, nulos tratados pela causa, salário corrigido pelo IPCA, só quem vive no Brasil | `state_of_data_limpo` (20.378 × 46) |
| 2 | `caged/caged_etl.ipynb` | Baixa os arquivos mensais do MTE, agrega por UF e ocupação; grava uma linha por admissão em ocupação de dados | `caged_uf_ano`, `caged_cbo_uf_ano`, `caged_admissoes_dados` |
| 3 | `state_of_data/silver/Enriquecimento.ipynb` | Flags de perfil e merge com o CAGED por UF × ano (medidas da P3) | `state_of_data_enriquecido` (20.378 × 68) |
| 4 | `stack_overflow/stack_overflow_etl.ipynb` | Brasil e assalariados; salário em R$ de 2025; escolaridade e experiência no padrão do State of Data | `so_salarios_microdados` |
| 5 | `analise/perguntas_p1_p2_p3.ipynb` | Responde P1, P2, P3 e a síntese; dados preparados com pydash, gráficos em Plotly | `sintese_*`, `figuras/` |

**Decisões que valem para todas as respostas.**

* **Mesmo público.** Do State of Data entram os profissionais de dados com salário válido e vínculo de emprego: CLT, servidor público ou quem mora no Brasil e trabalha remoto para empresa de fora. Saem PJ, donos de empresa e estagiários: o estagiário recebe bolsa de R$ 1 a 2 mil, e o estágio não existe no Stack Overflow nem no CAGED.
* **Valores em R$ de 2025.** Os salários de 2021 a 2024 são corrigidos pelo IPCA (2021 × 1,21; 2022 × 1,15; 2023 × 1,10; 2024 × 1,04), com o mesmo deflator nas três bases.
* **Mediana interpolada e n ≥ 30.** O State of Data só pergunta a faixa salarial; a mediana interpolada distribui as pessoas dentro da faixa e encontra o ponto que divide o grupo ao meio. Grupos com menos de 30 pessoas não entram nas conclusões.
* **Salário do Stack Overflow em reais.** O anual em reais é dividido por 13,33 (12 salários, 13º e 1/3 de férias). Quem recebe em moeda estrangeira tem o anual em dólar × PTAX de maio–junho ÷ 12. Erros de unidade foram corrigidos: "mensal" com R$ 60 mil ou mais era o anual (34 casos); anual abaixo de um salário mínimo por mês era o mensal (163 casos).
* **Reponderação do dev (P2).** O dev do Stack Overflow tem, em média, o dobro da experiência do profissional de dados. Comparar as medianas direto daria um resultado enganoso (paradoxo de Simpson). Os devs recebem pesos para ter o mesmo mix de escolaridade e experiência do grupo de dados comparado.
* **Ocupações no CAGED.** Dados: estatístico e cientista de dados (2112), administrador de banco de dados (2123-05) e analista de desenvolvimento de sistemas (2124-05), código em que as empresas registram analistas e engenheiros de dados (~93% das admissões). Devs: 2124-05, engenharia de computação (2122) e programadores (3171). Ou seja, no CAGED dados e desenvolvimento quase sempre dividem a mesma ocupação.

## 5. P1 · Como o salário e a senioridade variam por escolaridade?

**Resposta.** O salário sobe com a escolaridade, mas boa parte da diferença vem de quem estudou mais também ocupar cargos mais seniores. Mestrado e doutorado pagam mais mesmo entre pessoas do mesmo nível. A pós-graduação lato sensu quase não paga por si só.

| Escolaridade | Pessoas | Salário mediano (R$ 2025) | vs. graduação | % Júnior | % Sênior, Especialista ou Gestor |
|---|---|---|---|---|---|
| Sem graduação formal | 186 | 7.939 | −7% | 22% | 46% |
| Estudante de graduação | 1.062 | 5.088 | −40% | 49% | 18% |
| Graduação | 4.673 | 8.542 | — | 23% | 41% |
| Pós-graduação | 5.296 | 11.265 | +32% | 10% | 64% |
| Mestrado | 1.841 | 13.652 | +60% | 9% | 64% |
| Doutorado | 591 | 14.548 | +70% | 7% | 72% |

O primeiro gráfico mostra o salário bruto: cada degrau acima da graduação paga mais. É o número que costuma aparecer em reportagens, mas ele mistura o efeito do diploma com o da carreira.

![P1 · salário mediano por escolaridade](figuras/p1_salario_por_escolaridade.png)

Antes de atribuir isso ao diploma, é preciso olhar quem está em cada grupo. A composição muda muito: o Júnior é 23% de quem tem graduação e só 7% a 10% de quem tem pós, mestrado ou doutorado. A experiência mediana em dados também sobe, de 3,5 anos na graduação para 5 a 5,5 anos no mestrado e no doutorado.

![P1 · senioridade por escolaridade](figuras/p1_senioridade_por_escolaridade.png)

Para separar o efeito do diploma do efeito da senioridade, a comparação é refeita **dentro de cada nível**: o Sênior com mestrado contra o Sênior com graduação, e assim por diante.

| Escolaridade | Júnior | Pleno | Sênior | Gestor |
|---|---|---|---|---|
| Sem graduação formal | R$ 3.481 (−28%) | R$ 6.803 (−10%) | R$ 13.477 (+8%) | R$ 15.881 (−7%) |
| Estudante de graduação | R$ 3.913 (−19%) | R$ 6.189 (−18%) | R$ 10.723 (−14%) | n. c. |
| **Graduação** | **R$ 4.851** | **R$ 7.579** | **R$ 12.486** | **R$ 17.006** |
| Pós-graduação | R$ 5.101 (+5%) | R$ 7.771 (+2%) | R$ 12.455 (0%) | R$ 18.380 (+8%) |
| Mestrado | R$ 5.750 (+18%) | R$ 9.585 (+26%) | R$ 15.018 (+20%) | R$ 20.897 (+23%) |
| Doutorado | R$ 6.068 (+25%) | R$ 9.538 (+26%) | R$ 15.366 (+23%) | R$ 20.490 (+20%) |

*Entre parênteses, a diferença para a graduação do mesmo nível. n. c.: não comparável (72 gestores estudantes, com salários de R$ 1 mil a R$ 20 mil).*

O gráfico abaixo mostra só essas diferenças, para Júnior, Pleno e Sênior. Barras acima de zero indicam que a escolaridade paga mais que a graduação no mesmo nível.

![P1 · prêmio sobre a graduação no mesmo nível](figuras/p1_premio_mesmo_nivel.png)

* **Pós-graduação:** no mesmo nível, paga de 0% a +5%. Os +32% do salário bruto vêm quase inteiros de haver mais sêniores e gestores entre quem tem pós.
* **Mestrado e doutorado:** pagam de 18% a 26% a mais em todos os níveis. Nesse caso, o título tem valor próprio.
* **Sem graduação:** pesa na entrada (−28% no Júnior) e deixa de pesar com a experiência; no Sênior o grupo empata com o graduado, mas com só 46 pessoas.
* **Estudante de graduação:** mesmo sem os estagiários, o Júnior que ainda estuda ganha 19% menos que o graduado.

O valor de R$ 13 a 14 mil para mestres e doutores foi conferido no dado bruto: em 2025, 66% dos mestres e 72% dos doutores marcaram R$ 12.001 ou mais por mês, e a maior parte deles é Sênior ou Gestor. Escolaridade e salário andam juntos, mas isso não prova causa: quem faz mestrado pode já ser diferente antes do curso.

## 6. P2 · Dados paga mais que desenvolvimento?

A comparação coloca, de um lado, os 13.649 profissionais de dados com vínculo de emprego do State of Data e, do outro, os 4.894 devs brasileiros assalariados do Stack Overflow, com o salário em reais corrigido como descrito na seção 4. Os cinco anos estão juntos, em R$ de 2025, e o dev é sempre reponderado para ter a mesma escolaridade e experiência do grupo de dados comparado.

**Resposta.** Sim: com a mesma escolaridade, o profissional de dados ganha em média 7,2% a mais que o dev. A vantagem depende da profissão e cresce com a carreira. No Júnior, engenheiro e cientista de dados ficam perto do dev (−4% e +8%) e o analista ganha 24% menos; do Pleno em diante, engenharia e ciência de dados passam à frente.

**O lado do dev.** Antes da reponderação, este é o dev brasileiro do Stack Overflow, por tempo de experiência. A diferença de experiência entre as duas pesquisas é o motivo da reponderação.

| Experiência | Devs | Salário mediano (R$ 2025/mês) | Pagos em moeda estrangeira |
|---|---|---|---|
| Até 2 anos | 749 | R$ 4.615 | 2,3% |
| 3 a 5 anos | 1.295 | R$ 8.502 | 3,7% |
| 6 a 10 anos | 1.245 | R$ 13.303 | 7,1% |
| Mais de 10 anos | 1.605 | R$ 17.003 | 6,9% |

**Por escolaridade**, todas as profissões de dados juntas. O prêmio é a mediana de dados ÷ a mediana do dev reponderado − 1.

| Escolaridade | Pessoas (dados) | Devs | Dados | Dev reponderado | Prêmio |
|---|---|---|---|---|---|
| **Todas** | 13.649 | 4.894 | R$ 10.132 | R$ 9.451 | **+7,2%** |
| Sem graduação | 186 | 256 | R$ 7.939 | R$ 5.753 | +38,0% |
| Graduação incompleta | 1.062 | 800 | R$ 5.088 | R$ 4.931 | +3,2% |
| Graduação | 4.673 | 2.877 | R$ 8.542 | R$ 8.028 | +6,4% |
| Pós/Mestrado | 7.137 | 752 | R$ 11.816 | R$ 11.173 | +5,7% |
| Doutorado | 591 | 209 | R$ 14.548 | R$ 12.015 | +21,1% |

![P2 · prêmio por escolaridade](figuras/p2_premio_por_escolaridade.png)

Dados paga mais em todas as escolaridades, de +3% (estudantes) a +21% (doutorado). O grupo sem graduação tem amostra pequena dos dois lados, então os +38% devem ser lidos com cuidado.

**Por profissão.** "Dados" mistura profissões que pagam muito diferente. Separando, o analista (a maior delas, 34% das pessoas) fica abaixo do dev, e as profissões técnicas ficam acima.

![P2 · prêmio por profissão](figuras/p2_premio_por_profissao.png)

### O dev contra as três profissões, por nível

O Stack Overflow não pergunta senioridade. Por isso, para cada nível, montamos **um único dev de referência**, com a escolaridade e a experiência de todos os profissionais de dados daquele nível: Júnior R$ 5,7 mil, Pleno R$ 8,0 mil e Sênior R$ 11,5 mil. É o mesmo dev para as três profissões; a diferença entre elas vem só do salário de cada uma. O gráfico compara os salários em R$ mil; o número em negrito é o prêmio de dados sobre o dev.

![P2 · dev × analista, engenheiro e cientista de dados, por nível](figuras/p2_dev_vs_tres_profissoes.png)

| Profissão | Júnior | Pleno | Sênior | Todos os níveis |
|---|---|---|---|---|
| Analista de Dados/BI | −24,1% | −14,9% | −3,0% | −12,2% |
| Engenheiro de Dados | −3,8% | +12,5% | +30,1% | +14,4% |
| Cientista de Dados | +7,7% | +19,7% | +30,4% | +18,1% |
| Engenheiro de ML/IA | +10,1% | +32,6% | +52,0% | +27,8% |

* **Na entrada**, engenheiro de dados (R$ 5,5 mil) e cientista de dados (R$ 6,2 mil) ficam perto do dev júnior (R$ 5,7 mil). O analista recebe R$ 4,4 mil, 24% abaixo.
* **No Pleno**, engenharia (+13%) e ciência de dados (+20%) passam à frente do dev, entre R$ 1,0 mil e R$ 1,6 mil por mês. **No Sênior**, a distância chega a R$ 3,5 mil nas duas.
* **O analista** fica abaixo do dev em todos os níveis e só se aproxima no Sênior. É ele que puxa a média geral de dados para baixo.
* O gestor (+52%) não entra na comparação por nível: o Stack Overflow não pergunta se o dev é gestor. Tirando do Stack Overflow os 582 devs que se declararam de dados, o prêmio geral fica em +7,7%, quase igual.

## 7. P3 · Em quais estados a contratação em dados mais cresce e a concorrência é menor?

A pergunta tem duas partes, e cada uma vem de uma base. A demanda é o número de admissões com carteira em ocupações de dados (CAGED). A concorrência é o peso da UF entre os profissionais de dados (State of Data). As duas se combinam num índice de oportunidade.

| Medida | Fonte | Cálculo |
|---|---|---|
| Demanda | Novo CAGED | Admissões com carteira em ocupações de dados; variação de 2021 a 2025 |
| Concorrência | State of Data | Participação da UF no total de profissionais de dados do ano |
| Índice de oportunidade | As duas | Participação da UF nas admissões ÷ participação da UF nos profissionais |

O primeiro ponto é o contexto nacional. 2021 foi o pico: as admissões caíram de 110 mil para 78 mil (−29%), com o fundo em 2023 (66 mil) e uma recuperação parcial em 2024 e 2025. Por isso quase todas as UFs aparecem negativas, e "crescer mais" significa, na prática, cair menos que as outras.

![P3 · admissões em ocupações de dados no Brasil](figuras/p3_admissoes_brasil.png)

O índice de oportunidade compara o peso da UF nas contratações com o seu peso em profissionais. Quando passa de 1, a UF contrata mais do que o seu peso, ou seja, há mais vagas por profissional e menos concorrência. SP, por exemplo, tem 57% das admissões de dados do país e 42% dos profissionais do State of Data: 57 ÷ 42 = 1,35.

![P3 · índice de oportunidade por UF](figuras/p3_indice_oportunidade_uf.png)

Juntando as duas medidas, a pergunta procura o canto superior direito: UFs em que a contratação caiu menos que a mediana e o índice passa de 1.

![P3 · demanda × concorrência por UF](figuras/p3_demanda_concorrencia.png)

**Resposta.** O Distrito Federal é a única UF que cumpre as duas condições. SP tem a menor concorrência entre os grandes mercados, mas a contratação caiu como no resto do país. No Sul, SC e RS sustentaram a contratação e chegaram ao equilíbrio em 2025.

| UF | Admissões 2021→2025 | Índice 2021–25 | Índice 2025 | Leitura |
|---|---|---|---|---|
| **DF** | −19% (mediana −22%) | **1,27** | 1,06 | Cai menos que a mediana e contrata acima do peso |
| **SP** | −31% | **1,35** | 1,32 | Menor concorrência e maior mercado (57% das admissões), mas encolheu como o Brasil |
| **SC** | **+6%** | 0,80 | **1,13** | Única UF grande que cresceu; o índice subiu todo ano desde 2023 (0,61 → 0,95 → 1,13) |
| **RS** | −7% | 0,71 | 1,00 | Caiu bem menos que o Brasil e chegou ao equilíbrio |
| PE | +1% | 0,74 | 0,98 | Cresceu, num mercado menor (1.727 admissões em 2025) |
| PR | −27% | 0,67 | 0,70 | Caiu como o Brasil e tem mais profissionais que contratações |
| RJ / MG | −41% / −34% | 0,82 / 0,76 | 0,71 / 0,74 | Caíram mais que a mediana e contratam abaixo do peso |

* **AM** tem índice 1,42, mas com só 77 profissionais no State of Data e contratação caindo 30%: é um número frágil. As UFs pequenas que "cresceram" muito (RR, RO, AC, TO) partem de 100 a 400 admissões e ficam fora do índice.
* **Checagem.** Refazendo tudo com um recorte amplo de dados e TI (seis famílias da CBO), o ranking quase não muda (Spearman 0,84). SP (1,23) e DF (1,11) continuam acima de 1, e SC sobe para 1,20.

## 8. Síntese · Para onde ir no começo da carreira

A síntese olha só para quem está **entrando** e separa os dois caminhos. Em cada base, o "Júnior" é: no **State of Data**, quem se declarou Júnior e tem vínculo de emprego; no **Stack Overflow**, o dev com até 2 anos de experiência; no **CAGED**, que não registra senioridade, o admitido com até 29 anos (201.430 admissões, 48% do total).

**O cenário: a porta de entrada estreitou, mas não fechou.**

| | 2021 | 2025 | Variação |
|---|---|---|---|
| Juniores entre os respondentes do State of Data | 23,6% | 15,1% | −8,5 p.p. |
| Salário do Júnior de dados (R$ 2025) | 4.715 | 4.346 | −8% |
| Salário do dev com até 2 anos (R$ 2025) | 4.372 | 4.501 | +3% |
| Admissões de até 29 anos em ocupações de dados | 52.736 | 37.278 | −29% |
| Participação de até 29 anos nas admissões | 48,0% | 47,7% | Estável |
| Salário de admissão de até 29 anos (R$ 2025) | 5.311 | 5.484 | +3% |
| Juniores 100% remotos | 54% | 25% | −29 p.p. |

As empresas contratam menos que no pico, mas a parte das vagas destinada a jovens não mudou, e o salário de admissão se manteve. O que caiu foi o salário do Júnior que responde ao State of Data, e a queda acompanha o fim do trabalho remoto.

### Para os dois caminhos: terminar a graduação

O gráfico abaixo vem do merge das três bases por escolaridade: salário do Júnior de dados, do dev com até 2 anos e de admissão dos jovens com carteira, em cada degrau.

![Síntese · salário de entrada por escolaridade nas três bases](figuras/s_formacao_junior.png)

| Escolaridade | Júnior de dados | Dev até 2 anos | Admitidos até 29 anos | % das contratações de jovens |
|---|---|---|---|---|
| Sem graduação | R$ 2.892 (−38%) | R$ 3.573 (−30%) | R$ 3.211 (−51%) | 15,9% |
| Estudante de graduação | R$ 3.648 (−21%) | R$ 4.081 (−20%) | R$ 4.311 (−34%) | 31,0% |
| **Graduação** | **R$ 4.646** | **R$ 5.101** | **R$ 6.581** | **48,4%** |
| Pós ou mestrado | R$ 5.144 (+11%) | R$ 6.575 (+29%) | R$ 8.432 (+28%) | 4,6% |
| Doutorado | R$ 6.206 (+34%; n = 45) | n < 30 | R$ 8.028 (+22%) | 0,2% |

As três bases contam a mesma história: passar de estudante a graduado vale de 25% a 53% de salário, o maior salto da escada. Mesmo assim, 31% das contratações de jovens são de estudantes, então é possível entrar antes de se formar. Pós e mestrado respondem por cerca de 5% das contratações de jovens: não são requisito. Quanto ao curso, 81% dos juniores de dados vêm de computação e TI (36%), outras engenharias (21%), economia e administração (17%) e estatística e matemática (8%).

### Caminho 1 · Mercado de dados

**Profissão.** Entre os juniores, ML/IA, ciência e engenharia de dados pagam mais; analista de dados e de BI somam 41% dos juniores e são a porta mais larga, mas a que paga menos. Para comparar, o Júnior que se declara desenvolvedor no State of Data ganha R$ 4,1 mil.

![Síntese · salário do Júnior por cargo](figuras/s_cargo_junior.png)

O tamanho da empresa e o setor pesam tanto quanto o cargo: em empresas com mais de 3 mil funcionários o Júnior ganha R$ 5,3 mil; nas de 11 a 50, R$ 3,5 mil. Finanças, seguros, energia e setor público pagam de R$ 5,2 a 5,4 mil.

**Estado.** O gráfico cruza a variação das admissões de jovens em dados (CAGED) com o índice de oportunidade da P3. O canto superior direito seria o ideal: contratação resistindo e pouca concorrência.

![Síntese · mercado de dados por UF](figuras/s_estado_junior.png)

| UF | Jovens admitidos em 2025 | 2021→2025 | Admissão de jovens (2025) | Júnior (State of Data) | Índice P3 (2021–25 · 2025) |
|---|---|---|---|---|---|
| **SP** | **20.529** (55%) | −31% | R$ 6.000 | **R$ 4.870** | **1,35 · 1,32** |
| **SC** | 2.048 | **+13%** | **R$ 6.500** | R$ 4.400 | 0,80 · **1,13** |
| RS | 1.725 | −9% | R$ 5.949 | R$ 4.222 | 0,71 · 1,00 |
| DF | 1.158 | −23% | R$ 5.586 | **R$ 5.514** | **1,27** · 1,06 |
| PR | 2.167 | −23% | R$ 4.500 | R$ 4.177 | 0,67 · 0,70 |
| MG | 3.579 | −38% | R$ 4.500 | R$ 4.157 | 0,76 · 0,74 |
| RJ | 1.791 | −45% | R$ 5.040 | R$ 4.588 | 0,82 · 0,71 |

| | Recomendação | Por quê |
|---|---|---|
| **Profissão** | Engenharia ou ciência de dados (analista como porta de entrada) | Empatam com o dev na entrada e passam à frente do Pleno em diante |
| **Melhor UF** | **SP** | 55% das contratações de jovens, menor concorrência (1,35), Júnior a R$ 4,9 mil |
| **Alternativa** | **DF** | Pouca concorrência (1,27) e maior salário de Júnior (R$ 5,5 mil), mercado pequeno |
| **Aposta** | **SC** | Única UF grande em que a contratação de jovens cresceu (+13%); índice acima de 1 em 2025 |
| **Evitar** | RJ e MG | Maiores quedas (−45% e −38%) e mais concorrência |

### Caminho 2 · Mercado tech (devs)

O Stack Overflow não informa a UF, então o estado do dev vem do CAGED: admissões de jovens (até 29 anos) como analista de desenvolvimento de sistemas, de 2021 a 2025, e o salário de admissão em 2025. Como não existe uma contagem de devs por estado, não há índice de concorrência: a régua é **contratação × salário**. No Brasil, a contratação de jovens devs caiu 32% e o salário mediano de admissão em 2025 foi de R$ 5,4 mil (linha tracejada horizontal).

![Síntese · mercado tech por UF](figuras/s_estado_dev.png)

| UF | Jovens devs admitidos em 2025 | 2021→2025 | Salário de admissão (2025) | Saldo de vagas dev (2025) |
|---|---|---|---|---|
| **SP** | **19.087** (55%) | −34% | R$ 6.000 | +6.580 |
| **SC** | 1.939 | **+10%** | **R$ 6.577** | +1.279 |
| **RS** | 1.603 | −12% | R$ 6.000 | +184 |
| DF | 1.075 | −26% | R$ 5.696 | +46 |
| PR | 2.064 | −25% | R$ 4.500 | −103 |
| MG | 3.407 | −39% | R$ 4.500 | +776 |
| RJ | 1.662 | −47% | R$ 5.040 | +463 |

| | Recomendação | Por quê |
|---|---|---|
| **Melhor UF** | **SC** | Contratação de jovens devs cresceu (+10%) com o maior salário de admissão (R$ 6,6 mil) e saldo positivo |
| **Volume** | **SP** | 19 mil jovens devs admitidos em 2025 (55% do país), R$ 6,0 mil; mas caiu 34% |
| **Alternativa** | **RS** | Caiu bem menos que o país (−12%) e paga R$ 6,0 mil |
| **Evitar** | RJ, MG, PR | Caíram de 25% a 47%; MG e PR pagam R$ 4,5 mil |

### Dados ou dev? E se eu não morar nesses estados?

Na entrada, o salário é parecido nos dois caminhos: o Júnior técnico de dados ganha perto do dev júnior (−4% a +10%). A vantagem de dados aparece do Pleno em diante (+13% a +52%). No CAGED, as duas carreiras disputam quase sempre a mesma ocupação, então **SC e SP valem para os dois caminhos**. O que muda é a segunda opção: **DF** para dados (pouca concorrência) e **RS** para devs (contratação resiste).

Para quem mora fora desses estados, a saída é a **vaga remota**. Em todos os grupos de UFs o Júnior 100% remoto ganha mais que o presencial ou híbrido: +8% em SP, +3% no DF, +15% em MG, RJ e ES, +28% no Sul e +49% nas demais UFs (de R$ 3,4 mil para R$ 5,0 mil), o que iguala o salário ao de SP. O problema é que essa saída está se fechando: o remoto entre os juniores caiu de 54% para 25% desde 2021. Parte do prêmio também é composição, porque o remoto se concentra em empresas grandes.

## 9. Limitações

* **Pesquisas não são censos.** O State of Data e o Stack Overflow são respondidos por quem quer, e há cada vez menos juniores (340 com salário válido em 2025, contra 724 em 2023). As comparações são feitas dentro de grupos para reduzir esse efeito.
* **Salário em faixas.** O State of Data não informa o valor exato, então a mediana interpolada é uma aproximação.
* **O CAGED só vê carteira assinada.** PJ, freelancer e estágio ficam de fora; a UF é a da empresa, não a de quem trabalha remoto; não há senioridade (até 29 anos aproxima o Júnior) e dev e engenheiro de dados dividem a mesma ocupação.
* **Sem concorrência por UF para devs.** O caminho tech usa só contratação e salário de admissão.
* **Associação não é causa.** Mestrado e salário andam juntos, mas quem faz mestrado pode já ser diferente antes do curso.

As principais conclusões foram refeitas com outros recortes e se mantiveram:

| Checagem | Resultado | A conclusão muda? |
|---|---|---|
| CAGED com até 24 anos, em vez de até 29 | SC continua a única UF grande que cresce (+3%) | Não |
| Recorte amplo de dados e TI no CAGED (seis famílias CBO) | Ranking das UFs quase igual (Spearman 0,84) | Não |
| Sem os devs de perfil de dados no Stack Overflow | Prêmio geral de +7,7%, contra +7,2% | Não |

## 10. Referências

* DATA HACKERS; BAIN & COMPANY. *State of Data Brazil*: microdados de 2021 a 2025. Disponível em: https://www.stateofdata.com.br.
* STACK OVERFLOW. *Stack Overflow Developer Survey*: microdados de 2021 a 2025. Disponível em: https://survey.stackoverflow.co.
* BRASIL. Ministério do Trabalho e Emprego. PDET. *Microdados do Novo CAGED*, jan./2021 a dez./2025.
* BRASIL. Ministério do Trabalho e Emprego. *Classificação Brasileira de Ocupações (CBO 2002)*. Disponível em: https://cbo.mte.gov.br.
* BANCO CENTRAL DO BRASIL. *Sistema Gerenciador de Séries Temporais*, série 1: PTAX (venda).
* IBGE. *Índice Nacional de Preços ao Consumidor Amplo (IPCA)*.
