"""Gera o modelo (TMDL) e as páginas (PBIR) do Painel_carreira a partir de data/clean/painel/*.csv.

Rode com o Power BI Desktop FECHADO:  python powerbi/gera_painel.py
Depois abra powerbi/Painel_carreira.pbip e clique em Atualizar.
"""
import json, re, shutil, uuid
from pathlib import Path
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
PAINEL = RAIZ / "data" / "clean" / "painel"
PROJ = Path(__file__).resolve().parent
SM = PROJ / "Painel_carreira.SemanticModel" / "definition"
RD = PROJ / "Painel_carreira.Report" / "definition"
SCHEMA_VIS = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/1.0.0/schema.json"
SCHEMA_PAG = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/1.0.0/schema.json"

AZUL, LARANJA, VERDE, CINZA, ESCURO = "#1f5fbf", "#f07f2e", "#12a37a", "#9aa3ad", "#1f2937"
uid = lambda: str(uuid.uuid4())

# --------------------------------------------------------------------------- modelo
ORDENA = {  # coluna -> coluna de ordenação
    ("p1_escolaridade", "ensino"): "ordem", ("p1_nivel", "ensino"): "ordem",
    ("p1_nivel", "nivel"): "ordem_nivel", ("p2_profissao_nivel", "nivel"): "ordem_nivel",
    ("p2_escolaridade", "grupo"): "ordem", ("s_formacao", "escolaridade"): "ordem",
}
PCT, BRL, IDX, INT = "0.0%", "#,##0", "0.00", "#,##0"
SINAL = "+0%;-0%;0%"
MEDIDAS = {  # tabela -> [(nome, DAX, formato)]
    "p1_escolaridade": [
        ("P1 Salário mediano", "SUM('p1_escolaridade'[salario_mediano])", BRL),
        ("P1 vs graduação", "SUM('p1_escolaridade'[vs_graduacao])", SINAL),
        ("P1 Salário da graduação", "CALCULATE(SUM('p1_escolaridade'[salario_mediano]), 'p1_escolaridade'[ensino] = \"Graduação\")", BRL),
        ("P1 Mestrado vs graduação", "CALCULATE(SUM('p1_escolaridade'[vs_graduacao]), 'p1_escolaridade'[ensino] = \"Mestrado\")", SINAL),
        ("P1 Doutorado vs graduação", "CALCULATE(SUM('p1_escolaridade'[vs_graduacao]), 'p1_escolaridade'[ensino] = \"Doutorado\")", SINAL),
        ("P1 Profissionais", "SUM('p1_escolaridade'[pessoas])", INT),
        ("Júnior", "SUM('p1_escolaridade'[pct_Júnior]) / 100", "0%"),
        ("Pleno", "SUM('p1_escolaridade'[pct_Pleno]) / 100", "0%"),
        ("Sênior", "SUM('p1_escolaridade'[pct_Sênior]) / 100", "0%"),
        ("Especialista", "SUM('p1_escolaridade'[pct_Especialista/Staff+]) / 100", "0%"),
        ("Gestor", "SUM('p1_escolaridade'[pct_Gestor]) / 100", "0%"),
    ],
    "p1_nivel": [
        ("P1 Prêmio no mesmo nível", "AVERAGE('p1_nivel'[premio_vs_graduacao])", SINAL),
        ("P1 Salário no nível", "AVERAGE('p1_nivel'[salario_mediano])", BRL),
        ("P1 Mestrado no mesmo nível", "CALCULATE(AVERAGE('p1_nivel'[premio_vs_graduacao]), 'p1_nivel'[ensino] = \"Mestrado\", 'p1_nivel'[nivel] = \"Pleno\")", SINAL),
    ],
    "p2_escolaridade": [
        ("P2 Prêmio por escolaridade", "AVERAGE('p2_escolaridade'[premio])", SINAL),
        ("P2 Prêmio geral", "CALCULATE(AVERAGE('p2_escolaridade'[premio]), 'p2_escolaridade'[grupo] = \"Todas as escolaridades\")", "+0.0%;-0.0%"),
        ("P2 Salário de dados", "CALCULATE(AVERAGE('p2_escolaridade'[salario_dados]), 'p2_escolaridade'[grupo] = \"Todas as escolaridades\")", BRL),
        ("P2 Salário do dev reponderado", "CALCULATE(AVERAGE('p2_escolaridade'[dev_reponderado]), 'p2_escolaridade'[grupo] = \"Todas as escolaridades\")", BRL),
        ("P2 Prêmio sem devs de dados", "CALCULATE(AVERAGE('p2_escolaridade'[premio_sem_dados_no_so]), 'p2_escolaridade'[grupo] = \"Todas as escolaridades\")", "+0.0%;-0.0%"),
    ],
    "p2_profissao_nivel": [
        ("P2 Prêmio", "AVERAGE('p2_profissao_nivel'[premio])", SINAL),
        ("Profissional de dados", "AVERAGE('p2_profissao_nivel'[salario_dados])", BRL),
        ("Dev de mesmo perfil", "AVERAGE('p2_profissao_nivel'[dev_reponderado])", BRL),
    ],
    "p3_brasil_ano": [
        ("P3 Admissões", "SUM('p3_brasil_ano'[admissoes_dados])", INT),
        ("P3 Admissões 2021", "CALCULATE(SUM('p3_brasil_ano'[admissoes_dados]), 'p3_brasil_ano'[ano] = 2021)", INT),
        ("P3 Admissões 2025", "CALCULATE(SUM('p3_brasil_ano'[admissoes_dados]), 'p3_brasil_ano'[ano] = 2025)", INT),
        ("P3 Variação 2021-2025", "DIVIDE([P3 Admissões 2025], [P3 Admissões 2021]) - 1", SINAL),
    ],
    "p3_uf": [
        ("Crescimento das admissões", "AVERAGE('p3_uf'[crescimento_admissoes_2021_2025])", SINAL),
        ("Índice de oportunidade", "AVERAGE('p3_uf'[indice_oportunidade])", IDX),
        ("Índice 2025", "AVERAGE('p3_uf'[indice_oportunidade_2025])", IDX),
        ("Admissões de dados 2025", "SUM('p3_uf'[admissoes_dados_2025])", INT),
        ("Profissionais (State of Data)", "SUM('p3_uf'[profissionais_dados])", INT),
    ],
    "s_formacao": [
        ("Júnior de dados (State of Data)", "AVERAGE('s_formacao'[salario_junior_sod])", BRL),
        ("Dev até 2 anos (Stack Overflow)", "AVERAGE('s_formacao'[salario_dev_so])", BRL),
        ("Admitido até 29 anos (CAGED)", "AVERAGE('s_formacao'[salario_admissao_jovens_caged])", BRL),
        ("S Júnior com graduação", "CALCULATE(AVERAGE('s_formacao'[salario_junior_sod]), 's_formacao'[escolaridade] = \"Graduação\")", BRL),
        ("S Estudantes nas contratações", "CALCULATE(AVERAGE('s_formacao'[pct_admissoes_jovens_caged]), 's_formacao'[escolaridade] = \"Estudante de graduação\")", "0%"),
    ],
    "s_cargo_junior": [
        ("Salário do Júnior", "AVERAGE('s_cargo_junior'[salario_mediano])", BRL),
    ],
    "s_dados_uf": [
        ("Jovens admitidos 2025", "SUM('s_dados_uf'[jovens_admitidos_2025])", INT),
        ("Variação jovens 2021-2025", "AVERAGE('s_dados_uf'[crescimento_jovens_2021_2025])", SINAL),
        ("Júnior de dados (SoD)", "AVERAGE('s_dados_uf'[salario_junior])", BRL),
        ("Admissão de jovens 2025", "AVERAGE('s_dados_uf'[salario_admissao_jovem_2025])", BRL),
        ("Índice P3", "AVERAGE('s_dados_uf'[indice_oportunidade_p3])", IDX),
        ("Índice P3 2025", "AVERAGE('s_dados_uf'[indice_oportunidade_p3_2025])", IDX),
    ],
    "s_devs_uf": [
        ("Jovens devs admitidos 2025", "SUM('s_devs_uf'[jovens_dev_2025])", INT),
        ("Variação jovens devs 2021-2025", "AVERAGE('s_devs_uf'[crescimento_jovens_dev])", SINAL),
        ("Salário de admissão dev 2025", "AVERAGE('s_devs_uf'[salario_admissao_jovem_dev_2025])", BRL),
        ("Saldo de vagas dev 2025", "SUM('s_devs_uf'[saldo_dev_2025])", "+#,##0;-#,##0;0"),
    ],
    "s_remoto": [
        ("Júnior presencial ou híbrido", "AVERAGE('s_remoto'[presencial ou híbrido])", BRL),
        ("Júnior 100% remoto", "AVERAGE('s_remoto'[100% remoto])", BRL),
        ("Prêmio do Júnior remoto", "AVERAGE('s_remoto'[prêmio do remoto])", SINAL),
    ],
}


