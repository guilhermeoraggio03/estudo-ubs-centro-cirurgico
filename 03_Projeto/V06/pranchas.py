import json, os, math, textwrap, fitz, argparse, csv
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color, white, black
from reportlab.lib.pagesizes import A1, landscape, portrait
from reportlab.lib.units import mm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from xml.sax.saxutils import escape
from pathlib import Path
from shapely.geometry import Polygon, box, LineString
from shapely.ops import unary_union
parser=argparse.ArgumentParser()
parser.add_argument('input',nargs='?',type=Path,default=Path(__file__).with_name('dados.json'))
parser.add_argument('--out',type=Path,default=Path(__file__).parent)
args=parser.parse_args()
O=str(args.out/'pranchas')
os.makedirs(O,exist_ok=True)
j=json.loads(args.input.read_text(encoding='utf-8-sig'))
pdfmetrics.registerFont(TTFont('DejaVu','C:/Windows/Fonts/arial.ttf'))
colors={'UBS':'#E4F2F4','Servico':'#F5E9DF','CC':'#EDE8F6','CC_publico':'#F5EAF2','CME':'#E1F3EA','Tecnico':'#EEEDE8'}
class Draft:
 def __init__(self,name,size,title):
  self.name=name; self.W,self.H=size; self.c=canvas.Canvas(O+'/'+name+'.pdf',pagesize=size);self.c.setTitle(title); self.svg=[]; self.title=title
 def line(self,x1,y1,x2,y2,col='#444444',w=.5):
  self.c.setStrokeColor(HexColor(col));self.c.setLineWidth(w);self.c.line(x1,y1,x2,y2); self.svg.append(f'<line x1="{x1:.2f}" y1="{self.H-y1:.2f}" x2="{x2:.2f}" y2="{self.H-y2:.2f}" stroke="{col}" stroke-width="{w}"/>')
 def rect(self,x,y,w,h,fill='none',stroke='#888888',sw=.4):
  self.c.setStrokeColor(HexColor(stroke));self.c.setLineWidth(sw);self.c.setFillColor(white if fill=='none' else HexColor(fill));self.c.rect(x,y,w,h,stroke=1,fill=fill!='none');self.svg.append(f'<rect x="{x:.2f}" y="{self.H-y-h:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
 def polygon(self,pts,fill,stroke='#617279'):
  path=self.c.beginPath();path.moveTo(*pts[0])
  for pt in pts[1:]:path.lineTo(*pt)
  path.close();self.c.setFillColor(HexColor(fill));self.c.setStrokeColor(HexColor(stroke));self.c.drawPath(path,fill=1,stroke=1)
  self.svg.append('<polygon points="'+' '.join(f'{x:.2f},{self.H-y:.2f}' for x,y in pts)+f'" fill="{fill}" stroke="{stroke}" stroke-width=".5"/>')
 def text(self,x,y,t,size=7,col='#222222',center=False):
  self.c.setFillColor(HexColor(col));self.c.setFont('DejaVu',size); (self.c.drawCentredString if center else self.c.drawString)(x,y,str(t)); self.svg.append(f'<text x="{x:.2f}" y="{self.H-y:.2f}" fill="{col}" font-family="Arial" font-size="{size}" text-anchor="{"middle" if center else "start"}">{escape(str(t))}</text>')
 def close(self):
  self.c.save();open(O+'/'+self.name+'.svg','w',encoding='utf8').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.W}pt" height="{self.H}pt" viewBox="0 0 {self.W} {self.H}">'+''.join(self.svg)+'</svg>')
def frame(d,subtitle):
 d.rect(18*mm,15*mm,d.W-36*mm,d.H-30*mm,'none','#84969E',.7);d.text(25*mm,d.H-22*mm,'APS + CIRURGIA AMBULATORIAL    /    ESTUDO PRELIMINAR',10,'#546C78');d.text(25*mm,d.H-34*mm,subtitle,22,'#193647');d.line(25*mm,d.H-38*mm,d.W-25*mm,d.H-38*mm,'#AABDC4',.6)
 d.line(25*mm,30*mm,d.W-25*mm,30*mm,'#AABDC4',.6);d.text(25*mm,23*mm,'V06 • Norte de projeto hipotético • Estudo preliminar',8,'#354F59');d.text(d.W-65*mm,23*mm,d.name+'  |  11/2026',8,'#354F59',True)
