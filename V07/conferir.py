"""Reabre e coteja arquivos finais, incluindo índices e marcadores dos PDFs."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

import fitz
from openpyxl import load_workbook
from PIL import Image

out=Path(__file__).resolve().parent
def read(name):
    return json.loads((out/name).read_text(encoding='utf8'))
def sha(name):
    return hashlib.sha256((out/name).read_bytes()).hexdigest()

audit=read('GRAFO_AUDITORIA.json')
assert sha('fluxos.json')==audit['sha256_fluxos']
assert sha('dados.json')==audit['sha256_geometria']
routes=read('fluxos.json')
arch=read('dados.json')
ids={r['codigo'] for r in routes}
assert routes==arch['fluxos_geometria']
walks={r['codigo']:r for r in read('itinerarios.json')}
assert ids==set(walks) and len(ids)==audit['rotas_validas']==audit['rotas_total']==26
assert all(t['passou'] for t in audit['testes_de_alcance'])
skp='UBS_CC_V07_2017.skp'
reopen=read('REABERTURA_V07.json')
assert reopen['bytes']==(out/skp).stat().st_size
assert ids=={r['codigo'] for r in reopen['percursos']}
assert all(r['camada_visivel']==[r['codigo']] for r in reopen['percursos'])
assert all((out/'vistas'/(i+'.png')).exists() for i in ids)
for file in out.rglob('*.png'):
    with Image.open(file) as im:
        im.load()
        assert min(im.size)>400 and im.convert('L').getextrema()[0]<im.convert('L').getextrema()[1]
for file in out.rglob('*.svg'):
    assert ElementTree.parse(file).getroot().tag.endswith('svg')
for file in out.rglob('*.pdf'):
    with fitz.open(file) as doc:
        assert all(page.get_text().strip() for page in doc),file.name
points=read('pontos.json')
wb=load_workbook(out/'CADASTRO_INSTALACOES_V07.xlsx',read_only=True)
vals=iter(wb['Pontos'].values)
columns=next(vals)
complete={r['id']:r for r in (dict(zip(columns,row)) for row in vals)}
assert len(points)==len(complete)==131
for p in points:
    assert all(p[k]==complete[p['id']][k] for k in ('x','y','ambiente','circuito'))
wb.close()
for file,pages,index in [('ATLAS_FLUXOS_V07',32,0),('CADERNO_PRANCHAS_V07',42,4)]:
    with fitz.open(out/'pranchas'/(file+'.pdf')) as doc:
        assert len(doc)==pages
        pointers=doc[index].get_links()
        assert len(pointers)==26
        refs={doc[p['page']].get_text() for p in pointers}
        assert len(refs)==26
        if index:
            txt=' '.join(s.get_text() for s in doc)
            assert all(p['id'] in txt for p in points)
            assert 'Cruzamentos e trechos compartilhados' in doc[35].get_text()
results=read('ENSAIO_MACA_CONTINUO.json')['resultados']
assert len(results)==4 and all(x['passou'] for x in results)
pairs=read('CONFLITOS_FLUXOS_V07.geojson')['features']
with (out/'FOLGAS_FLUXOS_V07.csv').open(encoding='utf-8-sig') as f:
    widths=[r for r in csv.DictReader(f,delimiter=';') if r['diametro_centrado_m']]
assert len(widths)==25 and min(float(r['diametro_centrado_m']) for r in widths)>=.6
report=dict(modelo=skp,sha256_modelo=sha(skp),sketchup=reopen['sketchup'],cenas=reopen['total_cenas'],
            ambientes=audit['ambientes_programaticos'],portas=audit['portas'],testes_de_perfil=len(audit['testes_de_alcance']),
            percursos=len(ids),contatos_por_risco=dict(Counter(r['properties']['risco'] for r in pairs)),
            ensaios_continuos=[r['fluxo'] for r in results],atlas_paginas=32,caderno_paginas=42,
            pontos_conferidos=len(points),pdfs_reabertos=len(list(out.rglob('*.pdf'))),
            pngs_reabertos=len(list(out.rglob('*.png'))),arquivos_svg=len(list(out.rglob('*.svg'))))
(out/'VERIFICACAO_ENTREGA_V07.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print(report)
