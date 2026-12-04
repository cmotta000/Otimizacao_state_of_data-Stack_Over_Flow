"""Gera reports/trabalho_final.pdf a partir de reports/fonte/trabalho_final.md.

Markdown -> HTML (mistune) -> PDF (Chrome headless). As figuras vêm de figuras/*.png (gravadas pelo
notebooks/analise/perguntas_p1_p2_p3.ipynb); a margem branca de cada PNG é recortada antes de entrar no PDF.

Uso (no venv do projeto):  python reports/fonte/gera_pdf.py
"""
import json
import re
import subprocess
import tempfile
from pathlib import Path

import mistune
from PIL import Image, ImageChops

FONTE = Path(__file__).resolve().parent
REPO = FONTE.parents[1]
SAIDA = REPO / "reports" / "trabalho_final.pdf"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
TMP = Path(tempfile.gettempdir()) / "trabalho_final_pdf"
TMP.mkdir(exist_ok=True)


def recorta(rel: str) -> str:
    """tira a margem branca do PNG do Plotly, para o gráfico não deixar espaço vazio no PDF"""
    im = Image.open(REPO / rel).convert("RGB")
    caixa = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
    destino = TMP / Path(rel).name
    im.crop((max(caixa[0] - 8, 0), max(caixa[1] - 8, 0),
             min(caixa[2] + 8, im.width), min(caixa[3] + 8, im.height))).save(destino)
    return destino.as_uri()


md = (FONTE / "trabalho_final.md").read_text(encoding="utf-8")
corpo = mistune.create_markdown(escape=False, plugins=["table"])(md)
# altura de cada gráfico (mm), ajustada para as páginas fecharem sem espaço em branco (reports/fonte/alturas.json)
ARQ_ALTURAS = FONTE / "alturas.json"
ALTURAS = json.loads(ARQ_ALTURAS.read_text(encoding="utf-8")) if ARQ_ALTURAS.exists() else {}


def figura(m) -> str:
    nome = Path(m.group(1)).stem
    altura = ALTURAS.get(nome, 92)
    return f'<figure><img src="{recorta(m.group(1))}" alt="{m.group(2)}" style="max-height:{altura}mm"></figure>'


corpo = re.sub(r'<p><img src="(figuras/[^"]+)" alt="([^"]*)" /></p>', figura, corpo)
assert 'src="figuras/' not in corpo, "figura sem caminho absoluto"

CSS = """
@page { size: A4; margin: 12mm 13mm 13mm 13mm;
  @bottom-right { content: counter(page) " / " counter(pages); font: 7.5pt Arial; color: #888; } }
body { font-family: "Segoe UI", Arial, sans-serif; font-size: 10pt; line-height: 1.42; color: #1b2128; margin: 0; }
h1, h2, h3 { font-family: "Segoe UI Semibold", "Segoe UI", Arial, sans-serif; color: #10324f; line-height: 1.2; }
h2 { font-size: 14pt; border-bottom: 2px solid #257de0; padding-bottom: 2px; margin: 12px 0 6px; break-after: avoid; }
p { margin: 0 0 7px; } ul, ol { margin: 0 0 5px; padding-left: 17px; } li { margin-bottom: 1px; }
p, li { orphans: 2; widows: 2; }
strong { color: #0f2236; }
table { border-collapse: collapse; width: 100%; font-size: 8.6pt; line-height: 1.25; margin: 4px 0 7px; }
tr { break-inside: avoid; } thead { display: table-header-group; }
th { background: #eef3f9; color: #10324f; text-align: left; }
th, td { border: 1px solid #d5dde6; padding: 2px 4px; vertical-align: top; }
code { font-family: Consolas, monospace; font-size: 7.8pt; background: #eef1f4; padding: 0 2px; border-radius: 3px; }
figure { margin: 4px 0 6px; break-inside: avoid; text-align: center; }
figure img { max-width: 100%; }
em { color: #444; }
.capa { border-bottom: 3px solid #257de0; padding-bottom: 6px; margin-bottom: 4px; }
.titulo { font-size: 18pt; margin: 0 0 3px; border: 0; }
.sub { font-size: 10.5pt; color: #444; margin: 0 0 4px; }
.meta { font-size: 9.5pt; color: #333; margin: 0 0 4px; }
.sumario { font-size: 8.8pt; color: #444; margin: 0; }
h3 { font-size: 11.5pt; margin: 10px 0 5px; break-after: avoid; }
"""
html = f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<title>O que vale a pena para quem quer começar em dados no Brasil?</title><style>{CSS}</style></head><body>{corpo}</body></html>"""
arq_html = TMP / "trabalho_final.html"
arq_html.write_text(html, encoding="utf-8")

r = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--allow-file-access-from-files",
                    f"--print-to-pdf={SAIDA}", arq_html.as_uri()], capture_output=True, text=True, timeout=180)
print(r.returncode, SAIDA, SAIDA.stat().st_size if SAIDA.exists() else "NÃO GEROU")
