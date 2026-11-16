import json, os, math, textwrap, fitz, ezdxf
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color, white, black
from reportlab.lib.pagesizes import A1, landscape, portrait
from reportlab.lib.units import mm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from xml.sax.saxutils import escape
P='SAIDA_REVISAO_AULAS_8_A_10'; O=P+'/pranchas';os.makedirs(O,exist_ok=True)
j=json.load(open(P+'/programa_geometria_v04.json',encoding='utf-8-sig'))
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
 d.rect(18*mm,15*mm,d.W-36*mm,d.H-30*mm,'none','#84969E',.7);d.text(25*mm,d.H-27*mm,'ESTUDO PRELIMINAR  |  APS + CIRURGIA AMBULATORIAL',13,'#193647');d.text(25*mm,d.H-34*mm,subtitle,8,'#546C78');d.line(25*mm,d.H-38*mm,d.W-25*mm,d.H-38*mm,'#AABDC4',.6)
 d.line(25*mm,30*mm,d.W-25*mm,30*mm,'#AABDC4',.6);d.text(25*mm,23*mm,'V04 • Abertura proposta conforme modelo; ferragens a validar • Estudo preliminar',8,'#354F59');d.text(d.W-65*mm,23*mm,d.name+'  |  11/2026',8,'#354F59',True)
def project(d,ox,oy,scale,xmin=0,ymin=0,clip=None,labels=True,equipment=True,flows=None,terrain=False):
 def xy(x,y):return ox+(x-xmin)*scale,oy+(y-ymin)*scale
 if terrain:
  x,y=xy(-5,-7);d.rect(x,y,45*scale,45*scale,'none','#72858A',1)
  for xx,yy,ww,hh,fill,label in [(13.8,0,2.2,29,'#E2F0DD','JARDIM'),(0,32,12,4,'#EEF5EA','EXPANSÃO 48 m²'),(13.1,-7,3.6,7,'#ECE9DF','BAIA'),(16,29,18.8,2.2,'#EFECE4','SERVIÇO NORTE')]:
   X,Y=xy(xx,yy);d.rect(X,Y,ww*scale,hh*scale,fill,'#C0CAC2',.4);d.text(X+ww*scale/2,Y+hh*scale/2,label,5.5,'#526660',True)
 for a in j['ambientes']:
  x,y,w,h=a['x'],a['y'],a['w'],a['h']
  if clip and (x+w<clip[0] or x>clip[2] or y+h<clip[1] or y>clip[3]):continue
  X,Y=xy(x,y);sector=a.get('setor','');fill=colors.get(sector,'#F4F5F1');d.polygon([xy(*p) for p in a['poligono']],fill) if a['codigo']=='C06' else d.rect(X,Y,w*scale,h*scale,fill,'#617279',.6)
  if labels and a['codigo'] not in ('C06',) and w*scale>28 and h*scale>18:
   d.text(X+w*scale/2,Y+h*scale/2+5,a['codigo'],7.2,'#142D37',True)
   lines=textwrap.wrap(a['nome'],max(9,int(w*scale/5.2)))[:2]
   for i,line in enumerate(lines):d.text(X+w*scale/2,Y+h*scale/2-3-i*6,line,5.7,'#344A50',True)
   if h*scale>40:d.text(X+w*scale/2,Y+h*scale/2-16,a['area_proposta'].__str__().replace('.',',')+' m²',5.7,'#344A50',True)
 for block in j.get('paredes_blocos',[]):
  if block.get('tag')!='Paredes_planta':continue
  bx,by=block['x'],block['y']
  if clip and not (clip[0]-.3<=bx<=clip[2]+.3 and clip[1]-.3<=by<=clip[3]+.3):continue
  X,Y=xy(bx,by);d.rect(X,Y,block['w']*scale,block['h']*scale,'#56686C','#56686C',.1)
 for part in j.get('particoes_internas',[]):
  x1,y1,x2,y2=part['rect'];X,Y=xy(x1,y1);d.rect(X,Y,(x2-x1)*scale,(y2-y1)*scale,'#737F80','#737F80',.3)
 if equipment:
  for e in j['equipamentos_geometria']:
   x,y=e['x'],e['y'];
   if clip and (x<clip[0] or x>clip[2] or y<clip[1] or y>clip[3]):continue
   if e['tipo'] in ['turn','subspace']:continue
   X,Y=xy(x,y);d.rect(X,Y,e['w']*scale,e['h']*scale,'none','#89989C',.35)
   if e['tipo']=='chair':
    a=e.get('angulo_graus',0);W=e['w']*scale;H=e['h']*scale
    if a==90:d.line(X,Y,X,Y+H,'#315E75',1.2)
    elif a==-90:d.line(X+W,Y,X+W,Y+H,'#315E75',1.2)
    elif a==180:d.line(X,Y,X+W,Y,'#315E75',1.2)
    else:d.line(X,Y+H,X+W,Y+H,'#315E75',1.2)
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
# P01
s=mm*10/1 # 1 metre = 10mm at 1:100
d=Draft('P01_IMPLANTACAO',landscape(A1),'P01 Implantação');frame(d,'P01  |  Implantação hipotética, planta e organização funcional  |  A1 1:100')
ox=85*mm;oy=95*mm;xy=project(d,ox,oy,s,terrain=True)
d.text(ox+14*s,oy+31*s,'N ↑  (hipótese)',11,'#145F77');d.text(ox+14*s,oy-8.2*s,'45,00 m  •  terreno hipotético',9,'#334D57',True);d.text(ox-6*s,oy+15*s,'45,00 m',9,'#334D57');d.line(*xy(-5,-8),*xy(40,-8),'#526770',.6)
d.text(*xy(19.3,6.8),'C06 • Vestiário barreira • 8,64 m²',6,'#203C48');d.line(*xy(21,7.0),*xy(21.4,8.1),'#203C48',.5)
for xx,ww,label in [(0,13.8,'13,80 m APS'),(16,18.8,'18,80 m CC')]:
 X,Y=xy(xx,30.8);d.line(X,Y,X+ww*s,Y,'#526770',.6);d.text(X+ww*s/2,Y+3,label,7,'#334D57',True)