def nome_tmdl(n):
    return n if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", n) else "'" + n.replace("'", "''") + "'"


def tipo(serie):
    if pd.api.types.is_bool_dtype(serie) or not pd.api.types.is_numeric_dtype(serie):
        return "string", "type text", None
    if pd.api.types.is_integer_dtype(serie):
        return "int64", "Int64.Type", "0"
    return "double", "type number", None


def tabela_tmdl(nome, df):
    cols = []
    tipos_m = []
    for c in df.columns:
        dt, tm, fmt = tipo(df[c])
        tipos_m.append(f'{{"{c}", {tm}}}')
        linhas = [f"\tcolumn {nome_tmdl(c)}", f"\t\tdataType: {dt}"]
        if fmt:
            linhas.append(f"\t\tformatString: {fmt}")
        linhas += [f"\t\tlineageTag: {uid()}", "\t\tsummarizeBy: none", f"\t\tsourceColumn: {c}"]
        if (nome, c) in ORDENA:
            linhas.append(f"\t\tsortByColumn: {nome_tmdl(ORDENA[(nome, c)])}")
        linhas += ["", "\t\tannotation SummarizationSetBy = User", ""]
        cols.append("\n".join(linhas))
    medidas = []
    for m, dax, fmt in MEDIDAS.get(nome, []):
        medidas.append("\n".join([f"\tmeasure {nome_tmdl(m)} = {dax}", f"\t\tformatString: {fmt}",
                                  f"\t\tlineageTag: {uid()}", ""]))
    m = "\n".join([
        "\t\t\t\tlet",
        f'\t\t\t\t    Fonte = Csv.Document(File.Contents(PastaPainel & "{nome}.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),',
        "\t\t\t\t    Cabecalho = Table.PromoteHeaders(Fonte, [PromoteAllScalars = true]),",
        '\t\t\t\t    Vazios = Table.ReplaceValue(Cabecalho, "", null, Replacer.ReplaceValue, Table.ColumnNames(Cabecalho)),',
        f'\t\t\t\t    Tipos = Table.TransformColumnTypes(Vazios, {{{", ".join(tipos_m)}}}, "en-US")',
        "\t\t\t\tin",
        "\t\t\t\t    Tipos",
    ])
    return "\n".join([f"table {nome_tmdl(nome)}", f"\tlineageTag: {uid()}", "", *medidas, *cols,
                      f"\tpartition {nome_tmdl(nome)} = m", "\t\tmode: import", "\t\tsource =", m, "",
                      "\tannotation PBI_ResultType = Table", ""])


