import json, hashlib, math
from pathlib import Path
from shapely.geometry import Polygon, box, Point, LineString
from shapely.ops import unary_union
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'programa_geometria.json'
j=json.loads(p.read_text(encoding='utf-8'))
A={a['codigo']:Polygon(a['poligono']) for a in j['ambientes']}; E=j['equipamentos_geometria']
def rect(e): return box(e['x'],e['y'],e['x']+e['w'],e['y']+e['h'])
W=unary_union([rect(w) for w in j.get('paredes_blocos',[]) if w.get('z',0)<.05])
print('SHA256',hashlib.sha256(p.read_bytes()).hexdigest());print('CONTAGEM',len(A),len(E),len(j['portas']),len(j['fluxos_geometria']))
for a in j['ambientes']:
 if abs(A[a['codigo']].area-a['area_proposta'])>.01: print('AREA',a['codigo'])
for i,a in enumerate(E):
 q=Point(a['x']+a['w']/2,a['y']+a['h']/2).buffer(a['w']/2,64) if a['tipo']=='turn' else rect(a)
 if a['tipo'] not in ['focus','subspace']:
  for b in E[i+1:]:
   if b['ambiente']!=a['ambiente'] or b['tipo'] in ['focus','subspace']:continue
   qb=Point(b['x']+b['w']/2,b['y']+b['h']/2).buffer(b['w']/2,64) if b['tipo']=='turn' else rect(b)
   if q.intersection(qb).area>.001:print('COLISAO',a['codigo'],b['codigo'],round(q.intersection(qb).area,3))
for f in j['fluxos_geometria']:
 l=LineString(f['pontos']); hits=[e['codigo'] for e in E if e['tipo'] not in ['turn','focus','subspace'] and l.intersection(rect(e)).length>.01]
 print('FLUXO',f['codigo'],'m',round(l.length,2),'equip',hits,'parede_m',round(l.intersection(W).length,3))
for d in j['portas']:
 x,y=d['x'],d['y'];v=d['vao_livre'];line=LineString([(x-v/2,y),(x+v/2,y)]) if d['eixo']=='h' else LineString([(x,y-v/2),(x,y+v/2)])
 for side in ['de','para']:
  if d[side]!='EXTERIOR' and line.difference(A[d[side]].buffer(.101)).length>.01:print('PORTA_FORA',d['codigo'],side)
 # Exact convention from scripts/pranchas.py: vertical side+1 opens +X.
 if d['tipo'] not in ['swing','double']:continue
 x,y=d['x'],d['y'];w=d['vao_livre'];side=d['lado'];v=d['eixo']=='v';r=w/(2 if d['tipo']=='double' else 1)
 for n in range(2 if d['tipo']=='double' else 1):
  if v:
   hx=x;hy=y+(-1 if n==0 else 1)*w/2;a0=math.pi/2 if n==0 else -math.pi/2;a1=(0 if side>0 else math.pi) if n==0 else (0 if side>0 else -math.pi)
  else:
   hx=x+(-1 if n==0 else 1)*w/2;hy=y;a0=0 if n==0 else math.pi;a1=side*math.pi/2 if n==0 else math.pi-side*math.pi/2
  q=Polygon([(hx,hy)]+[(hx+r*math.cos(a0+(a1-a0)*k/64),hy+r*math.sin(a0+(a1-a0)*k/64)) for k in range(65)])
  for e in E:
   if e['tipo'] not in ['turn','focus','subspace']:
    ar=q.intersection(rect(e)).area
    if ar>.005:print('ARCO_REVISAR',d['codigo'],e['codigo'],round(ar,3))
