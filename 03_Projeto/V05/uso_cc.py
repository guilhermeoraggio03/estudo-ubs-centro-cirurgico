"""Complementos funcionais do centro cirúrgico e da CME, após a revisão de fluxos."""
def aplicar(d):
    objetos=d['equipamentos_geometria']
    idx={e['codigo']:e for e in objetos}
    salas={r['codigo']:r for r in d['ambientes']}
    def loc(codigo, x,y,angulo=0):
        idx[codigo].update(x=x,y=y,angulo_graus=angulo)
    def novo(sala,id,nome,tipo,x,y,w,h,z,angulo=0,**campos):
        e=dict(codigo=sala+'-'+id,ambiente=sala,nome=nome,tipo=tipo,x=x,y=y,w=w,h=h,
               altura=z,angulo_graus=angulo,fonte='Revisão de uso V05. Dimensões de estudo.',**campos)
        objetos.append(e)
    # A referência local dos modelos sanitários tem a caixa/torneira no lado +Y.
    loc('C03-B',29.48,.22,180)
    loc('C03-L',31.15,.22,180)
    loc('C07-B',20.42,10.93)
    loc('C07-L',21.84,11.18)
    for sala,x,y in [('C03',29.23,.27),('C07',20.23,10.80)]:
        novo(sala,'BL','Barra de apoio lateral','grabbar',x,y,.055,.76,.77)
    novo('C03','BT','Barra de apoio de fundo','grabbar',29.94,.23,.75,.055,.77)
    novo('C07','BT','Barra de apoio de fundo','grabbar',20.92,11.52,.74,.055,.77)
    # Lavatórios de mãos na parede de fundo, com aproximação pelo interior da sala.
    loc('C02-L',24.25,4.29)
    loc('C05-L',26.86,19.69)
    loc('C11-L',16.55,19.68)
    loc('C09-ESC',29.5,21.98)
    loc('C12-DS',26.85,10.57)
    loc('C13-TQ',30.9,11.42,180)
    novo('C02','BI','Biombo de privacidade','screen',27.24,3.22,1.55,.11,1.70)
    novo('C06','AS','Assento de descanso','chair',23.05,10.45,.48,.48,.85,180)
    novo('C08','AR','Armário de apoio à anestesia','cabinet',16.45,11.12,1.15,.46,1.62)
    novo('C11','AP','Cadeira do posto de enfermagem','chair',22.04,19.44,.46,.46,.85)
    novo('C12','LM','Lavatório de mãos','sink',30.72,7.62,.56,.46,.85,180)
    novo('C12','CR','Carro fechado para material usado','cart',30.85,10.44,.82,.62,1.02)
    novo('C13','CL','Carro de limpeza','cart',29.70,12.59,.68,.58,.98)
    novo('C14','QN','Reserva dos quadros normal e emergência','cabinet',27.1,13.65,1.5,.5,1.65,180)
    novo('C14','IT','Reserva de sistema IT médico','cabinet',30.55,15.62,1.35,.5,1.65)
    novo('M03','LP','Cuba para lavagem de instrumental','sink',21.1,28.11,1.35,.67,.90)
    novo('M03','LM','Lavatório exclusivo para mãos','sink',23.02,28.30,.55,.48,.85)
    novo('M03','CR','Carro de transporte fechado','cart',22.14,27.21,.64,.62,.96)
    novo('M02','SEL','Posto de selagem e embalagem','box',18.7,25.34,.72,.5,.90)
    # Não confundir os acessórios de parede com obstáculos apoiados no piso.
    for g in objetos:
        if g['tipo']=='grabbar':
            g['cota_base']=.72
    for c in ('C03','C07'):
        salas[c]['equipamentos']='Bacia, lavatório suspenso, barras de apoio e giro reservado'
    for c in ('C02','C05','C06','C08','C09','C10','C11','C12','C13','C14','M01','M02','M03','CB'):
        salas[c]['equipamentos']=', '.join(e['nome'] for e in objetos if e['ambiente']==c and e['tipo'] not in ('turn','focus'))+(', foco cirúrgico' if c=='C10' else '')
    return d