def furniture_symbol(d,e,x,y,w,h):
 kind=e['tipo']
 name=e['nome'].casefold()
 bench=any(word in name for word in ('bancada','balcão','mesa de trabalho'))
 if kind not in ('chair','sink','toilet') and not bench:return
 angle=math.radians(e.get('angulo_graus') or 0)
 cosine,sine=math.cos(angle),math.sin(angle)
 def loc(u,v):
  return (x+w*(.5+u*cosine-v*sine),y+h*(.5+u*sine+v*cosine))
 def segment(a,b,weight=.65):
  d.line(*loc(*a),*loc(*b),'#254E5E',weight)
 def chain(vertices):
  for a,b in zip(vertices,vertices[1:]):segment(a,b)
 if kind=='chair':
  segment((-.43,.40),(.43,.40),1.6)
  chain([(-.40,.23),(-.40,-.35),(.40,-.35),(.40,.23)])
 elif kind=='toilet':
  chain([(-.39,.42),(.39,.42),(.39,.21),(-.39,.21),(-.39,.42)])
  chain([(.31*math.cos(t*math.pi/12),-.10+.31*math.sin(t*math.pi/12)) for t in range(25)])
 elif kind=='sink':
  chain([(-.32,.18),(.32,.18),(.30,-.22),(.20,-.32),(-.20,-.32),(-.30,-.22),(-.32,.18)])
  segment((0,.38),(0,.07),1.15)
 else:
  segment((-.38,.30),(.38,.30),1.0)
 # The chevron points toward the user side in all symbols.
 chain([(-.12,-.30),(0,-.45),(.12,-.30)])

