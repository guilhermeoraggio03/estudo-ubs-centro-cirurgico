from pathlib import Path
import json,math
from revisar import aplicar as revisar_bloco
from rotas_aps import aplicar as revisar_rotas
out=Path(__file__).resolve().parent
root=out.parent
d=json.loads((root/'V05/dados.json').read_text(encoding='utf8'))
revisar_bloco(d)
revisar_rotas(d)
from shapely.geometry import Point, LineString, Polygon
salas={a['codigo']:Polygon(a['poligono']) for a in d['ambientes']}
for e in d['equipamentos_geometria']:
 if e['tipo']!='sink':continue
 ang=math.radians(e.get('angulo_graus',0))
 vx,vy=-round(math.sin(ang)),round(math.cos(ang))
 cx=e['x']+e['w']/2+vx*e['w']/2
 cy=e['y']+e['h']/2+vy*e['h']/2
 behind=LineString([(cx,cy),(cx+vx*12,cy+vy*12)])
 hit=salas[e['ambiente']].boundary.intersection(behind)
 gap=0 if hit.is_empty else Point(cx,cy).distance(hit)
 e['distancia_fundo_parede_m']=round(gap,4)
d['versao']='V06 | transferência cirúrgica, escovação, elétrica e gases'
code=(root/'SAIDA_ESTUDO_UBS_CC/scripts/construir.py').read_text(encoding='utf8')
exec(code[code.index('def inside('):code.index('# Reservas por ambiente')])
exec(code[code.index('net_main='):code.index("for f in d['fluxos_geometria']")])
d['areas'].update(cobertura_remocao_frente=0,cobertura_embarque_leste=24.75,cobertura_total_hipotetica=1099.63)
projecao_nova=sum(w*h for x,y,w,h in d['envelopes'][2:])
d['areas']['cobertura_servico_norte']=round(41.36-projecao_nova,2)
for r in d['ambientes']:
 r['acessos']=', '.join(p['codigo'] for p in d['portas'] if r['codigo'] in (p['de'],p['para']))
for f in d['fluxos_geometria']:
 f['comprimento_eixo_m']=round(sum(math.dist(a,b) for a,b in zip(f['pontos'],f['pontos'][1:])),2)
from shapely.geometry import LineString
for r in d['ambientes']:
 polygon=salas[r['codigo']].buffer(-.02)
 atravessam=[f['codigo'] for f in d['fluxos_geometria'] if LineString(f['pontos']).intersection(polygon).length>.05]
 r['fluxos']=', '.join(atravessam) or 'Sem eixo principal representado'
(out/'dados.json').write_text(json.dumps(d,ensure_ascii=False,indent=1),encoding='utf8')

# Consolidar as paredes contíguas antes de carregar no SketchUp.
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles, orient_polygons
import hashlib
SOURCE=out/'dados.json'
mesh=(root/'SAIDA_3D_FINAL_2026-11-16/scripts/preparar_malha.py').read_text(encoding='utf8')
exec(mesh[mesh.index('levels='):mesh.index("(OUT/'malha_paredes.json')")])
(out/'malha.json').write_text(json.dumps(dict(completa=full,corte=plan),separators=(',',':')),encoding='utf8')
