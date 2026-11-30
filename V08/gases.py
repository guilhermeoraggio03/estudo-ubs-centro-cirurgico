"""Compatibilização dos terminais e da reserva técnica da V07."""
import json
from pathlib import Path
from collections import Counter

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3, landscape
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

out=Path(__file__).resolve().parent
base=out.parent/'V07'
points=json.loads((base/'pontos.json').read_text(encoding='utf8'))
rdc='RDC 50/2002, Parte III, 7.3.3, 7.3.4 e quadro de postos em 7.4'
added=dict(id='PT-U14-M-O2',ambiente='U14',x=1.20,y=8.76,z=1.30,tipo='gas',tipo_fisico='Reserva de terminal de oxigênio medicinal em parede',circuito='GM-U14-O2?',equipamento='U14-M | maca de curativos',descricao='O2 junto à cabeceira da única maca de curativos',fonte=rdc+'; U14-M em dados.json V07',hipotese='A confirmar implantação centralizada, fonte, altura e posição com assistência e projetista.',suporte='Parede norte de U14, junto à cabeceira da maca')
points.append(added)
(out/'pontos.json').write_text(json.dumps(points,indent=1,ensure_ascii=False),encoding='utf8')
terms=[]
for p in points:
    if p['tipo']!='gas':continue
    sig=p['circuito'].rstrip('?').split('-')[-1]
    terms.append(dict(id=p['id'],ambiente=p['ambiente'],gas=sig,x_m=p['x'],y_m=p['y'],z_m=p['z'],local=p['suporte'],origem='Novo na V08' if p==added else 'Herdado da V07',estado='Terminal proposto, representado em planta e SKP',referencia=rdc))

def row(code,name,o,ar,v,loc,src,pend):
    return dict(ambiente=code,nome=name,O2=o,AM=ar,VAC=v,local=loc,fonte=src,validacao=pend)

summary=[
 row('C10','Sala cirúrgica 01',2,2,1,'Pendente sobre a anestesia; cota de estudo 2,35 m.',rdc+'; GASES MEDICINAIS B3:F3','N₂O (1 se disponível na unidade) e CO₂ (1 no exemplo do grupo): técnica anestésica e indicação pendentes.'),
 row('C11','RPA e posto de enfermagem',2,2,2,'Duas réguas atrás das cabeceiras a 1,30 m. Um de cada serviço em cada régua.',rdc+'; programa de duas posições','Confirmar equipamentos, altura útil e ergonomia de cada posto.'),
 row('U14','Curativos e procedimentos APS',1,0,0,'Parede norte junto à cabeceira; cota de estudo 1,30 m.',rdc+'; uma maca em U14','Hipótese de sistema central e equivalência à sala de curativos. Confirmar atividade e necessidade de AM, inclusive se houver atendimento imediato.'),
 row('U15','Medicação e coleta',0,0,0,'Duas poltronas. Sem terminal desenhado.','Planilha do grupo, GASES MEDICINAIS B12:E12, critérios por leito','Confirmar se as duas poltronas funcionam como leitos de medicação. Se equivalentes, o cenário do grupo prevê 1 O₂ e 2 AM.'),
 row('C05 / C08','Preparo de paciente / apoio à anestesia',0,0,0,'Troca/preparo e guarda de equipamento. Indução prevista em C10.','Programa V07; RDC 50, Parte III, 7.4','Se houver indução anestésica em outro recinto, rever a previsão de gases.'),
 row('M02 / M03','Preparo/esterilização e limpeza da CME',0,0,0,'Secagem de produtos, fora da contagem de terminais clínicos.','GASES MEDICINAIS E4; RDC 15/2012 arts. 53 e 69','Selecionar suprimento de secagem compatível (ar medicinal, gás inerte ou ar filtrado seco isento de óleo) e confrontar com o equipamento.'),
 row('T03','Reserva da central de gases',0,0,0,'Reserva externa de 10 m² e volumes esquemáticos T03-GAS.','Programa V07; RDC 50, Parte III, 7.3.3/7.3.4','Validar tecnologia, capacidade, reserva, implantação, descarga de vácuo e manutenção.')]
network=[dict(elemento=k,estado=st,representacao=rep,pendencia=pend) for k,st,rep,pend in [
 ('Postos de utilização','Representados','12 terminais propostos em 3 ambientes; identificação e posição no modelo, plantas e cadastro.','Confirmar uso, conexão, altura e alcance.'),
 ('Alimentação / central','Reserva volumétrica','T03 e grupo T03-GAS. Os vínculos GM identificam o serviço de destino.','Definir produção/armazenamento, fontes de reserva e energia do sistema de vácuo.'),
 ('Tubulações e distribuição','Pendente','Sem tubulação ou prumada dimensionada no modelo.','Projetar traçado, vazão, simultaneidade, pressões e materiais por serviço.'),
 ('Válvulas de setor','Pendente','Sem válvula de setor modelada ou posição aprovada.','Definir zonas, bloqueios acessíveis, identificação e manutenção.'),
 ('Alarmes clínicos e da central','Pendente','Sem painel ou sensor de alarme de gases localizado no estudo.','Projetar supervisão, indicação local/remota e condições de falha.'),
 ('CME / U15 / gases adicionais','Previsões condicionais','Constam na tabela de ambientes; excluídos do número de terminais desenhados.','Resolver usos clínicos e equipamentos antes do executivo.')]]
