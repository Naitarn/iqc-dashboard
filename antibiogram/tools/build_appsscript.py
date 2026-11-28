"""Build the Google Apps Script version of the antibiogram web page.

Reads ../index.html, ../data/*.json and ../fonts/*.woff2 and writes ../apps-script/:
  appsscript.json  web app manifest (runs as the owner, open to anyone with the link)
  Code.gs          doGet() serves Index.html; include() pastes the data files in
  Index.html       the page, with fonts inlined and data read from DataAst / DataIsolates
  DataAst.html, DataIsolates.html   the datasets as compact JSON (columns + rows)
  Hero3D.html      the React Three Fiber header scene (vendor/hero3d.min.js)
  LiquidGlass.html Liquid Glass JS (vendor/liquid-glass/)

Run from the antibiogram folder:  python3 tools/build_appsscript.py
"""
import base64
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'apps-script')


def compact(path):
    rows = json.load(open(path, encoding='utf-8'))['rows']
    cols = list(rows[0].keys())
    return json.dumps({'cols': cols, 'rows': [[r.get(c) for c in cols] for r in rows]},
                      ensure_ascii=False, separators=(',', ':'))


def font_uri(name):
    data = open(os.path.join(ROOT, 'fonts', name), 'rb').read()
    return 'data:font/woff2;base64,' + base64.b64encode(data).decode('ascii')


def main():
    os.makedirs(OUT, exist_ok=True)
    page = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()

    # Apps Script adds <html>/<head> itself; keep only what is inside <head> and <body>.
    head = page[page.index('<head>') + 6:page.index('</head>')]
    body = page[page.index('<body>') + 6:page.index('</body>')]
    # title and viewport are set by doGet(); the charset line stays so Thai text is always read as UTF-8
    head = re.sub(r'<meta name="viewport"[^>]*>\s*', '', head)
    head = re.sub(r'<title>.*?</title>\s*', '', head)
    # d3 from cdnjs (Apps Script cannot serve the vendored file)
    head = head.replace('<script src="vendor/d3-7.9.0.min.js"></script>',
                        '<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>')
    # fonts inlined as data URIs
    body = body.replace('url(fonts/dmserif-regular.woff2)', 'url(' + font_uri('dmserif-regular.woff2') + ')')
    body = body.replace('url(fonts/dmserif-italic.woff2)', 'url(' + font_uri('dmserif-italic.woff2') + ')')
    # 3-D header (React Three Fiber bundle) and Liquid Glass: pasted in from their own project files
    head = head.replace('<script src="vendor/hero3d.min.js" defer></script>', "<?!= include('Hero3D') ?>")
    head = head.replace('<script src="vendor/liquid-glass/container.js" defer></script>\n<script src="vendor/liquid-glass/button.js" defer></script>',
                        "<?!= include('LiquidGlass') ?>")
    assert 'fonts/' not in body and 'vendor/' not in head, re.findall(r'vendor/[^"]+', head)

    # data: read from the templates instead of fetch()
    fetch_line = re.search(r"    const \[ast, iso\] = await Promise\.all\(.*?\n", body).group(0)
    body = body.replace(fetch_line,
        "    const unpack = (d) => d.rows.map((r) => Object.fromEntries(d.cols.map((c, i) => [c, r[i]])));\n"
        "    const ast = { rows: unpack(window.AB_DATA.ast) }, iso = { rows: unpack(window.AB_DATA.isolates) };\n")
    data_tag = ("<script>window.AB_DATA = { ast: <?!= include('DataAst') ?>, "
                "isolates: <?!= include('DataIsolates') ?> };</script>\n")
    body = body.replace('<script>\n(async function boot()', data_tag + '<script>\n(async function boot()', 1)
    assert 'AB_DATA' in body and 'fetch(' not in body

    index = '<!DOCTYPE html>\n<html lang="th">\n<head>\n<base target="_top">\n' + head.strip() + \
            '\n</head>\n<body>\n' + body.strip() + '\n</body>\n</html>\n'
    open(os.path.join(OUT, 'Index.html'), 'w', encoding='utf-8').write(index)
    open(os.path.join(OUT, 'DataAst.html'), 'w', encoding='utf-8').write(compact(os.path.join(ROOT, 'data', 'ast.json')))
    open(os.path.join(OUT, 'DataIsolates.html'), 'w', encoding='utf-8').write(compact(os.path.join(ROOT, 'data', 'isolates.json')))
    vend = lambda *names: ''.join(open(os.path.join(ROOT, 'vendor', n), encoding='utf-8').read() + '\n' for n in names)
    open(os.path.join(OUT, 'Hero3D.html'), 'w', encoding='utf-8').write('<script>\n' + vend('hero3d.min.js') + '</script>\n')
    open(os.path.join(OUT, 'LiquidGlass.html'), 'w', encoding='utf-8').write(
        '<script>\n/* Liquid Glass JS, (c) Armagan Amcalar, MIT License, github.com/dashersw/liquid-glass-js */\n'
        + vend('liquid-glass/container.js', 'liquid-glass/button.js') + '</script>\n')
    open(os.path.join(OUT, 'Code.gs'), 'w', encoding='utf-8').write('''/**
 * SCH Antibiogram web app.
 * Deploy > New deployment > Web app: Execute as "Me", Who has access "Anyone".
 */
function doGet() {
  return HtmlService.createTemplateFromFile('Index')
    .evaluate()
    .setTitle('SCH Antibiogram')
    .addMetaTag('viewport', 'width=device-width, initial-scale=1')
    .setXFrameOptionsMode(HtmlService.XFrameOptionsMode.ALLOWALL);
}

/** Pastes another project file (the datasets) into Index.html. */
function include(name) {
  return HtmlService.createHtmlOutputFromFile(name).getContent();
}
''')
    open(os.path.join(OUT, 'appsscript.json'), 'w', encoding='utf-8').write(json.dumps({
        'timeZone': 'Asia/Bangkok',
        'exceptionLogging': 'STACKDRIVER',
        'runtimeVersion': 'V8',
        'webapp': {'executeAs': 'USER_DEPLOYING', 'access': 'ANYONE_ANONYMOUS'},
    }, indent=2) + '\n')
    for f in sorted(os.listdir(OUT)):
        print(f'{os.path.getsize(os.path.join(OUT, f)):>9,}  apps-script/{f}')


if __name__ == '__main__':
    main()