X,Y=xy(35.3,0);d.line(X,Y,X,Y+29*s,'#526770',.6);d.text(X+3,Y+14.5*s,'29,00 m',7,'#334D57')
x=590*mm;y=475*mm
d.text(x,y,'LEGENDA',12,'#183B4A');y-=20
for label,col in [('APS / atendimento','#E4F2F4'),('Cirurgia / restrito','#EDE8F6'),('CME / processamento','#E1F3EA'),('Serviços e apoios','#F5E9DF')]:d.rect(x,y-3,13,10,col);d.text(x+20,y,label,8);y-=18
for line in ['Pavilhões 945,40 m²','Edificada com apoios 969,72 m²','Cobertura estimada 1.100,08 m²','Terreno hipotético 2.025 m²','Vãos principais: 1,20 a 1,60 m','Conferir manobras e acessibilidade'] :d.text(x,y,line,8);y-=15
d.close()
# P02 two independent sheets; combined later
for n,ids,sub in [('A',['F01','F02','F03','F04','F08','F12','F15'],'Pacientes, equipe, alta e remoção'),('B',['F05','F06','F07','F09','F10','F11','F13','F14'],'Materiais, resíduos e manutenção')]:
 d=Draft('P02_FLUXOS_'+n,landscape(A1),'P02 Fluxos '+n);frame(d,'P02'+n+'  |  '+sub+'  |  diagrama sobre planta, sem escala operacional')
 xy=project(d,75*mm,82*mm,mm*9,terrain=True,labels=False,equipment=False,flows=ids)
 x=520*mm;y=475*mm;d.text(x,y,'FLUXOS REPRESENTADOS',11,'#183B4A');y=legend(d,x,y-22,ids)
 for line in ['X1 e X2: pontos externos de controle,','localização e operação a validar.','Material contaminado e resíduos:','carros fechados; janela operacional.','Não comprova segregação real.']:
  y-=3;d.text(x,y,line,7);y-=13
 for pt,label in [((15,21.1),'X1'),((19,30.1),'X2')]:
  X,Y=xy(*pt);d.rect(X-6,Y-6,12,12,'#FFFFFF','#C06C20',1);d.text(X,Y-2,label,6,'#9A5110',True)
 d.close()
