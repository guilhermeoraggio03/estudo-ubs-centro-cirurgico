from pathlib import Path
import json,math,csv
OUT=Path(__file__).resolve().parents[1]
d=json.loads((OUT/'programa_geometria.json').read_text(encoding='utf-8'))
R={r['codigo']:r for r in d['ambientes']}
doors=[];windows=[];eq=[];flows=[]
def door(code,a,b,axis,x,y,w=1.2,side=1,style='swing'):
 doors.append(dict(codigo=code,de=a,para=b,eixo=axis,x=x,y=y,vao_livre=w,altura=2.1,lado=side,tipo=style,fechamento='a definir; controle e auto-fechamento no bloco restrito'))
door('D01','U02','EXTERIOR','h',6.9,.1,1.6,1,'double')
door('D02','U01','UC','h',6.9,5.3,2.0,0,'open')
door('D03','U03','U01','h',1.65,2.9,1,-1,'slide')
door('D04','U04','U01','h',4.35,2.9,1,-1,'slide')
door('D05','U01','U02','h',6.9,2.9,2.4,0,'open')
door('D06','U01','U19','v',8.2,4.1,1.2,1,'slide')
for i,(a,y,w) in enumerate([('U05',7,1.2),('U06',10.5,1.2),('U08',14,1),('U09',17,1.2),('U10',20.6,1.2),('U11',25,1.2)]):door('D1'+str(i),a,'UC','v',5.6,y,w,-1)
door('D17','U06','U07','h',1.55,12.7,1,1,'slide')
for i,(a,y,w) in enumerate([('U12',7.8,1.2),('U13',10.5,1.2),('U14',15,1.2),('U15',17.6,1.2),('U16',21.4,1),('U17',24.7,1),('U18',27.5,1)]):door('D2'+str(i),a,'UC','v',8.2,y,w,1)
door('D28','UC','EXTERIOR','h',6.9,28.9,1.4,-1,'double')
door('D29','U20','UC','v',5.6,27.6,1,-1)
door('D-ALM','U21','EXTERIOR','h',1.6,28.9,1,-1)
door('D30','C01','EXTERIOR','h',19.7,.1,1.6,1,'double')
for i,(a,x,w) in enumerate([('C01',20,1.4),('C02',26.5,1.2),('C03',30.5,1),('C04',33.3,1)]):door('D3'+str(i+1),a,'CP','h',x,4.9,w,-1,'slide' if a=='C03' else 'swing')
door('D35','CP','EXTERIOR','v',34.7,6.2,1.4,-1,'double')
door('D40','CP','C05','h',18.1,7.5,1.2,1)
door('D41','C05','CX','h',18.1,11.7,1.2,-1)
door('D42','CP','C06','h',22.8,7.5,1,1,'slide')
door('D43','C06','CX','h',23.2,11.7,1,1,'slide')
door('D44','C06','C07','h',21.4,9.3,1,-1,'slide')
door('D45','CR','CP','h',25.2,7.5,1.4,1,'double')
door('D46','CX','CR','v',23.9,12.8,2,0,'open')
door('D47','CR','C08','v',26.5,9.3,1.2,1)
door('D48','CR','C09','v',26.5,12.7,1.8,0,'open')
door('D49','CR','C10','v',26.5,15.5,1.6,1,'double')
door('D50','CR','C11','v',23.9,16.0,1.4,-1,'double')
door('D51','CX','C11','h',20,13.9,1.4,1,'double')
door('D52','C11','EXTERIOR','v',16.1,15,1.4,1,'double')
door('D53','C10','CS','v',32.5,18.2,1.2,-1)
door('D54','CS','C12','v',32.5,21.9,1.2,-1)
door('D55','CS','C13','v',32.5,25,1,-1)
door('D56','CR','M01','v',23.9,21.8,1.2,-1)
door('D57','CR','M02','v',23.9,24.7,1.2,-1)
door('D58','M03','EXTERIOR','h',19,28.9,1.2,-1)
door('D59','CS','EXTERIOR','h',33.6,28.9,1.4,-1,'double')
door('D60','C14','EXTERIOR','h',29.5,28.9,1.4,-1,'double')
door('D61','CR','EXTERIOR','h',25.2,28.9,1.4,-1,'double')
for r in d['ambientes']:
 if r['codigo'].startswith('T'):
  door('D-'+r['codigo'],r['codigo'],'EXTERIOR','h',r['x']+r['w']/2,r['y']-.1,1.2,1)
def win(code,axis,x,y,w):windows.append(dict(codigo=code,eixo=axis,x=x,y=y,largura=w,peitoril=1.1,verga=2.3))
for code in ['U05','U06','U09','U10','U11']:
 r=R[code];win('J-'+code,'v',.1,r['y']+r['h']/2,1.8)
