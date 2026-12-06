"""Build a self-contained HTML report (images embedded as base64).

Usage: python -I build_report.py <work_dir> <figs_dir> <case.json> <out.html>

<work_dir> must contain meta.json (from meta.py) and *_sheet.png (from render.py).
Patient identifiers are shown only if meta.json was produced with --keep-phi.
"""
import base64, datetime, glob, html, json, sys

W, F, case, OUT = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])), sys.argv[4]
M = json.load(open(f'{W}/meta.json')); S = M.pop('_study')
SEQ, ORIENT = case['sequences'], case['orientation']
TAG = {'finding': ('Main finding', '#f43f5e'), 'minor': ('Minor / uncertain', '#f59e0b'), 'normal': ('Normal', '#22c55e')}


def seq(name):
    m = M[name]
    return SEQ.get(f"{m['series']}:{m['desc']}") or SEQ.get(m['desc']) or ['Unknown', m['desc'], '']


def b64(p): return 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()
def series_name(prefix): return next(k for k in M if k.startswith(prefix + '_'))


def details(prefix, slice_no):
    n = series_name(prefix); m = M[n]; plane, sq, _ = seq(n)
    rows = [('Series', f"#{m['series']} - {m['desc']}"), ('Plane', plane), ('Sequence', sq),
            ('Slice', f"{slice_no} of {m['frames']}"),
            ('Slice position (patient mm, x/y/z)', ' / '.join(map(str, m['positions'][slice_no - 1]))),
            ('Slice thickness / gap', f"{m['thk']} mm / {round(m['spacing'] - m['thk'], 2)} mm"),
            ('In-plane pixel size', f"{m['px'][0]} × {m['px'][1]} mm"),
            ('Matrix / FOV', f"{m['rows']}×{m['cols']} / ~{round(m['rows'] * m['px'][0])} mm"),
            ('TR / TE', f"{round(float(m['tr']))} ms / {round(float(m['te']))} ms"), ('Orientation', ORIENT.get(plane, ''))]
    return '<table class="kv">' + ''.join(f'<tr><th>{html.escape(a)}</th><td>{html.escape(str(b))}</td></tr>' for a, b in rows) + '</table>'


cards = ''
for i, f in enumerate(case['figures'], 1):
    t, c = TAG[f['tag']]
    cards += f'''<section class="card"><div class="img"><img src="{b64(f"{F}/{f['id']}.png")}" alt="{html.escape(f['title'])}"></div>
<div class="txt"><span class="tag" style="background:{c}">{t}</span><h3>Image {i}. {f['title']}</h3><p>{f['text']}</p>
<h4>Screenshot details</h4>{details(f['series'], f['slice'])}</div></section>'''

sheets = ''
for n, m in sorted(M.items(), key=lambda kv: (seq(kv[0])[0], kv[1]['series'])):
    plane, sq, use = seq(n)
    sheets += f'''<section class="sheet"><h3>Series #{m['series']} - {m['desc']} <small>({plane}, {sq})</small></h3>
<p class="muted"><b>Used for:</b> {use}. <b>Slices:</b> {m['frames']} · <b>Thickness:</b> {m['thk']} mm · <b>Pixel:</b> {m['px'][0]} mm ·
<b>Matrix:</b> {m['rows']}×{m['cols']} · <b>TR/TE:</b> {round(float(m['tr']))}/{round(float(m['te']))} ms<br>{ORIENT.get(plane, '')}</p>
<img src="{b64(glob.glob(f"{W}/{n}_sheet.png")[0])}" alt="{n}"></section>'''

check = ''.join(f'<tr><td>{a}</td><td>{b}</td><td><span class="dot" style="background:{TAG[c][1]}"></span>{TAG[c][0]}</td></tr>'
                for a, b, c in case['checklist'])

meta_tiles = [('Exam', case.get('exam', S['desc'])), ('Age / Sex', f"{S['age'].lstrip('0')} / {S['sex']}"),
              ('Scanner', S['scanner']), ('Series / images', f"{len(M)} series · {sum(m['frames'] for m in M.values())} slices")]
if S['anonymized']:
    meta_tiles.insert(0, ('Patient', 'Anonymized'))
    uid_line = '<p class="muted" style="font-size:12px">Patient identifiers, dates, institution and DICOM UIDs have been removed.</p>'