# P03
d=Draft('P03_CC_CME',portrait(A1),'P03 Centro cirúrgico e CME');frame(d,'P03  |  Bloco cirúrgico e CME  |  A1 1:50')
xy=project(d,42*mm,170*mm,mm*20,xmin=16,ymin=0,clip=(16,0,34.8,29),labels=True)
X,Y=xy(26.6,19.55);d.line(X,Y,X+5.8*mm*20,Y,'#315760',.65);d.text(X+2.9*mm*20,Y+3,'5,80 m',7,'#315760',True)
X,Y=xy(32.1,14);d.line(X,Y,X,Y+6*mm*20,'#315760',.65);d.text(X-5,Y+3*mm*20,'6,00 m',7,'#315760',True)
d.text(*xy(24.1,22.1),'2,40 m',6,'#315760');d.text(*xy(32.7,22.1),'2,00 m',6,'#315760');d.text(*xy(20.3,7.75),'C06  VESTIÁRIO  8,64 m²',6,'#203C48');d.text(42*mm,150*mm,'C10  SALA CIRÚRGICA: 5,80 × 6,00 m = 34,80 m²',10,'#193D4B');d.text(42*mm,143*mm,'C11  RPA: 47,12 m²  |  CR: 2,40 m  |  CS: 2,00 m',10,'#193D4B');d.text(42*mm,136*mm,'M01/M02/M03: esterilizado / preparo / recepção e limpeza.',9);d.text(42*mm,129*mm,'D62: pass-box intertravado, somente volumes; D45 e D61: saída de emergência.',9);d.text(42*mm,122*mm,'C06 barreira de equipe; C09 escovação. Verificar controle e equipamentos de barreira.',9)
d.close()
# P04 diagram
D=Draft('P04_PARTIDOS_ADJACENCIAS',landscape(A1),'P04 Partidos e relações');frame(D,'P04  |  Relações funcionais e comparação de alternativas  |  sem escala')
D.text(40*mm,500*mm,'PARTIDO P1 — PAVILHÕES PARALELOS (ESTUDO ESCOLHIDO)',12,'#193647')
for x,y,w,h,label,col in [(50,390,105,80,'APS','#E4F2F4'),(185,390,105,80,'CIRURGIA + RPA','#EDE8F6'),(310,390,80,80,'CME','#E1F3EA')]:D.rect(x*mm,y*mm,w*mm,h*mm,col,'#80949C',1);D.text((x+w/2)*mm,(y+h/2)*mm,label,13,'#193647',True)
D.line(155*mm,430*mm,185*mm,430*mm,'#376D82',2);D.line(290*mm,430*mm,310*mm,430*mm,'#376D82',2)
D.text(50*mm,373*mm,'Entradas separadas, jardim intermediário, serviço controlado; hipótese de expansão.',9)
D.text(40*mm,340*mm,'PARTIDO P2 — BARRA ÚNICA (NÃO MODELADO)',12,'#193647')
for x,w,label,col in [(50,100,'APS','#E4F2F4'),(150,120,'EIXO COMPARTILHADO','#F5E9DF'),(270,120,'CIRURGIA + CME','#EDE8F6')]:D.rect(x*mm,240*mm,w*mm,70*mm,col,'#80949C',1);D.text((x+w/2)*mm,275*mm,label,10,'#193647',True)
D.text(50*mm,222*mm,'Possível redução da envoltória; exige controlar cruzamentos e limita independência.',9)
x=430*mm;y=500*mm
D.text(x,y,'COMPARAÇÃO DE ENSAIOS',11,'#193647');y-=20
D.rect(x,y-18,360*mm,18,'#E9F0F1','#AABDC4',.5)
for dx,label in [(3,'CRITÉRIO'),(115,'P1'),(220,'P2 (NÃO MODELADO)')]:D.text(x+dx*mm,y-12,label,8)
y-=18
for name,a,b in [('Pavilhões brutos','945,40 m²','945,40 m²; sem otimização'),('Parede compartilhada','não aplicada','939,60 m² hipotéticos'),('Remoção','F08 = 25,20 m','33,50 m; +8,30 m'),('Contaminado','F06 = 30,90 m','mesma hipótese de eixo'),('Equipe / escovação','F04 = 28,55 m','mesma hipótese de eixo'),('Cruzamentos','acessos separados','eixo concentra usos'),('Expansão e manutenção','maior independência','exige compatibilização')]:
 D.rect(x,y-18,360*mm,18,'none','#D2DDDF',.4)
 for dx,value in [(3,name),(115,a),(220,b)]:D.text(x+dx*mm,y-12,value,7.5)
 y-=18