tabelas = {p.stem: pd.read_csv(p) for p in sorted(PAINEL.glob("*.csv"))}
# o Power BI ignora maiúsculas: medida não pode repetir coluna da tabela nem outra medida do modelo
_todas = [m.lower() for ms in MEDIDAS.values() for m, _, _ in ms]
_conf = {m for m in _todas if _todas.count(m) > 1}
_conf |= {m.lower() for t, ms in MEDIDAS.items() for m, _, _ in ms if m.lower() in {c.lower() for c in tabelas[t].columns}}
assert not _conf, f"nomes de medida em conflito: {_conf}"
(SM / "tables").mkdir(exist_ok=True)
for antigo in (SM / "tables").glob("*.tmdl"):
    antigo.unlink()
for nome, df in tabelas.items():
    (SM / "tables" / f"{nome}.tmdl").write_text(tabela_tmdl(nome, df), encoding="utf-8")

pasta = str(PAINEL).replace("/", "\\") + "\\"
(SM / "expressions.tmdl").write_text(
    f'expression PastaPainel = "{pasta}" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]\n'
    f"\tlineageTag: {uid()}\n\n\tannotation PBI_ResultType = Text\n\n\tannotation PBI_NavigationStepName = Navegação\n",
    encoding="utf-8")

model = (SM / "model.tmdl").read_text(encoding="utf-8")
model = re.sub(r"\n(ref table .*\n)+", "\n", model).rstrip() + "\n\n"
if "defaultPowerBIDataSourceVersion" not in model:  # sem isso o Desktop recusa partições M
    model = model.replace("\tculture: pt-BR\n", "\tculture: pt-BR\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n"
                          "\tsourceQueryCulture: pt-BR\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n", 1)