for code in ['U12','U13','U14','U15','U16']:
 r=R[code];win('J-'+code,'v',13.7,r['y']+r['h']/2,1.8)
for code in ['U03','U04','U19','C01','C02','C03','C04']:
 r=R[code];win('J-'+code,'h',r['x']+r['w']/2,.1,min(r['w']-.6,2.4))
win('J-U18','h',11,28.9,2)
win('J-C11','v',16.1,18.5,1.5)
def equip(code,room,name,x,y,w,h,z=.75,typ='box',source=None):
 eq.append(dict(codigo=code,ambiente=room,nome=name,x=x,y=y,w=w,h=h,altura=z,tipo=typ,fonte=source or R[room]['fonte'],potencia='PENDENTE fabricante',classificacao_eletrica='PENDENTE clínico/engenharia'))
for code in ['U05','U06','U09','U12','U14','C02']:
 r=R[code];x,y,w,h=r['x'],r['y'],r['w'],r['h']
 equip(code+'-M',code,'Maca de exame',x+w-1.4,y+.55,.8,2,.8,'bed')
 equip(code+'-D',code,'Mesa atendimento',x+.35,y+.3,1.4,.7)
 for j in range(2):equip(code+'-S'+str(j),code,'Cadeira',x+.45+j*.65,y+1.2,.45,.45,.45,'chair')
 equip(code+'-L',code,'Lavatório',x+.25,y+h-.75,.6,.5,.85,'sink')
for code in ['U03','U04','U07','C03','C07']:
 r=R[code];x,y,w,h=r['x'],r['y'],r['w'],r['h']; reverse=code in ['U07','C07']
 fy=y+h-.85 if reverse else y+.2
 equip(code+'-B',code,'Bacia e barras reserva',x+.2,fy,.42,.65,.42,'toilet')
 equip(code+'-L',code,'Lavatório acessível',x+w-.7,fy,.5,.45,.8,'sink')
 equip(code+'-G',code,'Giro reservado Ø1,50m; não comprova transferência',x+w/2-.75,y+(h-1.5)/2,1.5,1.5,.015,'turn')
