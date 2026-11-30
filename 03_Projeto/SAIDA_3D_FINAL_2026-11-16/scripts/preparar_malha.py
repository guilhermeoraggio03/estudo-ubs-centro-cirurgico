from pathlib import Path
import json, math, hashlib
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles, orient_polygons
ROOT=Path(__file__).resolve().parents[2]; OUT=ROOT/'SAIDA_3D_FINAL_2026-11-16'; SOURCE=ROOT/'SAIDA_ESTUDO_UBS_CC/programa_geometria.json'
d=json.loads(SOURCE.read_text(encoding='utf-8-sig'))
d['hipoteses']=[h.replace('paredes3.00m','paredes3.80m') for h in d['hipoteses']]
j=next(v for v in d['janelas'] if v['codigo']=='J-C01');j['x']=22.1;j['largura']=2.0
# Reusa somente o cálculo existente, após a leitura e antes de qualquer escrita.
source=(ROOT/'SAIDA_ESTUDO_UBS_CC/scripts/construir.py').read_text(encoding='utf-8-sig')
start=source.index('def inside(');end=source.index("d['paredes_blocos']=walls;d['envelopes_com_apoios']=envelopes")
exec(source[start:end],globals());d['paredes_blocos']=walls;d['envelopes_com_apoios']=envelopes
(OUT/'programa_geometria_v02.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
levels=sorted({round(v,6) for w in walls for v in (w['z'],w['z']+w['altura'])})
def geom_at(a,b):
 mid=(a+b)/2;rects=[box(w['x'],w['y'],w['x']+w['w'],w['y']+w['h']) for w in walls if w['z']-1e-7<=mid<w['z']+w['altura']-1e-7]
 return orient_polygons(unary_union(rects),exterior_cw=False)
slices=[geom_at(a,b) for a,b in zip(levels,levels[1:])]
def polygons(g):
 if g.is_empty:return []
 if g.geom_type=='Polygon':return [g]
 return [x for x in g.geoms if x.geom_type=='Polygon']
def build(maxz):
 vertices=[];faces=[];vmap={}
 def vertex(p):
  key=tuple(round(float(v),7) for v in p)
  if key not in vmap:vmap[key]=len(vertices);vertices.append(key)
  return vmap[key]
 def face(points):
  ids=[vertex(p) for p in points]
  if len(set(ids))>=3:faces.append(ids)
 def horizontal(g,z,up):
  for poly in polygons(g):
   tris=constrained_delaunay_triangles(poly)
   for tri in tris.geoms:
    if not poly.covers(tri):continue
    xy=list(tri.exterior.coords)[:3]; cross=(xy[1][0]-xy[0][0])*(xy[2][1]-xy[0][1])-(xy[1][1]-xy[0][1])*(xy[2][0]-xy[0][0])
    if (cross>0)!=up:xy.reverse()
    face([(x,y,z) for x,y in xy])
 zlevels=[z for z in levels if z<maxz-1e-7]+[maxz]
 layers=[geom_at(a,b) for a,b in zip(zlevels,zlevels[1:])]
 for i,g in enumerate(layers):
  a,b=zlevels[i:i+2]
  for poly in polygons(g):
   for ring in [poly.exterior,*poly.interiors]:
    coords=list(ring.coords)
    for (x1,y1),(x2,y2) in zip(coords,coords[1:]):face([(x1,y1,a),(x2,y2,a),(x2,y2,b),(x1,y1,b)])
  below=layers[i-1] if i else Polygon();above=layers[i+1] if i+1<len(layers) else Polygon()
  horizontal(g.difference(below),a,False);horizontal(g.difference(above),b,True)
 volume=sum(g.area*(b-a) for g,a,b in zip(layers,zlevels,zlevels[1:]));return {'unidade':'metros','origem':'coordenadas locais; translação do modelo separada','vertices':vertices,'faces':faces,'volume_m3':volume,'niveis_z':zlevels,'area_base_m2':layers[0].area,'fonte_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest()}
full=build(max(levels));plan=build(1.1)
assert full['volume_m3']>0 and plan['volume_m3']>0 and len(full['faces'])>0
(OUT/'malha_paredes.json').write_text(json.dumps({'completa':full,'planta_ate_1_10m':plan},ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print(json.dumps({'blocos':len(walls),'completa':{'vertices':len(full['vertices']),'faces':len(full['faces']),'volume_m3':full['volume_m3'],'area_base_m2':full['area_base_m2']},'planta':{'vertices':len(plan['vertices']),'faces':len(plan['faces']),'volume_m3':plan['volume_m3']},'niveis':levels},ensure_ascii=False))