ordem = json.dumps(["PastaPainel", *tabelas], ensure_ascii=False)
if "PBI_QueryOrder" not in model:
    model = model.replace("annotation PBI_ProTooling", f"annotation PBI_QueryOrder = {ordem}\n\nannotation PBI_ProTooling")
model += "".join(f"ref table {nome_tmdl(n)}\n" for n in tabelas)
(SM / "model.tmdl").write_text(model, encoding="utf-8")
cache = SM.parent / ".pbi" / "cache.abf"
if cache.exists():
    cache.unlink()  # o cache era do modelo vazio; o Desktop recria ao atualizar

# --------------------------------------------------------------------------- relatório
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
txt = lambda s: lit("'" + s.replace("'", "''") + "'")
cor = lambda c: {"solid": {"color": txt(c)}}


def campo(tab, prop, medida=True):
    tipo_ = "Measure" if medida else "Column"
    return {tipo_: {"Expression": {"SourceRef": {"Entity": tab}}, "Property": prop}}


def proj(tab, prop, medida=True, rotulo=None):
    p = {"field": campo(tab, prop, medida), "queryRef": f"{tab}.{prop}", "nativeQueryRef": prop}
    if rotulo:
        p["displayName"] = rotulo
    return p


def titulo(texto):
    return {"title": [{"properties": {"show": lit("true"), "text": txt(texto), "fontSize": lit("12D"),
                                      "bold": lit("true"), "fontColor": cor(ESCURO)}}]}