y-=18
for line in ['P2 é ensaio geométrico simplificado, não projeto executado.', 'Remoção P2: 0,5 + 4,5 + 9,8 + 9,5 + 9,2 = 33,5 m.', 'Setores UTI, emergência 24 h, internação, imagem e morgue ausentes.', 'Retaguarda é externa: não é adjacência física.', 'Recepção / espera / acolhimento; ginecologia / sanitário;', 'cirurgia / escovação / RPA / CME; separar copa e área suja.', 'Relações e fontes completas no CSV.']:
 D.text(x,y,line,8,'#193647');y-=15
D.close()
# DXF (base conceptual geometry, metre units)
doc=ezdxf.new();doc.units=ezdxf.units.M; m=doc.modelspace()
for a in j['ambientes']:
 x,y,w,h=a['x'],a['y'],a['w'],a['h'];m.add_lwpolyline(a['poligono'],close=True,dxfattribs={'layer':'AMBIENTES'});m.add_text(a['codigo']+' '+a['nome'],dxfattribs={'height':.18,'insert':(x+.1,y+h/2),'layer':'ROTULOS'})
for f in j['fluxos_geometria']:m.add_lwpolyline(f['pontos'],dxfattribs={'layer':'FLUXO_'+f['codigo']})
for e in j['equipamentos_geometria']:
 x,y,w,h=e['x'],e['y'],e['w'],e['h'];m.add_lwpolyline([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],close=True,dxfattribs={'layer':'EQUIPAMENTOS'})
doc.saveas(O+'/BASE_EDITAVEL.dxf')
files=['P01_IMPLANTACAO','P02_FLUXOS_A','P02_FLUXOS_B','P03_CC_CME','P04_PARTIDOS_ADJACENCIAS'];combined=fitz.open()
for name in files:
 src=fitz.open(O+'/'+name+'.pdf');combined.insert_pdf(src);page=src[0];page.get_pixmap(matrix=fitz.Matrix(1,1),alpha=False).save(O+'/'+name+'.png');page.get_pixmap(matrix=fitz.Matrix(.25,.25),alpha=False).save(O+'/'+name+'_mini.png');src.close()
combined.save(O+'/CADERNO_PRANCHAS.pdf');combined.close()
p02=fitz.open()
for name in ['P02_FLUXOS_A','P02_FLUXOS_B']:
 src=fitz.open(O+'/'+name+'.pdf');p02.insert_pdf(src);src.close()
p02.save(O+'/P02_FLUXOS.pdf');p02.close()
print('OK',files)