def project(d,ox,oy,scale,xmin=0,ymin=0,clip=None,labels=True,equipment=True,flows=None,terrain=False):
 def xy(x,y):return ox+(x-xmin)*scale,oy+(y-ymin)*scale
 if terrain:
  x,y=xy(-5,-7);d.rect(x,y,45*scale,45*scale,'none','#72858A',1)
  for xx,yy,ww,hh,fill,label in [(13.8,0,2.2,29,'#E2F0DD','JARDIM'),(0,32,12,4,'#EEF5EA','EXPANSÃO 48 m²'),(35.05,3.5,4.5,5.5,'#ECE9DF','EMBARQUE'),(16,29,18.8,2.2,'#EFECE4','SERVIÇO NORTE')]:
   X,Y=xy(xx,yy);d.rect(X,Y,ww*scale,hh*scale,fill,'#C0CAC2',.4);d.text(X+ww*scale/2,Y+hh*scale/2,label,5.5,'#526660',True)
 for a in j['ambientes']:
  x,y,w,h=a['x'],a['y'],a['w'],a['h']
  if clip and (x+w<=clip[0] or x>=clip[2] or y+h<=clip[1] or y>=clip[3]):continue
  X,Y=xy(x,y);sector=a.get('setor','');fill=colors.get(sector,'#F4F5F1');d.polygon([xy(*p) for p in a['poligono']],fill) 
  if labels and w*scale>28 and h*scale>18:
   anchor=Polygon(a['poligono']).representative_point(); X,Y=xy(anchor.x-w/2,anchor.y-h/2); d.text(X+w*scale/2,Y+h*scale/2+5,a['codigo'],10,'#142D37',True)
   lines=textwrap.wrap(a['nome'],max(9,int(w*scale/4.6)))[:2] if w>2 and not flows else []
   for i,line in enumerate(lines):d.text(X+w*scale/2,Y+h*scale/2-4-i*8,line,7.3,'#344A50',True)
   if h*scale>40 and w>2 and not flows:d.text(X+w*scale/2,Y+h*scale/2-21,a['area_proposta'].__str__().replace('.',',')+' m²',7.2,'#344A50',True)
 for block in j.get('paredes_blocos',[]):
  if block.get('tag')!='Paredes_planta':continue
  bx,by=block['x'],block['y']
  if clip and (bx+block['w']<clip[0]-.3 or bx>clip[2]+.3 or by+block['h']<clip[1]-.3 or by>clip[3]+.3):continue
  X,Y=xy(bx,by);d.rect(X,Y,block['w']*scale,block['h']*scale,'#56686C','#56686C',.1)
 for part in j.get('particoes_internas',[]):
  x1,y1,x2,y2=part['rect'];X,Y=xy(x1,y1);d.rect(X,Y,(x2-x1)*scale,(y2-y1)*scale,'#737F80','#737F80',.3)
 if equipment:
  for e in j['equipamentos_geometria']:
   x,y=e['x'],e['y'];
   if clip and (x<clip[0] or x>clip[2] or y<clip[1] or y>clip[3]):continue
   if e['tipo'] in ['turn','subspace']:continue
   X,Y=xy(x,y);d.rect(X,Y,e['w']*scale,e['h']*scale,'none','#89989C',.35)
   furniture_symbol(d,e,X,Y,e['w']*scale,e['h']*scale)
 for w in j['janelas']:
  if clip and not (clip[0]<=w['x']<=clip[2] and clip[1]<=w['y']<=clip[3]):continue
  x,y=xy(w['x'],w['y']);L=w['largura']*scale/2
  if w['eixo']=='v':d.line(x,y-L,x,y+L,'#167FA0',2)
  else:d.line(x-L,y,x+L,y,'#167FA0',2)
 for p in j['portas']:
  if clip and not (clip[0]<=p['x']<=clip[2] and clip[1]<=p['y']<=clip[3]):continue
  x,y=xy(p['x'],p['y']);w=p['vao_livre']*scale;L=w/2;side=p['lado'];axis=p['eixo'];typ=p['tipo']
  if axis=='v': d.line(x,y-L,x,y+L,'#FFFFFF',max(2.4,.24*scale))
  else: d.line(x-L,y,x+L,y,'#FFFFFF',max(2.4,.24*scale))
  def leaf_arc(hx,hy,angle0,angle1,r):
   ex=hx+r*math.cos(angle1);ey=hy+r*math.sin(angle1);d.line(hx,hy,ex,ey,'#56696D',.7)
   points=[(hx+r*math.cos(angle0+(angle1-angle0)*i/18),hy+r*math.sin(angle0+(angle1-angle0)*i/18)) for i in range(19)]
   for (ax,ay),(bx,by) in zip(points,points[1:]):d.line(ax,ay,bx,by,'#849397',.35)
  if side and typ=='swing':
   if axis=='h':leaf_arc(x-L,y,0,side*math.pi/2,w)
   else:leaf_arc(x,y-L,math.pi/2,0 if side>0 else math.pi,w)
  elif side and typ=='double':
   if axis=='h':
    leaf_arc(x-L,y,0,side*math.pi/2,L);leaf_arc(x+L,y,math.pi,math.pi-side*math.pi/2,L)
   else:
    leaf_arc(x,y-L,math.pi/2,0 if side>0 else math.pi,L);leaf_arc(x,y+L,-math.pi/2,0 if side>0 else -math.pi,L)
  elif typ=='slide':
   if axis=='h':
    d.line(x-L,y+2,x+L,y+2,'#56696D',.8);d.line(x+L-5,y+5,x+L,y+2,'#56696D',.5);d.line(x+L-5,y-1,x+L,y+2,'#56696D',.5)
   else:
    d.line(x+2,y-L,x+2,y+L,'#56696D',.8);d.line(x-1,y+L-5,x+2,y+L,'#56696D',.5);d.line(x+5,y+L-5,x+2,y+L,'#56696D',.5)
  elif typ=='passbox':
   d.text(x+3,y+3,'PB',5,'#245A69')

 if flows:
  for f in j['fluxos_geometria']:
   if f['codigo'] not in flows:continue
   for a,b in zip(f['pontos'],f['pontos'][1:]):
    x,y=xy(*a);X,Y=xy(*b);d.line(x,y,X,Y,f['cor'],2.8)
   x,y=xy(*f['pontos'][-1]);prev=xy(*f['pontos'][-2]);ang=math.atan2(y-prev[1],x-prev[0]);d.line(x,y,x-7*math.cos(ang-.45),y-7*math.sin(ang-.45),f['cor'],2);d.line(x,y,x-7*math.cos(ang+.45),y-7*math.sin(ang+.45),f['cor'],2);d.text(x+2,y+2,f['codigo'],6,f['cor'])
 return xy
