"""Print the HTML report to an A4 PDF, keeping the dark theme and layout.

Usage: python -I to_pdf.py <report.html> <out.pdf>   (needs: pip install playwright && playwright install chromium)
"""
import os, sys
from playwright.sync_api import sync_playwright

src, out = os.path.abspath(sys.argv[1]), sys.argv[2]
PRINT_CSS = '''html,body{-webkit-print-color-adjust:exact;print-color-adjust:exact;background:#0b1020}
.card,.sheet,.bottom,.warn,tr,.meta div{break-inside:avoid;page-break-inside:avoid}
h2{break-after:avoid}.card{grid-template-columns:minmax(0,1fr) minmax(0,1fr)!important}
@page{size:A4;margin:0}.wrap{padding:22px 26px}'''
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1180, 'height': 1600})
    pg.goto('file://' + src); pg.wait_for_load_state('networkidle')
    pg.add_style_tag(content=PRINT_CSS); pg.emulate_media(media='print')
    pg.pdf(path=out, format='A4', print_background=True, scale=0.72,
           margin={'top': '0', 'bottom': '0', 'left': '0', 'right': '0'})
    b.close()
print(out)
