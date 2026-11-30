from pathlib import Path
import json,math,csv,shutil
OUT=Path(__file__).resolve().parents[1]
d=json.loads((OUT/'programa_geometria.json').read_text(encoding='utf-8'))
def inside(x,y,p):
 c=False
 for i in range(len(p)):
  x1,y1=p[i];x2,y2=p[(i+1)%len(p)]
  if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1:c=not c
 return c
envelopes=d['envelopes']+[[-2.8,18.8,2.6,3.6],[29.8,31.8,4.4,3.4]]
xs=set();ys=set()
for x,y,w,h in envelopes:xs.update([x,x+w]);ys.update([y,y+h])
for r in d['ambientes']:
 if r['codigo']=='T03':continue
 for x,y in r['poligono']:xs.add(x);ys.add(y)
cuts=[]
for p in d['portas']:
 x,y,w=p['x'],p['y'],p['vao_livre']; a=[x-.1,y-w/2,x+.1,y+w/2] if p['eixo']=='v' else [x-w/2,y-.1,x+w/2,y+.1]
 z0,z1=(.8,1.8) if p['tipo']=='passbox' else (0,2.1)
 cuts.append(a+[z0,z1]);xs.update([a[0],a[2]]);ys.update([a[1],a[3]])
for j in d['janelas']:
 x,y,w=j['x'],j['y'],j['largura'];a=[x-.1,y-w/2,x+.1,y+w/2] if j['eixo']=='v' else [x-w/2,y-.1,x+w/2,y+.1]
 cuts.append(a+[j['peitoril'],j['verga']]);xs.update([a[0],a[2]]);ys.update([a[1],a[3]])
# Equipamentos de barreira têm abertura vedada, não porta de pessoas.
for x,y,w in [(20.2,26.1,1.2),(20.2,23.3,1.4)]:
 a=[x-w/2,y-.1,x+w/2,y+.1];cuts.append(a+[.75,1.8]);xs.update([a[0],a[2]]);ys.update([a[1],a[3]])
for p in d['particoes_internas']:
 x,y,w=p['x'],p['y'],p['comprimento'];a=[x-.1,y-w/2,x+.1,y+w/2];p['rect']=a;xs.update([a[0],a[2]]);ys.update([a[1],a[3]])
xs=sorted(set(round(v,5) for v in xs));ys=sorted(set(round(v,5) for v in ys))
walls=[]
def cutz(interval,z0,z1):
 out=[]
 for a,b in interval:
  if z1<=a or z0>=b:out.append((a,b));continue
  if z0>a:out.append((a,z0))
  if z1<b:out.append((z1,b))
 return out
for yi in range(len(ys)-1):
 ya,yb=ys[yi:yi+2];y=(ya+yb)/2;row=[]
 for xi in range(len(xs)-1):
  xa,xb=xs[xi:xi+2];x=(xa+xb)/2
  inenv=any(ex<x<ex+w and ey<y<ey+h for ex,ey,w,h in envelopes)
  inroom=any(inside(x,y,r['poligono']) for r in d['ambientes'] if r['codigo']!='T03')
  internal=any(a<x<c and b<y<e for a,b,c,e in [p['rect'] for p in d['particoes_internas']])
  zs=[(0,3.8)] if (inenv and not inroom) or internal else []
  for a,b,c,e,z0,z1 in cuts:
   if a-1e-5<x<c+1e-5 and b-1e-5<y<e+1e-5:zs=cutz(zs,z0,z1)
  zs=tuple(zs)
  if row and row[-1][2]==zs and abs(row[-1][1]-xa)<1e-4:row[-1]=(row[-1][0],xb,zs)
  else:row.append((xa,xb,zs))
 for xa,xb,zs in row:
  for za,zb in zs:
   for low,high,tag in [(za,min(zb,1.1),'Paredes_planta'),(max(za,1.1),zb,'Paredes_altas')]:
    if high-low>1e-5:walls.append(dict(x=xa,y=ya,w=xb-xa,h=yb-ya,z=low,altura=high-low,tag=tag))
d['paredes_blocos']=walls;d['envelopes_com_apoios']=envelopes
# Reservas por ambiente; pontos não são posições finais, circuitos ou dimensionamento.
infra=[]
for r in d['ambientes']:
 if r['tipo']=='circulacao':continue
 base=[('N','Reserva elétrica normal')]
 if r['codigo'] in ['C10','C11','C08','U13','U15','U19']:base += [('E','Reserva alimentação de segurança; classe pendente')]
 if r['codigo'] in ['C10','C11']:base += [('IT?','Avaliação IT médico e equipotencialização'),('G','Reserva O2/ar medicinal/vácuo'),('AR','Reserva HVAC dedicado; dimensionar')]
 if 'AF/ES' in r['utilidades'] or 'AF conforme' in r['utilidades']:base += [('H','Reserva hidráulica/efluentes')]
 if r['setor']=='CME':base += [('AR','Controle ambiental/pressões a dimensionar')]
 for i,(sym,name) in enumerate(base):infra.append(dict(ambiente=r['codigo'],simbolo=sym,descricao=name,x=r['x']+.3+i*.45,y=r['y']+r['h']-.3,fonte=r['fonte']))
d['infra_pontos']=infra
net_main=sum(r['area_proposta'] for r in d['ambientes'] if not r['codigo'].startswith('T'))+next(r['area_proposta'] for r in d['ambientes'] if r['codigo']=='C14')*0
# C14 já incluída; T01/T02/T03 são externos aos dois pavilhões.
gross=sum(w*h for x,y,w,h in d['envelopes'])
circs=sum(r['area_proposta'] for r in d['ambientes'] if r['tipo']=='circulacao')
external=sum(r['area_proposta'] for r in d['ambientes'] if r['codigo'].startswith('T'))
d['areas']={'uteis_ambientes_pavilhoes':round(net_main-circs,2),'circulacao_pavilhoes':round(circs,2),'paredes_residuais_pavilhoes':round(gross-net_main,2),'bruta_pavilhoes':round(gross,2),'bruta_apoios_externos_T01_T02':24.32,'bruta_edificada_sem_marquisas':round(gross+24.32,2),'plataforma_externa_gases_reserva':10,'util_externa_T01_T02':19.04,'soma_poligonos_inclusive_reserva_gases':round(sum(r['area_proposta'] for r in d['ambientes']),2),'cobertura_passarela_jardim':63.8,'cobertura_servico_norte':41.36,'cobertura_remocao_frente':25.2,'cobertura_total_hipotetica':round(gross+24.32+63.8+41.36+25.2,2),'terreno_hipotetico':2025,'reserva_expansao_externa_nao_construida':48}
assert abs(d['areas']['uteis_ambientes_pavilhoes']+circs+d['areas']['paredes_residuais_pavilhoes']-gross)<1e-5
for f in d['fluxos_geometria']:f['comprimento_eixo_m']=round(sum(math.dist(a,b) for a,b in zip(f['pontos'],f['pontos'][1:])),2)
(OUT/'programa_geometria.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'QUADRO_AREAS.csv').write_text('item,area_m2\n'+'\n'.join(f'{k},{v}' for k,v in d['areas'].items()),encoding='utf-8-sig')
stage=Path.home()/'Documents'/'UBS_CC_ESTUDO_2017_20261111';stage.mkdir(parents=True,exist_ok=True)
shutil.copy2(OUT/'programa_geometria.json',stage/'dados.json')
print(json.dumps({'wallblocks':len(walls),'infra':len(infra),'stage':str(stage),'areas':d['areas']},ensure_ascii=False))