def legend(d,x,y,ids):
 for f in j['fluxos_geometria']:
  if f['codigo'] not in ids:continue
  d.line(x,y+2,x+25,y+2,f['cor'],3);d.text(x+32,y,f['codigo']+'  '+f['nome'],7);y-=15
 return y

SCALE100=10*mm
SCALE75=1000*mm/75
sector_names={'UBS':'Atenção primária','CC':'Cirurgia e recuperação','CC_publico':'Admissão cirúrgica','CME':'Processamento de materiais','Tecnico':'Infraestrutura','Servico':'Apoio e serviços'}
rooms=j['ambientes']
flows=j['fluxos_geometria']
sheets=[]

def key(d,x,y,items,width=58):
 for item in items:
  for line in textwrap.wrap(item,width):
   d.text(x,y,line,10,'#223C43')
   y-=14
  y-=5
 return y

def north_scale(d,x,y,s):
 d.line(x,y,x,y+25,'#254652',1.5)
 d.polygon([(x,y+33),(x-3,y+23),(x+3,y+23)],'#254652')
 d.text(x,y+38,'N',10,center=True)
 x+=26
 for i in range(5):
  d.rect(x+i*s,y,s,4,'#344F58' if i%2==0 else '#FFFFFF')
 for i in (0,1,5):d.text(x+i*s,y-12,str(i),8,center=True)
 d.text(x+5*s+9,y-12,'m',8)

def sheet(name,title,scale,bounds,notes,ids=None,terrain=False):
 d=Draft(name,landscape(A1),title)
 frame(d,title)
 xmin,ymin,xmax,ymax=bounds
 ox=34*mm;oy=64*mm
 xy=project(d,ox,oy,scale,xmin,ymin,clip=None if terrain else bounds,flows=ids,terrain=terrain,equipment=not ids)
 if name.startswith('03_'):
  sy_notes=d.H-350*mm
  d.text(535*mm,sy_notes,'Percurso de entrada',16,'#193647')
  key(d,535*mm,sy_notes-25,['Paciente  •  Admissão → transferência → preparo → antecâmara → cirurgia.','Equipe  •  Entrada norte → barreira → escovação → cirurgia.','Recuperação  •  Transferência para RPA. Alta pela admissão ou remoção ao embarque leste.','Apoio técnico  •  Conferir reservas de infraestrutura nos mapas de elétrica e gases.'],62)
 if terrain:
  for a,b in [((-5,-8),(40,-8)),((-6,-7),(-6,38))]:
   d.line(*xy(*a),*xy(*b),'#60777A',.6)
  d.text(*xy(16,-8.5),'45,00 m',8,center=True)
  d.text(*xy(-6,37.8),'45,00 m',8)
  d.text(*xy(6.9,-1.2),'13,80 m',8,center=True)
  d.text(*xy(25.4,-1.2),'18,80 m',8,center=True)
 north_scale(d,34*mm,43*mm,scale)
 sx=535*mm;sy=d.H-66*mm
 d.text(sx,sy,'Leitura da planta',15,'#193647')
 sy=key(d,sx,sy-27,notes)
 if ids:
  if 'F09' in ids: sy=key(d,sx,sy,['F09 representa a passagem do instrumental pelos equipamentos de barreira da CME.'],56)
  for flow in flows:
   if flow['codigo'] not in ids:continue
   d.line(sx,sy,sx+18,sy,flow['cor'],3)
   sy=key(d,sx+25,sy-3,[flow['codigo']+'  '+flow['nome']],56)
 else:
  for code,color in colors.items():
   d.rect(sx,sy-2,15,10,color)
   d.text(sx+22,sy,sector_names[code],11)
   sy-=19
  sy-=17
  d.text(sx,sy,'A ponta do V marca a frente de uso dos assentos, louças e bancadas.',10,'#254E5E');sy-=23
  d.text(sx,sy,'AMBIENTE',10,'#536970'); d.text(sx+218*mm,sy,'ÁREA',10,'#536970');sy-=19
  codes=[a for a in rooms if terrain or (a['x']>=xmin and a['x']<xmax and a['y']>=ymin and a['y']<ymax)]
  for a in codes:
   d.text(sx,sy,a['codigo']+'  '+a['nome'],10)
   d.text(sx+218*mm,sy,f"{a['area_proposta']:.2f} m²".replace('.',','),10)
   sy-=16
 d.close()
 sheets.append(name)

