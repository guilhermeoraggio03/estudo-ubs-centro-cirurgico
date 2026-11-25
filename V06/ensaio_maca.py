"""Teste de translação e giro no eixo de transporte, em coordenadas locais (metros)."""
import json, math, csv
from pathlib import Path
import numpy as np
import shapely
from shapely.geometry import box, LineString
from shapely.ops import unary_union
from shapely.affinity import rotate
out=Path(__file__).resolve().parent
d=json.loads((out/'dados.json').read_text(encoding='utf8'))
f={q['codigo']:q for q in d['fluxos_geometria']}
solid=[box(b['x'],b['y'],b['x']+b['w'],b['y']+b['h']) for b in d['paredes_blocos'] if b['z']<1.0 and b['altura']+b['z']>.10]
for e in d['equipamentos_geometria']:
 if e['tipo'] not in ('turn','subspace','focus'):
  solid.append(box(e['x'],e['y'],e['x']+e['w'],e['y']+e['h']))
for p in d['portas']:
 if p['tipo'] not in ('swing','double'):continue
 n=2 if p['tipo']=='double' else 1
 w=p['vao_livre'];x,y=p['x'],p['y']
 for j in range(n):
  off=-w/2+j*w;side=p['lado']*w/n
  line=[(x+off,y),(x+off,y+side)] if p['eixo']=='h' else [(x,y+off),(x+side,y+off)]
  solid.append(LineString(line).buffer(.022))
obstacles=unary_union(solid)
shapely.prepare(obstacles)
angles=range(0,180,5)
# O acréscimo de 7 cm cobre a excursão angular entre amostras (até 4,7 cm)
# e meia translação de 2 cm. Dimensões da maca são hipótese acadêmica.
shape=np.array([np.asarray(rotate(box(-.35,-1,.35,1).buffer(.07,join_style=2),a,origin=(0,0)).exterior.coords) for a in angles])
rows=[]; reports=[]
for code in ('F02','F03','F08'):
 route=f[code]['pontos']
 if code=='F02':
  route=route[next(i for i,p in enumerate(route) if 26.6<p[0]<29.75 and 16.4<p[1]<20.2):]
 pts=[np.array(route[0])]
 for a,b in zip(route,route[1:]):
  n=max(1,math.ceil(math.dist(a,b)/.04))
  pts.extend(np.linspace(a,b,n+1)[1:])
 pts=np.array(pts)
 allowed=np.stack([~shapely.intersects(obstacles,shapely.polygons(shape+i)) for i in pts])
 # Manobra em cada centro pode prosseguir através de ângulos contíguos livres.
 parents=[]; costs=np.full(36,np.inf);costs[0]=0
 if not allowed[0,0]: costs=np.where(allowed[0],0,np.inf)
 fail=None
 for i,mask in enumerate(allowed):
  new=np.where(mask,costs,np.inf)
  prev=np.where(np.isfinite(new),np.arange(36),-1)
  for _ in angles:
   changes=False
   for step in (-1,1):
    cand=np.roll(new,step)+1
    improve=mask & (cand<new)
    if improve.any():
     prev[improve]=np.roll(prev,step)[improve];new[improve]=cand[improve];changes=True
   if not changes:break
  if not np.isfinite(new).any(): fail=i;break
  costs=new;parents.append(prev)
 if fail is None:
  a=int(np.argmin(costs));path=[]
  for i in reversed(range(len(pts))):
   p=int(parents[i][a]);path.append([code,i,*pts[i].round(3),p*5,a*5]);a=p
  rows.extend(reversed(path))
 reports.append(dict(fluxo=code,passou=fail is None,centros=len(pts),inicio=route[0],fim=route[-1],primeiro_bloqueio=pts[fail].tolist() if fail is not None else None))
with (out/'ENSAIO_MACA.csv').open('w',encoding='utf-8-sig',newline='') as g:
 w=csv.writer(g,delimiter=';');w.writerow(['fluxo','passo','x_m','y_m','angulo_chegada_graus','angulo_saida_graus']);w.writerows(rows)
(out/'ENSAIO_MACA.json').write_text(json.dumps({'maca_m':[.70,2.00],'margem_m':.07,'translacao_max_m':.04,'rotacao_graus':5,'resultados':reports},indent=2),encoding='utf8')
print(reports)