class Pagina:
    def __init__(self, nome, exibicao):
        self.nome, self.exibicao, self.visuais, self.z = nome, exibicao, [], 1000

    def add(self, nome, x, y, w, h, visual, titulo_txt=None, filtros=None):
        cont = {"$schema": SCHEMA_VIS, "name": nome,
                "position": {"x": x, "y": y, "z": self.z, "width": w, "height": h, "tabOrder": len(self.visuais)},
                "visual": visual}
        if titulo_txt:
            visual.setdefault("visualContainerObjects", {}).update(titulo(titulo_txt))
        if filtros:
            cont["filterConfig"] = {"filters": filtros}
        visual.setdefault("drillFilterOtherVisuals", True)
        self.visuais.append(cont)
        self.z += 1

    def cabecalho(self, t, sub):
        par = [{"textRuns": [{"value": t, "textStyle": {"fontWeight": "bold", "fontSize": "20pt", "color": ESCURO}}]},
               {"textRuns": [{"value": sub, "textStyle": {"fontSize": "11pt", "color": "#4b5563"}}]}]
        self.add("v00Cabecalho", 20, 8, 1240, 68,
                 {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": par}}]}})

    def cards(self, tab_medidas, slicer=None):
        n = len(tab_medidas) + (1 if slicer else 0)
        w = (1240 - 15 * (n - 1)) / n
        for i, (tab, med, rot) in enumerate(tab_medidas):
            self.add(f"v0{i + 1}Card", 20 + i * (w + 15), 84, round(w), 96, {
                "visualType": "card",
                "query": {"queryState": {"Values": {"projections": [proj(tab, med, rotulo=rot)]}}},
                "objects": {"labels": [{"properties": {"fontSize": lit("24D"), "color": cor(AZUL)}}],
                            "categoryLabels": [{"properties": {"show": lit("true"), "fontSize": lit("10D")}}]},
                "visualContainerObjects": {"background": [{"properties": {"show": lit("true"), "color": cor("#f3f6fb")}}]},
            })
        if slicer:
            tab, col, rot, modo = slicer
            i = len(tab_medidas)
            self.slicer("v09Filtro", 20 + i * (w + 15), 84, round(w), 96, tab, col, rot, modo)

    def slicer(self, nome, x, y, w, h, tab, col, rot, modo="Dropdown"):
        self.add(nome, x, y, w, h, {
            "visualType": "slicer",
            "query": {"queryState": {"Values": {"projections": [proj(tab, col, False, rot)]}}},
            "objects": {"data": [{"properties": {"mode": txt(modo)}}],
                        "header": [{"properties": {"show": lit("true"), "text": txt(rot)}}]},
        })

    def grafico(self, nome, x, y, w, h, tipo_, titulo_txt, cat, valores, serie=None, ordem=None,
                cores=None, rotulos=True, filtros=None, extra=None):
        qs = {"Category": {"projections": [proj(*cat[:2], False, cat[2] if len(cat) > 2 else None)]},
              "Y": {"projections": [proj(t, m) for t, m in valores]}}
        if serie:
            qs["Series"] = {"projections": [proj(*serie, False)]}
        query = {"queryState": qs}
        if ordem:
            (t, p, med), direcao = ordem
            query["sortDefinition"] = {"sort": [{"field": campo(t, p, med), "direction": direcao}], "isDefaultSort": True}
        obj = {"labels": [{"properties": {"show": lit("true" if rotulos else "false")}}]}
        if cores:
            obj["dataPoint"] = ([{"properties": {"fill": cor(cores[0])}}] if len(cores) == 1 else
                                [{"properties": {"fill": cor(c)}, "selector": {"metadata": f"{t}.{m}"}}
                                 for c, (t, m) in zip(cores, valores)])
        if extra:
            obj.update(extra)
        self.add(nome, x, y, w, h, {"visualType": tipo_, "query": query, "objects": obj}, titulo_txt, filtros)

    def dispersao(self, nome, x, y, w, h, titulo_txt, tab, cat, mx, my, tamanho=None, serie=None, filtros=None):
        qs = {"Category": {"projections": [proj(tab, cat, False)]},
              "X": {"projections": [proj(tab, mx)]}, "Y": {"projections": [proj(tab, my)]}}
        if tamanho:
            qs["Size"] = {"projections": [proj(tab, tamanho)]}
        if serie:
            qs["Series"] = {"projections": [proj(tab, serie, False)]}
        self.add(nome, x, y, w, h, {
            "visualType": "scatterChart", "query": {"queryState": qs},
            "objects": {"categoryLabels": [{"properties": {"show": lit("true"), "fontSize": lit("9D")}}],
                        "dataPoint": [{"properties": {"fill": cor(AZUL)}}]}}, titulo_txt, filtros)

    def tabela(self, nome, x, y, w, h, titulo_txt, colunas, ordem=None, filtros=None):
        query = {"queryState": {"Values": {"projections": [proj(t, p, med, rot) for t, p, med, rot in colunas]}}}
        if ordem:
            (t, p, med), direcao = ordem
            query["sortDefinition"] = {"sort": [{"field": campo(t, p, med), "direction": direcao}], "isDefaultSort": True}
        self.add(nome, x, y, w, h, {"visualType": "tableEx", "query": query,
                                    "objects": {"total": [{"properties": {"totals": lit("false")}}]}}, titulo_txt, filtros)

    def grava(self):
        d = RD / "pages" / self.nome
        (d / "visuals").mkdir(parents=True, exist_ok=True)
        (d / "page.json").write_text(json.dumps({"$schema": SCHEMA_PAG, "name": self.nome, "displayName": self.exibicao,
                                                 "displayOption": "FitToPage", "height": 720, "width": 1280},
                                                ensure_ascii=False, indent=2), encoding="utf-8")
        for v in self.visuais:
            vd = d / "visuals" / v["name"]
            vd.mkdir(parents=True, exist_ok=True)
            (vd / "visual.json").write_text(json.dumps(v, ensure_ascii=False, indent=2), encoding="utf-8")


def filtro_dentro():  # tira do índice as UFs pequenas (coluna fora = True)
    return [{"name": "SoUFsComparaveis", "field": campo("p3_uf", "fora", False), "type": "Categorical",
             "filter": {"Version": 2, "From": [{"Name": "p", "Entity": "p3_uf", "Type": 0}],
                        "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": "fora"}}],
                                                        "Values": [[{"Literal": {"Value": "'False'"}}]]}}}]}}]


paginas = []