(out/'gases.json').write_text(json.dumps(dict(terminais=terms,resumo=summary,rede=network),ensure_ascii=False,indent=2),encoding='utf8')
assert Counter(t['gas'] for t in terms)=={'O2':5,'AM':4,'VAC':3}
dest=out/'base_instalacoes';dest.mkdir(exist_ok=True)
pdfmetrics.registerFont(TTFont('GasArial','C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('GasBold','C:/Windows/Fonts/arialbd.ttf'))
w,h=landscape(A3)
c=Canvas(str(dest/'12B_GASES_DETALHE.pdf'),pagesize=(w,h))
c.setTitle('Terminais por posto e escopo da rede | V08')
def text(x,y,t,size=12,bold=False,color='#183c3b'):
    c.setFont('GasBold' if bold else 'GasArial',size);c.setFillColor(HexColor(color));c.drawString(x,y,t)
def sym(x,y,g):
    color={'O2':'#166350','AM':'#905016','VAC':'#3c4685'}[g]
    c.setFillColor(HexColor(color))
    if g=='O2':c.circle(x,y,5,stroke=0,fill=1)
    elif g=='AM':
        path=c.beginPath();path.moveTo(x,y+6);path.lineTo(x-6,y-5);path.lineTo(x+6,y-5);path.close();c.drawPath(path,fill=1,stroke=0)
    else:c.rect(x-5,y-5,10,10,stroke=0,fill=1)
text(40,h-39,'INSTALAÇÕES HOSPITALARES   /   REVISÃO V08',12,True)
text(40,h-77,'Gases medicinais por posto de utilização',28,True)
text(40,h-105,'Detalhes em planta. Cotas em metros no referencial local dos pavilhões. Norte para cima. Posições propostas para compatibilização.')
for i,(g,label) in enumerate([('O2','O₂ · oxigênio medicinal'),('AM','AM · ar comprimido medicinal'),('VAC','VAC · vácuo clínico')]):
    sym(50+295*i,h-135,g);text(63+295*i,h-139,label)
sets=[('C10  ·  Pendente de anestesia', [q for q in terms if q['ambiente']=='C10']),
      ('C11  ·  Cabeceira RPA 1',[q for q in terms if 'C11-M1' in q['id']]),
      ('C11  ·  Cabeceira RPA 2',[q for q in terms if 'C11-M2' in q['id']]),
      ('U14  ·  Parede norte da sala de curativos',[q for q in terms if q['ambiente']=='U14'])]
for i,(title,items) in enumerate(sets):
    x=40+565*(i%2);y=h-185-220*(i//2)
    text(x,y,title,16,True)
    items.sort(key=lambda r:r['x_m'])
    c.setFillColor(HexColor('#e6eeeb'));c.roundRect(x,y-53,500,30,5,fill=1,stroke=0)
    for j,q in enumerate(items):
        xx=x+35+(q['x_m']-items[0]['x_m'])*680
        sym(xx,y-38,q['gas']);text(xx+9,y-42,str(j+1),10,True)
        sym(x+7,y-76-j*19,q['gas'])
        text(x+20,y-80-j*19,str(j+1)+'   '+q['id'],11)
        text(x+225,y-80-j*19,'X %.2f     Y %.2f     Z %.2f'%(q['x_m'],q['y_m'],q['z_m']),11)
text(40,192,'Alimentação, válvulas e alarmes',16,True)
for j,t in enumerate(['T03 reserva a área da central. Traçado de tubulação, válvulas de setor, alarmes e capacidade das fontes permanecem pendentes de projeto.',
  'U15 tem duas poltronas. Confirmar equivalência aos leitos do exemplo do grupo antes de adotar O₂ e AM. A CME requer definição do suprimento de secagem.',
  'N₂O e CO₂ em C10 dependem do programa clínico. Confirmar também o uso de AM em U14 e a forma de suprimento.',
  'Referências: RDC 50/2002, Parte III, itens 7.3.3, 7.3.4 e 7.4; RDC 15/2012, arts. 53 e 69; planilha do grupo, aba GASES MEDICINAIS.']):
    text(40,166-23*j,t,11)
text(40,40,'12B   /   V08     •     Estudo preliminar     •     5 O₂  +  4 AM  +  3 VAC  =  12 terminais representados',13,True)
c.save()