sheet('01_IMPLANTACAO','Implantação e programa | A1 • 1:100',SCALE100,(-7,-9,40,38),['Terreno hipotético de 45 × 45 m. A chegada pública ocorre pela frente dos pavilhões. O jardim entre os blocos integra o paisagismo.'],terrain=True)
sheet('02_ATENCAO_PRIMARIA','Atenção primária | A1 • 1:75',SCALE75,(-3.1,-.3,13.85,29.2),['A vacinação ocupa a faixa de chegada e os consultórios ocupam o setor posterior. Os códigos vinculam a planta ao quadro de ambientes.'])
sheet('03_BLOCO_CIRURGICO','Bloco cirúrgico e CME | A1 • 1:75',SCALE75,(15.9,-.3,35.05,35.4),['Localize preparo, antecâmara, cirurgia e recuperação pelas identificações na planta. As portas representam o controle espacial proposto.'])
for nr,ids,title in [(4,['F01','F02','F03','F12','F15'],'Pacientes, acompanhantes e alta'),(5,['F04','F08','F13'],'Equipe, remoção e manutenção'),(6,['F05','F06','F07','F09','F10','F11','F14'],'Materiais, CME e resíduos')]:

 sheet(f'{nr:02d}_FLUXOS',title+' | A1 • 1:100',SCALE100,(-7,-9,40,38),['As cores identificam os percursos de estudo. A seta indica o destino de cada percurso.'],ids,True)