# ---- P1
p = Pagina("pg01Escolaridade", "P1 · Escolaridade")
p.cabecalho("P1 · Como o salário e a senioridade variam por escolaridade?",
            "O salário sobe a cada degrau, mas parte disso é senioridade. No mesmo nível, só mestrado e doutorado pagam a mais (+18% a +26%); a pós fica entre 0% e +5%.")
p.cards([("p1_escolaridade", "P1 Salário da graduação", "Salário mediano com graduação (R$ 2025)"),
         ("p1_escolaridade", "P1 Mestrado vs graduação", "Mestrado vs. graduação (bruto)"),
         ("p1_nivel", "P1 Mestrado no mesmo nível", "Mestrado vs. graduação no Pleno"),
         ("p1_escolaridade", "P1 Profissionais", "Profissionais de dados analisados")])
p.grafico("v10SalarioEscolaridade", 20, 192, 610, 250, "clusteredColumnChart",
          "Salário mediano por escolaridade (R$ de 2025)", ("p1_escolaridade", "ensino", "Escolaridade"),
          [("p1_escolaridade", "P1 Salário mediano")], ordem=(("p1_escolaridade", "ensino", False), "Ascending"), cores=[AZUL])
niveis = ["Júnior", "Pleno", "Sênior", "Especialista", "Gestor"]
p.grafico("v11Senioridade", 650, 192, 610, 250, "hundredPercentStackedBarChart",
          "Quem tem mais escolaridade é mais sênior (% de cada nível)", ("p1_escolaridade", "ensino", "Escolaridade"),
          [("p1_escolaridade", n) for n in niveis], ordem=(("p1_escolaridade", "ensino", False), "Ascending"),
          cores=["#9ec5fe", "#5b9bf0", AZUL, "#173f80", LARANJA])
p.grafico("v12PremioMesmoNivel", 20, 456, 1030, 250, "clusteredColumnChart",
          "No mesmo nível, só mestrado e doutorado pagam mais que a graduação", ("p1_nivel", "ensino", "Escolaridade"),
          [("p1_nivel", "P1 Prêmio no mesmo nível")], serie=("p1_nivel", "nivel"),
          ordem=(("p1_nivel", "ensino", False), "Ascending"))
p.slicer("v13FiltroNivel", 1065, 456, 195, 250, "p1_nivel", "nivel", "Nível", "Basic")
paginas.append(p)

# ---- P2
p = Pagina("pg02DadosDev", "P2 · Dados × Dev")
p.cabecalho("P2 · Dados paga mais que desenvolvimento?",
            "Sim, +7,2% com a mesma escolaridade e experiência. Na entrada empata (o analista ganha 24% menos); do Pleno em diante, engenharia, ciência de dados e ML/IA passam à frente.")
p.cards([("p2_escolaridade", "P2 Prêmio geral", "Prêmio de dados sobre o dev"),
         ("p2_escolaridade", "P2 Salário de dados", "Profissional de dados (mediana, R$)"),
         ("p2_escolaridade", "P2 Salário do dev reponderado", "Dev de mesmo perfil (mediana, R$)"),
         ("p2_escolaridade", "P2 Prêmio sem devs de dados", "Prêmio sem devs de perfil de dados")])
p.grafico("v10PremioProfissao", 20, 192, 610, 260, "clusteredColumnChart",
          "Prêmio de dados sobre o dev, por profissão e nível", ("p2_profissao_nivel", "profissao", "Profissão"),
          [("p2_profissao_nivel", "P2 Prêmio")], serie=("p2_profissao_nivel", "nivel"))
p.grafico("v11PremioEscolaridade", 650, 192, 610, 260, "clusteredBarChart",
          "Prêmio de dados por escolaridade", ("p2_escolaridade", "grupo", "Escolaridade"),
          [("p2_escolaridade", "P2 Prêmio por escolaridade")], ordem=(("p2_escolaridade", "grupo", False), "Ascending"), cores=[AZUL])
p.slicer("v12FiltroNivel", 20, 466, 190, 240, "p2_profissao_nivel", "nivel", "Nível", "Basic")
p.grafico("v13DadosVsDev", 225, 466, 1035, 240, "clusteredColumnChart",
          "Salário mediano: profissional de dados × dev de mesmo perfil (R$ de 2025, escolha o nível ao lado)",
          ("p2_profissao_nivel", "profissao", "Profissão"),
          [("p2_profissao_nivel", "Profissional de dados"), ("p2_profissao_nivel", "Dev de mesmo perfil")], cores=[AZUL, LARANJA])