else:
    d = S['date']
    meta_tiles = [('Patient', S['name']), ('Patient ID', S['pid']), ('Scan date', f'{d[6:8]}-{d[4:6]}-{d[:4]}'),
                  ('Centre', S['inst'])] + meta_tiles
    uid_line = f'<p class="muted" style="font-size:12px">Study UID: {S["uid"]}</p>'
tiles = ''.join(f'<div><b>{a}</b>{html.escape(str(b))}</div>' for a, b in meta_tiles)

doc = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(case['title'])}</title><style>
:root{{--bg:#0b1020;--panel:#121a2f;--line:#24304f;--txt:#e5e7eb;--muted:#94a3b8;--acc:#38bdf8}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--txt);font:15px/1.6 system-ui,-apple-system,Segoe UI,sans-serif}}
.wrap{{max-width:1180px;margin:auto;padding:28px}}h1{{margin:0 0 4px;font-size:28px}}h2{{margin:40px 0 14px;border-bottom:1px solid var(--line);padding-bottom:6px;color:var(--acc)}}
.muted{{color:var(--muted)}}.meta{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:10px;margin:18px 0}}
.meta div{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 14px}}.meta b{{display:block;color:var(--muted);font-size:12px;font-weight:500;text-transform:uppercase}}
.bottom{{background:linear-gradient(135deg,#1e293b,#3b0d1c);border:1px solid #f43f5e66;border-radius:14px;padding:20px 24px}}
.bottom h2{{border:0;margin:0 0 8px;color:#fda4af}}.bottom li{{margin:6px 0}}
table{{border-collapse:collapse;width:100%}}.check td,.check th{{padding:9px 12px;border-bottom:1px solid var(--line);text-align:left}}.check th{{color:var(--muted);font-weight:500}}
.dot{{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:8px}}
.card{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:18px;margin:18px 0}}
.card img{{width:100%;border-radius:8px;background:#000}}.card h3{{margin:8px 0}}.card h4{{margin:14px 0 6px;color:var(--muted);font-size:13px;text-transform:uppercase}}
.tag{{color:#000;font-weight:700;font-size:12px;padding:3px 10px;border-radius:99px}}
.kv th{{text-align:left;color:var(--muted);font-weight:500;padding:4px 10px 4px 0;width:42%;vertical-align:top;font-size:13px}}.kv td{{padding:4px 0;font-size:13px}}
.sheet{{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px;margin:18px 0}}.sheet img{{width:100%;border-radius:8px}}.sheet small{{color:var(--muted);font-weight:400}}
.warn{{background:#1f2937;border-left:4px solid #f59e0b;padding:14px 18px;border-radius:8px}}
@media(max-width:820px){{.card{{grid-template-columns:1fr}}}}
</style></head><body><div class="wrap">
<h1>{html.escape(case['title'])}</h1><div class="muted">AI-assisted review of the original DICOM images · generated {datetime.date.today():%b %Y}</div>
<div class="meta">{tiles}</div>{uid_line}
<div class="bottom"><h2>Bottom line</h2>{case['bottom_line']}</div>
<h2>Structure-by-structure checklist</h2>
<table class="check"><tr><th>Structure</th><th>What the images show</th><th>Status</th></tr>{check}</table>
<h2>Key images - annotated screenshots</h2>
<p class="muted">Each screenshot is taken directly from the DICOM data. Red circles mark the finding. The table beside each image gives the exact series, slice and scan parameters, so a radiologist can find the same image in any DICOM viewer.</p>
{cards}
<h2>Questions to ask your doctor</h2><ol>{''.join(f'<li>{q}</li>' for q in case['questions'])}</ol>
<h2>All series - full contact sheets</h2>
<p class="muted">Every slice of all {len(M)} series, numbered in yellow, for reference.</p>
{sheets}
<h2>How this was done & limitations</h2>
<div class="warn"><p><b>This is not a medical diagnosis.</b> It is an AI-assisted review made to help you understand the scan and prepare questions. Only a qualified radiologist's report and your doctor's examination should guide treatment.</p>
<ul>{''.join(f'<li>{x}</li>' for x in case['limitations'])}</ul></div>
</div></body></html>'''
open(OUT, 'w').write(doc)
print(OUT, round(len(doc) / 1e6, 2), 'MB', '(anonymized)' if S['anonymized'] else '(CONTAINS PHI)')
