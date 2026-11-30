"""Croquis do bloco, revisão V06. Coordenadas em metros no referencial V05."""
from copy import deepcopy
from math import dist

def aplicar(d):
    salas={r['codigo']:r for r in d['ambientes']}
    portas={r['codigo']:r for r in d['portas']}
    mob={r['codigo']:r for r in d['equipamentos_geometria']}
    def sala(c,n,ref,x,y,w,h):
        if c not in salas:
            salas[c]=deepcopy(salas[ref]); d['ambientes'].append(salas[c])
        r=salas[c]
        r.update(codigo=c,nome=n,funcao=n,x=x,y=y,w=w,h=h,area_proposta=round(w*h,2),
                 poligono=[[x,y],[round(x+w,2),y],[round(x+w,2),round(y+h,2)],[x,round(y+h,2)]],
                 dimensoes_livres=f'{w:.2f} x {h:.2f} m',fonte='Croquis do grupo e desenvolvimento V06')
        if c!=ref:
            r.update(equipamentos='Faixa livre',utilidades='Iluminação e ventilação a compatibilizar',capacidade='Uso controlado')
        return r
    def porta(c,de,para,eixo,x,y,larg,nota):
        p=portas.get(c)
        if p is None:
            p=deepcopy(portas['D40']);d['portas'].append(p);portas[c]=p
        p.update(codigo=c,de=de,para=para,eixo=eixo,x=x,y=y,vao_livre=larg,tipo='slide',fechamento=nota)
    def mover(c,x,y,**kw):
        mob[c].update(x=x,y=y,**kw)
    sala('C05','Preparo do paciente','C05',26.6,16.4,3.15,3.8)
    sala('C09','Antecâmara do paciente','C09',26.6,20.4,3.15,2.2)
    sala('CE5','Preparo da equipe','C05',29.95,16.4,2.45,3.8)
    sala('CE9','Escovação da equipe','C09',29.95,20.4,2.45,2.2)
    sala('CE','Ligação interna da equipe','CR',26.6,13.6,5.8,2.6)
    sala('CL','Vestíbulo lateral da equipe','CR',32.6,13.6,2,6.6)
    sala('CS','Circulação de serviço sul','CS',32.6,7.6,2,5.8)
    sala('C14','Apoio técnico independente','C14',32.6,20.4,2,8.4)
    sala('CT','Transferência de material usado','C12',26.6,29.0,3.2,2.0).update(equipamentos='Posição para carro fechado',utilidades='Higienização, controle de acesso e ventilação a validar')
    # A parede comum entre a sala cirúrgica e CT ocupa a faixa y=28,8..29,0.
    d['envelopes'].append([26.4,29,3.6,2.2])
    d['portas'].remove(portas.pop('D53'))
    porta('D40','CR','C05','v',26.5,18.1,1.6,'Transferência assistida')
    porta('D41','C05','C09','h',28.12,20.3,1.6,'Porta do paciente')
    porta('D49N','C09','C10','h',28.12,22.7,1.6,'Porta do paciente')
    porta('D48','CR','C09','v',26.5,21.45,1.4,'Retorno assistido à RPA')
    porta('D70','CE5','CE9','h',31.35,20.3,1.15,'Passagem de equipe')
    porta('D71','CE9','C10','h',31.35,22.7,1.15,'Entrada de equipe escovada')
    porta('D72','CL','CE5','v',32.5,17.9,1.15,'Entrada lateral da equipe')
    porta('D60N','CR','CE','v',26.5,15,1.2,'Ligação restrita da equipe')
    porta('D73','CE','CL','v',32.5,15,1.2,'Entrada no vestíbulo lateral')
    porta('D59','CS','EXTERIOR','v',34.7,10,1.4,'Saída de serviço para transporte contido')
    porta('D74','C14','EXTERIOR','h',33.6,28.9,1.2,'Manutenção pelo pátio técnico')
    porta('D75','C10','CT','h',28.12,28.9,1.25,'Transferência de carga contida para câmara fechada')
    porta('D76','CT','EXTERIOR','v',26.5,30,1.25,'Coleta controlada no pátio de serviço')
    mover('C05-M',28.86,16.65)
    mover('C05-M01',27.02,16.43)
    mover('C09-DP',29.30,22.42)
    # Duas posições individuais na parede leste. A rotação de peças quadradas
    # conserva a mesma projeção física após a modelagem de torneiras no SketchUp.
    mover('C09-ESC',31.83,20.69,ambiente='CE9',codigo='CE9-L1',nome='Cuba de escovação 1',w=.55,h=.55,angulo_graus=-90)
    cuba=deepcopy(mob['C09-ESC']);cuba.update(codigo='CE9-L2',nome='Cuba de escovação 2',y=21.72)
    d['equipamentos_geometria'].append(cuba)
    mover('C10-MON',31.75,24.22)
    mover('C14-QN',32.78,20.48)
    mover('C14-IT',32.78,27.82)
    apoio=deepcopy(mob['C05-M01']);apoio.update(codigo='CE5-AR',id='CE5-AR',ambiente='CE5',nome='Armário de paramentação',x=30.03,y=16.48)
    d['equipamentos_geometria'].append(apoio)
    arm=deepcopy(mob['C12-CR']);arm.update(codigo='CT-CR',ambiente='CT',nome='Carro fechado em coleta',x=28.68,y=30.25)
    d['equipamentos_geometria'].append(arm)
    for p in d['infra_pontos']:
        if p['ambiente']=='C14':
            p.update(x=32.8+(p['x']-26.6)*.24,y=20.9+(p['y']-13.6)*2)
        if p['ambiente']=='C09' and p['x']>=29.75:
            p.update(ambiente='CE9')
    for c,s,x,y in [('CE5','N',30.3,16.55),('CE9','H',32.32,21.6),('CT','N',26.78,29.22)]:
        d['infra_pontos'].append(dict(ambiente=c,simbolo=s,x=x,y=y,descricao='Reserva de estudo '+s,fonte='Revisão V06'))
    paths={
    'F02':('Paciente pela faixa oeste',[(19.7,-2),(19.7,3),(20,3),(20,6.2),(25.2,6.2),(25.2,18.1),(28.12,18.1),(28.12,23.7),(28.38,23.7),(28.38,25.4)]),
    'F03':('Retorno da maca à RPA',[(28.38,25.4),(28.12,25.4),(28.12,21.45),(25.2,21.45),(25.2,16),(21.4,16)]),
    'F04':('Equipe pelo vestíbulo lateral e escovação',[(25.2,31),(25.2,15),(33.55,15),(33.55,17.9),(31.35,17.9),(31.35,21.45),(31.52,21.45),(31.35,21.45),(31.35,23.9)]),
    'F05':('Entrega estéril pela transferência controlada',[(23.2,21.8),(24.8,21.8),(24.8,21.45),(28.12,21.45),(28.12,23.8)]),
    'F06':('Instrumental usado da câmara norte à CME',[(28.5,26.9),(28.12,26.9),(28.12,30),(19,30),(19,27.5)]),
    'F07':('Resíduos do expurgo ao abrigo',[(32,9.3),(33.6,9.3),(33.6,10),(35.15,10),(35.15,31.48),(32,31.48),(32,33)]),
    'F14':('Resíduos APS por pátio norte em janela de coleta',[(4.1,14),(6.9,14),(6.9,36.1),(35.2,36.1),(35.2,30.75),(32,30.75),(32,33.5)]),
    'F13':('Manutenção externa independente',[(36,30.4),(33.6,30.4),(33.6,27)])}
    # Acesso técnico termina em frente aos armários, sem atravessá-los.
    paths['F13']=(paths['F13'][0],[(36,30.4),(33.6,30.4),(33.6,28.52),(34.38,28.52),(34.38,26.9)])
    for f in d['fluxos_geometria']:
        if f['codigo'] in paths:
            label,pts=paths[f['codigo']]
            f.update(nome=label,pontos=[list(v) for v in pts],comprimento_eixo_m=round(sum(dist(a,b) for a,b in zip(pts,pts[1:])),2))
    for r in salas.values():
        if r['codigo'][0] in 'CM':
            acesso=[p for p in d['portas'] if r['codigo'] in (p['de'],p['para'])]
            r.update(acessos=', '.join(p['codigo'] for p in acesso),
                     adjacencias=', '.join(p['para'] if p['de']==r['codigo'] else p['de'] for p in acesso),
                     equipamentos=', '.join(e['nome'] for e in d['equipamentos_geometria'] if e['ambiente']==r['codigo']) or 'Faixa livre')
    return d