# Ampliação dos sanitários para leitura do movimento e das frentes de uso.
def sanitarios():
 d=Draft('07_SANITARIOS',landscape(A1),'Ampliação dos sanitários')
 frame(d,'Sanitários e frentes de uso | A1 • 1:25')
 for idx,code in enumerate(('U03','U04','C03','C07','U17')):
  sala=next(a for a in rooms if a['codigo']==code)
  x,y,w,h=(sala[k] for k in ('x','y','w','h'))
  escala=40*mm
  ox=(35+(idx%3)*265)*mm
  oy=(348-(idx//3)*216)*mm
  # Limite de enquadramento físico. Desenhos vetoriais conservam a escala.
  d.c.saveState()
  path=d.c.beginPath();path.rect(ox-3*mm,oy-3*mm,(w+.15)*escala,(h+.15)*escala)
  d.c.clipPath(path,stroke=0,fill=0)
  svg_start=len(d.svg)
  xy=project(d,ox,oy,escala,x,y,clip=(x-.12,y-.12,x+w+.12,y+h+.12),labels=False)
  for e in j['equipamentos_geometria']:
   if e['ambiente']!=code or e['tipo']!='turn':continue
   cx=e['x']+e['w']/2; cy=e['y']+e['h']/2
   pts=[xy(cx+e['w']/2*math.cos(i*math.pi/30),cy+e['h']/2*math.sin(i*math.pi/30)) for i in range(61)]
   for k in range(0,60,2):d.line(*pts[k],*pts[k+1],'#718C95',1.0)
  d.c.restoreState()
  d.svg.insert(svg_start,f'<defs><clipPath id="clip{code}"><rect x="{ox-3*mm}" y="{d.H-(oy-3*mm+(h+.15)*escala)}" width="{(w+.15)*escala}" height="{(h+.15)*escala}"/></clipPath></defs><g clip-path="url(#clip{code})">');d.svg.append('</g>')
  d.text(ox,oy-9*mm,code+'  '+sala['nome'],13,'#193647')
  d.text(ox,oy-15*mm,'Área do ambiente  '+str(sala['area_proposta']).replace('.',',')+' m²',10)
 x=565*mm;y=255*mm
 d.text(x,y,'Uso das peças',18,'#193647')
 key(d,x,y-30,['O V aponta para o lado de aproximação da louça. A torneira indica o fundo da cuba. A caixa retangular marca o fundo da bacia.','O círculo tracejado marca a reserva de giro do cadastro. Barras e vãos dependem de conferência dimensional e detalhamento.'],56)
 north_scale(d,32*mm,46*mm,escala)
 d.close();sheets.append(d.name)

sanitarios()

from suplementos import emitir
emitir(globals())
with fitz.open() as combined:
 for name in sheets:
  with fitz.open(f'{O}/{name}.pdf') as pdf:
   assert pdf.page_count==1
   pdf[0].get_pixmap(alpha=False).save(f'{O}/{name}.png')
   combined.insert_pdf(pdf)
 combined.save(f'{O}/CADERNO_PRANCHAS_V06.pdf',deflate=True)

with (args.out/'PROGRAMA_V06.csv').open('w',newline='',encoding='utf-8-sig') as fp:
 fields=list(dict.fromkeys(k for a in rooms for k in a if k not in ['poligono','x','y']))
 writer=csv.DictWriter(fp,fields,delimiter=';',extrasaction='ignore')
 writer.writeheader()
 writer.writerows(rooms)

polygons={a['codigo']:Polygon(a['poligono']) for a in rooms}
result={'ambientes':len(rooms),'area_poligonos_m2':round(sum(p.area for p in polygons.values()),2),'areas_divergentes':{},'sobreposicoes_ambientes':[],'rotas_intersecao_parede':[]}
for a in rooms:
 area=polygons[a['codigo']].area
 if abs(area-a['area_proposta'])>.02:result['areas_divergentes'][a['codigo']]=round(area,3)
for i,a in enumerate(rooms):
 for b in rooms[i+1:]:
  inter=polygons[a['codigo']].intersection(polygons[b['codigo']]).area
  if inter>.01:result['sobreposicoes_ambientes'].append([a['codigo'],b['codigo'],round(inter,3)])
wall=unary_union([box(e['x'],e['y'],e['x']+e['w'],e['y']+e['h']) for e in j['paredes_blocos'] if e['z']<.15 and e['altura']>.2]+[box(*e['rect']) for e in j['particoes_internas']])
for route in flows:
 line=LineString(route['pontos'])
 hit=line.intersection(wall)
 if hit.length>.03:result['rotas_intersecao_parede'].append({'codigo':route['codigo'],'comprimento_intersecao_m':round(hit.length,3),'local':hit.wkt})
result['intersecoes_eixo_mobiliario']=[]
result['atravessamentos_equipamentos_barreira_CME']=[]
for rota in flows:
 eixo=LineString(rota['pontos'])
 for movel in j['equipamentos_geometria']:
  if movel['tipo'] in ('turn','focus','subspace'):continue
  planta=box(movel['x'],movel['y'],movel['x']+movel['w'],movel['y']+movel['h'])
  comprimento=eixo.intersection(planta).length
  if comprimento<=.05:continue
  esperado=rota['codigo']=='F09' and movel['codigo'] in ('M03-LAV','M02-AUT')
  chave='atravessamentos_equipamentos_barreira_CME' if esperado else 'intersecoes_eixo_mobiliario'
  result[chave].append({'fluxo':rota['codigo'],'equipamento':movel['codigo'],'comprimento_m':round(comprimento,3)})
result['vao_livre_proposto_m']={p['codigo']:p['vao_livre'] for p in j['portas']}
result['aberturas_externas_para_jardim']=[p['codigo'] for p in j['portas'] if 'EXTERIOR' in [p['de'],p['para']] and 13.6<=p['x']<=16.2 and .2<p['y']<28.8]
result['criterio']='Interseção bidimensional do eixo desenhado com paredes junto ao piso. Validar giro, envelopes de passagem, evacuação e operação.'
(args.out/'VERIFICACAO_GEOMETRICA_PRANCHAS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print('Pranchas',len(sheets),'ambientes',len(rooms),'interseções de fluxo',len(result['rotas_intersecao_parede']))

# Confere os identificadores no texto efetivamente gravado no caderno.
pontos=json.loads((args.input.parent/'pontos.json').read_text(encoding='utf-8-sig'))
with fitz.open(f'{O}/CADERNO_PRANCHAS_V06.pdf') as entregue:
 assert len(entregue)==len(sheets)
 conteudo=' '.join(p.get_text() for p in entregue)
 sem_marcador=[p['id'] for p in pontos if p['id'] not in conteudo]
 assert not sem_marcador,sem_marcador
 assert 'V05' not in conteudo
result['paginas_pdf_reabertas']=len(sheets)
result['identificadores_de_pontos_conferidos_no_pdf']=len(pontos)
result['arquivos_png']=len(sheets)
(args.out/'VERIFICACAO_GEOMETRICA_PRANCHAS.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