paginas.append(p)

# ---- P3
p = Pagina("pg03Estados", "P3 · Estados")
p.cabecalho("P3 · Em quais estados a contratação em dados mais cresce e a concorrência é menor?",
            "DF é o único nos dois critérios. SP tem a menor concorrência entre os grandes, mas contratou 31% menos. SC (+6%) e RS (−7%) sustentaram a contratação.")
p.cards([("p3_brasil_ano", "P3 Admissões 2021", "Admissões em dados no Brasil, 2021"),
         ("p3_brasil_ano", "P3 Admissões 2025", "Admissões em dados no Brasil, 2025"),
         ("p3_brasil_ano", "P3 Variação 2021-2025", "Variação 2021 → 2025")],
        slicer=("p3_uf", "regiao", "Região", "Dropdown"))
p.dispersao("v10DemandaConcorrencia", 20, 192, 640, 514,
            "Demanda × concorrência: o ideal é o canto superior direito (índice > 1 e queda menor)",
            "p3_uf", "uf", "Crescimento das admissões", "Índice de oportunidade", "Admissões de dados 2025",
            filtros=filtro_dentro())
p.grafico("v11AdmissoesAno", 675, 192, 585, 165, "lineChart", "Admissões com carteira em ocupações de dados",
          ("p3_brasil_ano", "ano", "Ano"), [("p3_brasil_ano", "P3 Admissões")], cores=[AZUL])
p.grafico("v12IndiceUF", 675, 370, 585, 336, "clusteredBarChart",
          "Índice de oportunidade por UF (acima de 1 = menos concorrência)", ("p3_uf", "uf", "UF"),
          [("p3_uf", "Índice de oportunidade")], ordem=(("p3_uf", "Índice de oportunidade", True), "Descending"),
          cores=[AZUL], filtros=filtro_dentro())
paginas.append(p)

# ---- Síntese · dados
p = Pagina("pg04SinteseDados", "Síntese · Mercado de dados")
p.cabecalho("Síntese · Caminho 1: mercado de dados",
            "Termine a graduação. Melhor UF: SP (55% das contratações de jovens, menor concorrência) · Alternativa: DF · Aposta: SC (+13%) · Evitar: RJ e MG.")
p.cards([("s_formacao", "S Júnior com graduação", "Júnior de dados com graduação (R$)"),
         ("s_formacao", "S Estudantes nas contratações", "Contratações de jovens que são estudantes"),
         ("s_dados_uf", "Jovens admitidos 2025", "Jovens admitidos em 2025 (UFs filtradas)")],
        slicer=("s_dados_uf", "uf", "UF", "Dropdown"))
p.dispersao("v10EstadoJunior", 20, 192, 620, 300,
            "Contratação de jovens (2021→2025) × índice de oportunidade da P3", "s_dados_uf", "uf",
            "Variação jovens 2021-2025", "Índice P3", "Jovens admitidos 2025")
p.tabela("v11TabelaUF", 655, 192, 605, 300, "Mercado de dados por UF",
         [("s_dados_uf", "uf", False, "UF"), ("s_dados_uf", "Jovens admitidos 2025", True, "Jovens admitidos 2025"),
          ("s_dados_uf", "Variação jovens 2021-2025", True, "2021→2025"),
          ("s_dados_uf", "Admissão de jovens 2025", True, "Admissão jovem (R$)"),
          ("s_dados_uf", "Júnior de dados (SoD)", True, "Júnior SoD (R$)"),
          ("s_dados_uf", "Índice P3", True, "Índice P3")],
         ordem=(("s_dados_uf", "Jovens admitidos 2025", True), "Descending"))
p.grafico("v12Formacao", 20, 506, 620, 200, "clusteredColumnChart",
          "Salário de entrada por escolaridade nas três bases (R$)", ("s_formacao", "escolaridade", "Escolaridade"),
          [("s_formacao", "Júnior de dados (State of Data)"), ("s_formacao", "Dev até 2 anos (Stack Overflow)"),
           ("s_formacao", "Admitido até 29 anos (CAGED)")], ordem=(("s_formacao", "escolaridade", False), "Ascending"),
          cores=[AZUL, LARANJA, VERDE], rotulos=False)
