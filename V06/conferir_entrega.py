"""Conferência cruzada dos documentos que acompanham o SKP reaberto."""
import csv
import hashlib
import json
from pathlib import Path
from xml.etree import ElementTree
from collections import Counter

import fitz
from openpyxl import load_workbook
from PIL import Image
from shapely.geometry import Point, Polygon

root=Path(__file__).resolve().parent
def read(name):
    return json.loads((root/name).read_text(encoding='utf-8-sig'))

d=read('dados.json')
pontos=read('pontos.json')
model=read('REABERTURA.json')
geo=read('VERIFICACAO_GEOMETRICA_PRANCHAS.json')
rooms={s['codigo']:Polygon(s['poligono']) for s in d['ambientes']}
ids={p['id'] for p in pontos}
assert len(ids)==len(pontos)==model['contagens']['Pontos eletricos e gases']
assert all(rooms[p['ambiente']].covers(Point(p['x'],p['y'])) for p in pontos)
assert not geo['areas_divergentes'] and not geo['sobreposicoes_ambientes']
assert not geo['intersecoes_eixo_mobiliario'] and not geo['aberturas_externas_para_jardim']
assert {f['codigo'] for f in geo['rotas_intersecao_parede']}=={'F09'}
assert all(r['passou'] for r in read('ENSAIO_MACA.json')['resultados'])

with (root/'QUADRO_DE_AREAS_V06.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.writer(f,delimiter=';')
    writer.writerow(['categoria','area_m2'])
    writer.writerows(d['areas'].items())
a=d['areas']
assert round(a['uteis_ambientes_pavilhoes']+a['circulacao_pavilhoes']+a['paredes_residuais_pavilhoes'],2)==a['bruta_pavilhoes']
assert round(a['bruta_pavilhoes']+a['bruta_apoios_externos_T01_T02'],2)==a['bruta_edificada_sem_marquisas']

with (root/'adjacencias_propostas.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.writer(f,delimiter=';')
    writer.writerow(['origem','destino','vão ou fluxo','relação V06','motivo'])
    for door in d['portas']:
        writer.writerow([door['de'],door['para'],door['codigo'],'ligação física',door.get('fechamento','')])
    writer.writerows([
        ['C05','C09','D41','3 · direta','Transferência da maca entre preparo e antecâmara'],
        ['C09','C10','D49N','3 · direta','Chegada da maca à cirurgia'],
        ['CE5','CE9','D70','3 · direta','Paramentação seguida de escovação'],
        ['CE9','C10','D71','3 · direta','Equipe escovada acessa a cirurgia'],
        ['C10','C11','F03','3 · essencial por circulação','Recuperação da anestesia'],
        ['C10','CT','D75','3 · direta e controlada','Retirada de instrumental acondicionado'],
        ['C10','CS','parede leste','0 · segregar','Excluir entrada direta pelo corredor de serviço'],
        ['C05','CE5','divisória','0 · segregar','Preparo de paciente separado da paramentação'],
        ['C09','CE9','divisória','0 · segregar','Maca fora da faixa de escovação'],
        ['sala de espera','C10','barreiras','0 · segregar','Acompanhante permanece na espera'],
    ])

wb=load_workbook(root/'CADASTRO_INSTALACOES_V06.xlsx',read_only=True,data_only=True)
tabs={s.title:s.max_row-1 for s in wb}
def values(sheet):
    it=iter(wb[sheet].values)
    columns=next(it)
    return [dict(zip(columns,row)) for row in it]
ws_points={p['id']:p for p in values('Pontos')}
ws_circuits={c['id']:c for c in values('Circuitos')}
assert set(ws_points)==ids
for p in pontos:
    match=ws_points[p['id']]
    for key in ('x','y','ambiente','circuito','equipamento'):
        assert match[key]==p[key],(p['id'],key)
    assert p['circuito'] in ws_circuits
wb.close()
total_png=0
for path in root.rglob('*.png'):
    with Image.open(path) as im:
        im.load()
        assert min(im.size)>=500 and im.convert('L').getextrema()[0]<im.convert('L').getextrema()[1],path
    total_png+=1
svgs=list((root/'pranchas').glob('*.svg'))
for path in svgs:
    assert ElementTree.parse(path).getroot().tag.endswith('svg')
pages={}
for path in root.rglob('*.pdf'):
    with fitz.open(path) as doc:
        assert not doc.needs_pass and all(page.get_text().strip() for page in doc)
        pages[path.name]=len(doc)
        if path.name=='CADERNO_PRANCHAS_V06.pdf':
            content=' '.join(page.get_text() for page in doc)
            assert all(p in content for p in ids)
assert len(svgs)==pages['CADERNO_PRANCHAS_V06.pdf']==17
assert total_png==len(model['cenas'])+len(svgs)
skp=root/'UBS_CC_V06_2017.skp'
assert skp.stat().st_size==model['bytes']
report=dict(modelo=skp.name,sha256_skp=hashlib.sha256(skp.read_bytes()).hexdigest(),
            versao_sketchup_reabertura=model['sketchup'],abas_e_linhas=tabs,pontos_por_tipo=dict(Counter(p['tipo'] for p in pontos)),
            ambientes=len(rooms),itinerarios=len(d['fluxos_geometria']),vistas_modelo=len(model['cenas']),png_reabertos=total_png,
            svg_lidos=len(svgs),pdf_e_paginas=pages,identificadores_comuns_modelo_planilha_caderno=len(ids))
(root/'VERIFICACAO_ENTREGA.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
print(report)
