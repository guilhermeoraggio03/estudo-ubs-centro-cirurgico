"""Pranchas funcionais e de pontos para o caderno V06."""
from collections import defaultdict
import json
from math import hypot
import textwrap
import unicodedata
from pathlib import Path
from reportlab.lib.pagesizes import A1,landscape
from reportlab.lib.units import mm

def fold(txt):
    return unicodedata.normalize('NFKD',str(txt)).encode('ascii','ignore').decode().lower()

def arrow(d,x,y,X,Y,color,width=1.6):
    d.line(x,y,X,Y,color,width)
    ln=hypot(X-x,Y-y)
    if ln:
        ux,uy=(X-x)/ln,(Y-y)/ln
        d.polygon([(X,Y),(X-8*ux+3*uy,Y-8*uy-3*ux),(X-8*ux-3*uy,Y-8*uy+3*ux)],color,color)

def emitir(env):
    Draft,frame,project,north_scale=(env[k] for k in ('Draft','frame','project','north_scale'))
    flows=env['flows']
    bycode={a['codigo']:a for a in flows}
    sheets=env['sheets']
    dados=env['j']
    source=env['args'].input.parent/'pontos.json'
    pts=json.loads(source.read_text(encoding='utf-8-sig'))
    if isinstance(pts,dict):pts=pts['pontos']
    assert pts and len(pts)==len({p['id'] for p in pts})
    def board(id,title):
        d=Draft(id,landscape(A1),title)
        frame(d,title)
        return d
    def save(d):
        d.close()
        sheets.append(d.name)
    def route_panel(d,xmin,ymin,xmax,ymax,ox,oy,scale,ids,header,notes):
        d.text(ox,oy+(ymax-ymin)*scale+23,header,16,'#143C4A')
        d.c.saveState()
        path=d.c.beginPath();path.rect(ox-1,oy-1,(xmax-xmin)*scale+2,(ymax-ymin)*scale+2)
        d.c.clipPath(path,stroke=0,fill=0)
        start=len(d.svg)
        xy=project(d,ox,oy,scale,xmin,ymin,clip=(xmin,ymin,xmax,ymax),labels=False,equipment=False)
        d.c.restoreState()
        cid='panel'+str(round(ox))
        d.svg.insert(start,f'<defs><clipPath id="{cid}"><rect x="{ox-1}" y="{d.H-oy-(ymax-ymin)*scale-1}" width="{(xmax-xmin)*scale+2}" height="{(ymax-ymin)*scale+2}"/></clipPath></defs><g clip-path="url(#{cid})">');d.svg.append('</g>')
        for f in [bycode[k] for k in ids]:
            for a,b in zip(f['pontos'],f['pontos'][1:]):
                x,y=xy(*a);X,Y=xy(*b)
                d.line(x,y,X,Y,f['cor'],2.8)
                if hypot(X-x,Y-y)>25:arrow(d,x,y,(x+X)/2,(y+Y)/2,f['cor'],2)
            x,y=xy(*f['pontos'][-1])
            d.rect(x-2,y-2,4,4,f['cor'],f['cor'])
        for a in dados['ambientes']:
            if a['codigo'] not in ('U01','U05','U12','U13','C01','C05','C09','C10','C11','CB','CE','CE5','CE9','CL'):continue
            x=a['x']+a['w']*.63;y=a['y']+a['h']*.67
            if xmin<x<xmax and ymin<y<ymax:d.text(*xy(x,y),a['codigo'],8,'#16384C',True)
        yy=oy-30
        for k in ids:
            f=bycode[k];d.line(ox,yy+3,ox+21,yy+3,f['cor'],3)
            d.text(ox+26,yy,f['codigo']+'  '+f['nome'],10)
            yy-=17
        for row in notes:
            for line in textwrap.wrap(row,58):
                d.text(ox,yy-11,line,11);yy-=16
    d=board('08_ITINERARIOS_APS','Paciente na atenção primária | A1 • 1:100')
    s=10*mm
    for i,(ids,header,notes) in enumerate([
        (['F01'],'Vacinação · chegada',['Porta pública → recepção U01 → circulação → vacinação U13.']),
        (['F16'],'Consulta · chegada',['Porta pública → escuta U12 → retorno à circulação → consultório U05.']),
        (['F17','F18'],'Saídas após o atendimento',['O retorno da consulta e da vacinação converge na circulação pública. As setas indicam o sentido da saída.'])]):
        route_panel(d,-3.2,-3.5,13.8,29.1,(38+i*260)*mm,153*mm,s,ids,header,notes)
    north_scale(d,38*mm,58*mm,s)
    save(d)
    d=board('09_ITINERARIOS_CIRURGICOS','Paciente cirúrgico | A1 • 1:100')
    for i,(ids,title,notes) in enumerate([
        (['F02'],'Admissão e preparo',['Entrada pública → registro → preparo do paciente → transferência à cirurgia.']),
        (['F03','F15'],'Recuperação e alta',['Da sala operatória à RPA. Após liberação, retorno assistido para troca e saída pela admissão.']),
        (['F08'],'Remoção assistida',['Da RPA ao embarque lateral leste. A equipe acompanha a transferência.'])]):
        route_panel(d,15.9,-3.1,37.2,29.1,(36+i*263)*mm,160*mm,s,ids,title,notes)
    north_scale(d,38*mm,58*mm,s)
    save(d)

    d=board('10_DIAGRAMA_FUNCIONAL','Diagrama funcional dos percursos | vínculos de operação')
    lanes=[
        ('Atenção primária','#147578',['Entrada APS','Recepção','Vacinação','Recepção','Saída']),
        ('Consulta','#785490',['Entrada APS','Acolhimento','Consultório','Recepção','Saída']),
        ('Paciente cirúrgico','#2457C5',['Admissão','Preparo','Antecâmara','Cirurgia','RPA']),
        ('Alta programada','#387CA3',['RPA','Liberação clínica','Troca','Admissão','Saída']),
        ('Intercorrência','#A53B64',['RPA','Transferência assistida','Circulação controlada','Embarque leste','Retaguarda externa']),
        ('Equipe cirúrgica','#996A16',['Acesso de equipe','Vestiário barreira','Circulação restrita','Escovação','Cirurgia']),
        ('Instrumental','#387457',['Uso na cirurgia','Transporte contido','Recepção / lavagem','Preparo / esterilização','Distribuição limpa'])]
    for idx,(title,color,seq) in enumerate(lanes):
        y=d.H-(84+64*idx)*mm
        d.text(32*mm,y+24*mm,title,15,color)
        w=126*mm;h=21*mm
        for i,label in enumerate(seq):
            x=(32+i*160)*mm
            d.rect(x,y,w,h,'#F4F7F6',color,.9)
            d.text(x+w/2,y+h/2-5,label,14,'#183948',True)
            if i!=4:arrow(d,x+w,y+h/2,x+157*mm,y+h/2,color)
    d.text(32*mm,58*mm,'As setas indicam a sequência operacional. As portas e os trajetos em planta aparecem nas pranchas de fluxos.',12)
    save(d)

    # Agrupar por pavilhão para ampliar o desenho e possibilitar correspondência unívoca com a tabela.
    grupos=defaultdict(list)
    for p in pts:
        gas=fold(p['tipo']).startswith('gas')
        elet=fold(p['tipo']).startswith('elet')
        if not (gas or elet):raise ValueError('Tipo de ponto desconhecido: '+str(p['tipo']))
        grupo='Gases' if gas else 'Elétrica'
        bloco='APS' if float(p['x'])<15.9 else 'CC'
        grupos[(grupo,bloco)].append(p)
    total=0
    for (grupo,bloco),items in sorted(grupos.items()):
        items.sort(key=lambda p:(p['ambiente'],p['id']))
        for pagina,inicio in enumerate(range(0,len(items),46),1):
            sel=items[inicio:inicio+46]
            name=('11_ELETRICA' if grupo=='Elétrica' else '12_GASES')+'_'+bloco+f'_{pagina:02d}'
            d=board(name,grupo+' • '+('Atenção primária' if bloco=='APS' else 'Cirurgia, CME e apoios')+f' | folha {pagina} • A1 • 1:75')
            xmin,xmax=(-3.2,13.81) if bloco=='APS' else (15.9,39)
            ymin,ymax=-.25,35.5
            scale=1000*mm/75
            xy=project(d,34*mm,60*mm,scale,xmin,ymin,clip=(xmin,ymin,xmax,ymax),equipment=False)
            px,py=420*mm,d.H-63*mm
            d.text(px,py,'Pontos e vínculos previstos',16,'#163B49')
            d.text(px,py-18,'O número localiza o ponto. A identificação acompanha o cadastro de instalações.',11)
            color='#176E73' if grupo=='Gases' else '#86551B'
            rows=[('Nº',0),('PONTO',15),('AMBIENTE',79),('VÍNCULO',111),('EQUIPAMENTO / FUNÇÃO',201)]
            for h,x in rows:d.text(px+x*mm,py-42,h,9,color)
            used=[]
            for i,p in enumerate(sel,1):
                x,y=xy(float(p['x']),float(p['y']))
                offsets=[(dx,dy) for r in (9,16,24,32,40,52) for dx,dy in ((r,r),(r,-r),(-r,r),(-r,-r),(r,0),(-r,0),(0,r),(0,-r))]
                lx,ly=next(((x+dx,y+dy) for dx,dy in offsets if all(hypot(x+dx-ax,y+dy-ay)>15 for ax,ay in used)),(x+53,y+53))
                used.append((lx,ly))
                d.rect(x-1.9,y-1.9,3.8,3.8,color,color,.5)
                d.line(x,y,lx,ly,color,.65)
                d.rect(lx-6,ly-5,12,11,'#FFFFFF',color,.6)
                d.text(lx,ly-2.5,str(i),8,color,True)
                yy=py-64-(i-1)*27
                for (h,xx),value in zip(rows,[i,p['id'],p['ambiente'],p.get('circuito') or p.get('gas') or '—',p.get('equipamento') or 'Reserva']):
                    size=9.0
                    for n,line in enumerate(textwrap.wrap(str(value),42 if xx==201 else 27)[:2]):
                        d.text(px+xx*mm,yy-n*10,line,size)
                d.line(px,yy-14,790*mm,yy-14,'#D3DCDB',.45)
            north_scale(d,35*mm,43*mm,scale)
            d.text(px,46*mm,'Posições e agrupamentos preliminares. Confirmar equipamentos, especificações e projeto especializado.',10,color)
            total+=len(sel);save(d)
    assert total==len(pts)

    # Relações de serviço e pontos de utilização em quatro exemplos representativos.
    circuitos=pts
    d=board('13_VINCULOS_INSTALACOES','Vínculos funcionais de instalações | reservas de projeto')
    def groups(example):
        cols=[('SERVIÇO EM ESTUDO',30),('VÍNCULO DO CADASTRO',224),('PONTO NO MODELO',419),('USO / EQUIPAMENTO',615)]
        for title,x in cols:d.text(x*mm,d.H-67*mm,title,11,'#56737A')
        for row,(label,p) in enumerate(example):
            yy=d.H-(112+56*row)*mm
            seq=[label,p['circuito'],p['id'],p['equipamento']]
            for i,(item,(_,xx)) in enumerate(zip(seq,cols)):
                x=xx*mm;w=163*mm;h=26*mm
                d.rect(x,yy,w,h,'#F4F7F6','#5D7D84',.8)
                lines=textwrap.wrap(str(item),45)
                for n,txt in enumerate(lines):
                    d.text(x+w/2,yy+13*mm+(len(lines)-1)*7-n*14,txt,12,'#143C4A',True)
                if i<3:arrow(d,x+w+2,yy+h/2,(cols[i+1][1]-2)*mm,yy+h/2,'#63868A')
    examples=[]
    for word,predicate in [('Alimentação geral',lambda p:p['id'].endswith('GER')),('Iluminação',lambda p:'ilumina' in fold(p.get('descricao','')+' '+p.get('equipamento',''))),('Equipamento cirúrgico',lambda p:p['tipo']=='eletrica' and p['ambiente']=='C10' and 'anest' in fold(p.get('equipamento',''))),('Oxigênio',lambda p:p['id'].endswith('O2')),('Ar medicinal',lambda p:p['id'].endswith('-AM')),('Vácuo clínico',lambda p:p['id'].endswith('VAC'))]:
        match=next((p for p in circuitos if predicate(p)),None)
        if match:examples.append((word,match))
    groups(examples)
    d.text(30*mm,101*mm,'A seta identifica a correspondência entre registros.',15)
    d.text(30*mm,88*mm,'O sufixo ? indica hipótese. A equipe clínica e as engenharias devem confirmar a classificação, os equipamentos e a origem de cada alimentação.',12)
    d.text(30*mm,76*mm,'A planilha de instalações reúne a lista integral. Pressões, proteções e dimensionamento dependem do projeto especializado.',12)
    save(d)

    d=board('14_ESCOVACAO_TRANSFERENCIA','Equipe, escovação e transferência | detalhe A1 • 1:50')
    xmin,ymin,xmax,ymax=23.75,13.4,35,31.15
    ox,oy=44*mm,100*mm
    scale=20*mm
    d.c.saveState()
    path=d.c.beginPath();path.rect(ox,oy,(xmax-xmin)*scale,(ymax-ymin)*scale)
    d.c.clipPath(path,stroke=0,fill=0)
    start=len(d.svg)
    xy=project(d,ox,oy,scale,xmin,ymin,clip=(xmin,ymin,xmax,ymax),labels=True,equipment=True)
    d.c.restoreState()
    d.svg.insert(start,f'<defs><clipPath id="esc"><rect x="{ox}" y="{d.H-oy-(ymax-ymin)*scale}" width="{(xmax-xmin)*scale}" height="{(ymax-ymin)*scale}"/></clipPath></defs><g clip-path="url(#esc)">');d.svg.append('</g>')
    sx=345*mm;sy=d.H-98*mm
    for head,style,ids in [('Paciente','#2457C5',['C05','C09','C10']),('Equipe','#996A16',['CB','CE','CL','CE5','CE9','C10']),('Instrumental usado','#A33D42',['C10','CT','M03'])]:
        d.text(sx,sy,head,17,style);sy-=27
        for id in ids:
            r=next(a for a in dados['ambientes'] if a['codigo']==id)
            d.text(sx+4*mm,sy,id+'   '+r['nome'],13)
            sy-=24
        sy-=31
    north_scale(d,44*mm,58*mm,scale)
    save(d)