p.grafico("v13Cargo", 655, 506, 605, 200, "clusteredBarChart", "Salário do Júnior por cargo (State of Data, R$)",
          ("s_cargo_junior", "cargo", "Cargo"), [("s_cargo_junior", "Salário do Júnior")],
          serie=("s_cargo_junior", "grupo"), ordem=(("s_cargo_junior", "Salário do Júnior", True), "Descending"))
paginas.append(p)

# ---- Síntese · devs
p = Pagina("pg05SinteseDevs", "Síntese · Mercado tech (devs)")
p.cabecalho("Síntese · Caminho 2: mercado tech (devs)",
            "Melhor UF: SC (jovens devs +10%, maior salário de admissão) · Volume: SP (55% do país) · Alternativa: RS · Evitar: RJ, MG e PR. Fonte: CAGED, analista de desenvolvimento de sistemas até 29 anos.")
p.cards([("s_devs_uf", "Jovens devs admitidos 2025", "Jovens devs admitidos em 2025"),
         ("s_devs_uf", "Salário de admissão dev 2025", "Salário de admissão (R$, média das UFs)"),
         ("s_devs_uf", "Saldo de vagas dev 2025", "Saldo de vagas dev em 2025")],
        slicer=("s_devs_uf", "uf", "UF", "Dropdown"))
p.dispersao("v10EstadoDev", 20, 192, 620, 300,
            "Contratação de jovens devs (2021→2025) × salário de admissão em 2025", "s_devs_uf", "uf",
            "Variação jovens devs 2021-2025", "Salário de admissão dev 2025", "Jovens devs admitidos 2025")
p.tabela("v11TabelaUF", 655, 192, 605, 300, "Mercado tech por UF",
         [("s_devs_uf", "uf", False, "UF"), ("s_devs_uf", "Jovens devs admitidos 2025", True, "Jovens devs 2025"),
          ("s_devs_uf", "Variação jovens devs 2021-2025", True, "2021→2025"),
          ("s_devs_uf", "Salário de admissão dev 2025", True, "Admissão (R$)"),
          ("s_devs_uf", "Saldo de vagas dev 2025", True, "Saldo de vagas")],
         ordem=(("s_devs_uf", "Jovens devs admitidos 2025", True), "Descending"))
p.grafico("v12Variacao", 20, 506, 620, 200, "clusteredColumnChart",
          "Variação das admissões de jovens devs, 2021 → 2025", ("s_devs_uf", "uf", "UF"),
          [("s_devs_uf", "Variação jovens devs 2021-2025")],
          ordem=(("s_devs_uf", "Variação jovens devs 2021-2025", True), "Descending"), cores=[AZUL])
p.grafico("v13Remoto", 655, 506, 605, 200, "clusteredColumnChart",
          "Fora de SP: o Júnior 100% remoto ganha mais que o presencial (R$)", ("s_remoto", "grupo", "Região"),
          [("s_remoto", "Júnior presencial ou híbrido"), ("s_remoto", "Júnior 100% remoto")], cores=[CINZA, AZUL], rotulos=False)
paginas.append(p)

pages = RD / "pages"
for d in pages.iterdir():
    if d.is_dir():
        shutil.rmtree(d)
for p in paginas:
    p.grava()
(pages / "pages.json").write_text(json.dumps({
    "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json",
    "pageOrder": [p.nome for p in paginas], "activePageName": paginas[0].nome}, ensure_ascii=False, indent=2), encoding="utf-8")

# validação: todo JSON abre e toda referência existe no modelo
nomes = {t: set(df.columns) | {m for m, _, _ in MEDIDAS.get(t, [])} for t, df in tabelas.items()}
erros = []
for f in RD.rglob("*.json"):
    j = json.loads(f.read_text(encoding="utf-8"))
    for ent, prop in re.findall(r'"Entity": "([^"]+)"\}\}, "Property": "([^"]+)"', json.dumps(j, ensure_ascii=False)):
        if prop not in nomes.get(ent, ()):
            erros.append(f"{f.parent.name}: {ent}.{prop}")
print("tabelas:", len(tabelas), "| medidas:", sum(map(len, MEDIDAS.values())),
      "| páginas:", len(paginas), "| visuais:", sum(len(p.visuais) for p in paginas))
print("referências inválidas:", erros or "nenhuma")