for code,n in [('U01',8),('C01',8)]:
 r=R[code]
 for i in range(n):equip(code+'-A'+str(i+1),code,'Assento espera',r['x']+.2+(i%4)*.6,r['y']+.2+(i//4)*.7,.48,.48,.45,'chair')
equip('U01-BAL','U01','Balcão recepção com trecho acessível',4.7,3.4,1.4,.65)
for code in ['C01','C04','U16']:
 r=R[code];equip(code+'-BAL',code,'Balcão / mesa administrativa',r['x']+r['w']-2,r['y']+.3,1.6,.7)
equip('U10-OD','U10','Equipo odontológico',1.8,20,1,2.1,.85,'bed')
equip('U10-B','U10','Bancada odontologia',.5,22.2,2.5,.6,.85)
for code in ['U13','U15','U19','U08','U18','C12','C13','M01','M02','M03','C08']:
 r=R[code];equip(code+'-BC',code,'Bancada / apoio conforme programa',r['x']+.35,r['y']+.25,min(2.5,r['w']-.7),.6,.85)
if True:
 equip('U13-F','U13','Câmara rede de frio; fabricante pendente',12.4,9.3,.8,.8,1.8)
 equip('U19-ES','U19','Estantes farmácia',12.8,.6,.45,3.6,1.8)
 equip('U15-P1','U15','Poltrona medicação',11.2,16.4,.85,1.4,.8,'bed')
 equip('U15-P2','U15','Poltrona medicação',12.4,16.4,.85,1.4,.8,'bed')
 equip('U11-T','U11','Mesa coletiva',1.4,23.9,2.5,1.2)
 equip('U17-S','U17','Reserva sanitário acessível APS (subárea incluída)',10.9,23.6,2.4,2.2,.02,'subspace')
 equip('U17-B','U17','Bacia sanitário equipe',13,25.1,.42,.65,.42,'toilet')
 equip('U17-L','U17','Lavatório sanitário equipe',11.1,25.4,.55,.5,.8,'sink')
 equip('U17-G','U17','Giro reservado equipe',11.3,23.7,1.5,1.5,.015,'turn')
 equip('U17-ARM','U17','Armário vestuário',8.7,25,.5,.8,1.8)
 equip('U18-M','U18','Mesa copa',10.8,27.2,1.5,.8)
 equip('C05-M','C05','Maca preparo',16.6,8.1,.85,2.1,.8,'bed')
 equip('C05-L','C05','Lavatório preparo',16.5,10.7,.6,.5,.85,'sink')
 equip('C06-ARM','C06','Lockers barreira',20.5,7.9,.6,.8,1.8)
 equip('C06-BAN','C06','Banco de troca',21.4,7.9,.45,.8,.45)
 equip('C07-G2','C06','Giro reservado na entrada barreira',21.9,7.7,1.5,1.5,.015,'turn')
 equip('C08-AN','C08','Guarda de carro anestesia',30.8,8.2,.9,1.1,1.4)
 equip('C09-ESC','C09','Escovação duas torneiras',29.5,12,2,.6,.9,'sink')
 equip('C10-MESA','C10','Mesa cirúrgica',28.9,15.8,.65,2,.85,'bed')
 equip('C10-AN','C10','Aparelho de anestesia',29.9,14.6,.8,.8,1.4)
 equip('C10-MON','C10','Monitor multiparamétrico',31.1,14.5,.5,.5,1.3)
 equip('C10-BIS','C10','Bisturi elétrico',27.1,18.8,.6,.6,.9)
 equip('C10-INST','C10','Mesa instrumental',30.6,17,.6,1.2,.9)
 equip('C10-BOM','C10','Bombas infusão/seringa em suporte',28.1,14.6,.4,.4,1.5)
 equip('C10-FOCO','C10','Projeção foco cirúrgico',28.8,16.2,1,1,2.7,'focus')
 equip('C11-M1','C11','Maca RPA 1',17,16,.9,2.1,.8,'bed')
 equip('C11-M2','C11','Maca RPA 2',19.2,16,.9,2.1,.8,'bed')
 equip('C11-POSTO','C11','Posto enfermagem com visão das 2 macas',21.5,18.6,1.6,.7,.75)
 equip('C11-EM','C11','Carro emergência; desfibrilador',22.6,14.6,.7,.7,1)
 equip('C11-L','C11','Lavatório RPA',16.6,19.4,.6,.5,.85,'sink')
 equip('M03-LAV','M03','Lavadora barreira proposta; validar fabricante',19.6,25.75,1.2,.7,1.6)
 equip('M02-AUT','M02','Autoclave barreira proposta; validar fabricante',19.5,22.95,1.4,.7,1.6)
 equip('M01-EST','M01','Estantes esterilizado',16.5,21.4,.45,1.5,1.8)
 equip('M02-PRE','M02','Preparo/selagem',21.2,23.8,1.5,.65,.85)
 equip('T01-CP','T01','Compressor/vácuo odontológico reserva',-2.2,19.6,1.4,1.8,1.2)
 equip('T03-GAS','T03','Reserva equipamentos gases; sem distâncias aprovadas',37.3,26.4,1.8,2.8,1.8)
# Compartimentação secundária do sanitário APS; subárea já incluída em U17.
d['particoes_internas']=[{'codigo':'PI-U17-V','eixo':'v','x':10.8,'y':24.7,'comprimento':2.6}]
door('D-U17S','U17','U17','v',10.8,24.5,1,1,'slide')
def flow(code,label,color,points):flows.append(dict(codigo=code,nome=label,cor=color,pontos=points))
flow('F01','Paciente APS','#1683B5',[[6.9,-3],[6.9,1.2],[6.9,4.4],[6.9,7.8],[10.5,7.8]])
flow('F02','Paciente cirúrgico / maca','#2457C5',[[19.7,-3],[19.7,3],[20,6.2],[18.1,6.2],[18.1,12.8],[25.2,12.8],[25.2,15.5],[28.3,15.5]])
flow('F03','Cirurgia para RPA','#8155A8',[[28.4,15.5],[25.2,15.5],[25.2,16],[21.4,16]])
flow('F04','Equipe pela barreira e escovação','#A86D1B',[[34.7,6.2],[22.8,6.2],[22.8,8.5],[23.2,10.5],[23.2,12.4],[25,12.4],[28.7,12.4],[25,13.3],[25,14.4]])
flow('F05','Esterilizado CME para cirurgia','#218652',[[22.7,21.8],[24.8,21.8],[24.8,16.2],[27.5,16.2]])
flow('F06','Contaminado contido para CME','#C04A3D',[[31.7,18.2],[33.6,18.2],[33.6,30.1],[19,30.1],[19,27.6]])
flow('F07','Resíduos em carro fechado','#8B3537',[[31.7,21.9],[33.9,21.9],[33.9,30.5],[32,30.5],[32,33.5]])
flow('F08','Remoção de intercorrência / excepcional óbito','#AC2860',[[20.7,16.5],[20.7,15],[15,15],[15,-3]])
flow('F09','CME sujo para limpo por equipamentos barreira','#218652',[[20.2,27.5],[20.2,24.8],[20.2,21.8]])
flow('F10','Instrumental APS contaminado contido','#C04A3D',[[4.1,14],[6.9,14],[6.9,30.1],[18.6,30.1],[18.6,27.5]])
flow('F11','Esterilizado CME para APS; ponto controlado no jardim','#3A8F70',[[17.4,21.1],[15,21.1],[15,30.8],[1.6,30.8],[1.6,27.5]])
door('D62','M01','EXTERIOR','v',16.1,21.1,1.2,1,'passbox')
for p in doors:
 if p['codigo'] in ['D12','D20','D22','D26','D29','D55']:p['tipo']='slide'
 if p['codigo'] in ['D-T01','D-T03']:p['lado']=-1
 if p['codigo'] in ['D45','D61']:p['fechamento']='SOMENTE SAÍDA DE EMERGÊNCIA; sem entrada cotidiana; alarme e ferragens a validar'
 if p['codigo']=='D62':p['fechamento']='PASS-BOX INTERTRAVADO proposto; somente volumes fechados; não é acesso de pessoas'
for e in eq:
 if e['ambiente'] in ['U05','U06','U09']:
  if e['codigo'].endswith('-M'):e['x']=.65
  if e['codigo'].endswith('-D'):e['x']=2.8
  if e['codigo'].endswith('-S0'):e['x']=2.9
  if e['codigo'].endswith('-S1'):e['x']=3.6
 if e['codigo']=='C11-EM':e['y']=14.3
 if e['codigo']=='M01-BC':e.update(x=16.55,y=22.35)
 if e['codigo']=='M01-EST':e.update(x=21,y=22.55,w=2.4,h=.45)
 if e['codigo']=='C07-B':e.update(x=20.25,y=10.75)
 if e['codigo']=='C07-L':e.update(x=21.9,y=11.1,w=.45,h=.4)
 if e['codigo']=='C07-G':e.update(x=20.65,y=9.5)
 if e['codigo']=='U07-B':e.update(x=.4,y=14.3)
 if e['codigo']=='U07-L':e.update(x=2.05,y=14.65,w=.45,h=.4)
 if e['codigo']=='U07-G':e.update(x=.85,y=12.95)
flow('F12','Acompanhante: permanece na espera','#61919D',[[19.7,-2],[19.7,2],[21,2]])
flow('F13','Manutenção periférica','#57646F',[[36,34],[36,30],[29.5,30],[29.5,27.5]])
flow('F14','Resíduos APS em carro fechado; janela operacional','#8B3537',[[4.1,14],[6.9,14],[6.9,29.7],[32,29.7],[32,33.5]])
flow('F15','Alta após liberação clínica; troca e espera','#387CA3',[[21.4,16],[25.2,16],[25.2,12.8],[18.1,12.8],[18.1,9.5],[18.1,6.2],[20,6.2],[20,3],[19.7,-3]])
for code in ['U20','C13']:
 r=R[code];equip(code+'-TQ',code,'Tanque DML',r['x']+r['w']-1,r['y']+.3,.65,.65,.85,'sink')
for code in ['U08','C12']:
 r=R[code];equip(code+'-DS',code,'Pia de despejo e lavatório separados',r['x']+.3,r['y']+r['h']-.9,1.2,.6,.85,'sink')
d.update(portas=doors,janelas=windows,equipamentos_geometria=eq,fluxos_geometria=flows)
for r in d['ambientes']:
 r['acessos']='; '.join(p['codigo']+' '+str(p['vao_livre'])+'m '+p['tipo'] for p in doors if r['codigo'] in [p['de'],p['para']])
 r['fluxos']='; '.join(f['codigo'] for f in flows if any(r['x']-.2<=x<=r['x']+r['w']+.2 and r['y']-.2<=y<=r['y']+r['h']+.2 for x,y in f['pontos'])) or 'Acesso por circulação; ver mapa e memorial'
 # equipamentos e infraestrutura ficam vinculados por código; não há potência inventada.
(OUT/'programa_geometria.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
for name,rows in [('PORTAS.csv',doors),('JANELAS.csv',windows),('EQUIPAMENTOS_INFRAESTRUTURA.csv',eq)]:
 with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
with (OUT/'PROGRAMA_MESTRE.csv').open('w',encoding='utf-8-sig',newline='') as f:
 cols=['codigo','nome','setor','funcao','quantidade','capacidade','referencia_area','area_proposta','dimensoes_livres','equipamentos','acessos','privacidade','criticidade','adjacencias','fluxos','utilidades','fonte','tipo'];w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');w.writeheader();w.writerows(d['ambientes'])
print(f'{len(doors)} portas/aberturas; {len(windows)} janelas; {len(eq)} equipamentos ou reservas; {len(flows)} rotas')
