"""Typeset the research reports without contacting an external service."""

import subprocess
from common import PHASE
from weasyprint import HTML

CSS = """
@page { size:A4; margin:19mm 20mm 19mm;
 @bottom-left { content:'YELLOW–BOHAI SST  •  PHASE 6'; color:#466371;font:8pt sans-serif; }
 @bottom-right { content:counter(page); color:#00726a;font:9pt sans-serif; } }
body { color:#193949;font:10.5pt/1.55 'Noto Sans','Noto Sans CJK SC',sans-serif; }
h1 { font-size:24pt;line-height:1.18;border-top:4pt solid #11736f;padding-top:13pt;margin:0 0 16pt; }
h2 { color:#07635f;font-size:15pt;line-height:1.24;margin:18pt 0 8pt;break-after:avoid; }
h3 { color:#07635f;font-size:12pt;break-after:avoid; }
p { margin:7pt 0 10pt; }
figure { margin:13pt 0 15pt;break-inside:avoid; }
figure img { width:100%; }
figcaption { color:#426575;font-size:8.8pt;margin-top:4pt; }
table { border-collapse:collapse;margin:14pt 0;width:100%;font-size:8.8pt; }
thead { display:table-header-group; }
th { color:white;background:#1f5866;text-align:left; }
th, td { padding:5pt;border-bottom:1px solid #cbd8da; }
tr { break-inside:avoid; }
a { color:#116d70; }
"""
for source, target, lang in [
    ("MANUSCRIPT.md", "MANUSCRIPT.pdf", "en"),
    ("SUPPLEMENT.md", "SUPPLEMENT.pdf", "en"),
    ("SUMMARY_ZH.md", "FINAL_PHASE_06_REPORT.pdf", "zh-CN"),
]:
    body = subprocess.check_output(
        ["pandoc", "--from=gfm+implicit_figures", "-t", "html5", str(PHASE / source)],
        text=True,
    )
    inline = (
        '<html lang="'
        + lang
        + '"><meta charset="utf-8"><style>'
        + CSS
        + "</style><body>"
        + body
        + "</body></html>"
    )
    HTML(string=inline, base_url=str(PHASE)).write_pdf(PHASE / target)
    print(target, flush=True)
