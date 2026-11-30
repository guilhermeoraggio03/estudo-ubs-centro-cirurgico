"""Revisão funcional do pavilhão cirúrgico. Coordenadas locais em metros."""
from copy import deepcopy
from math import dist

def aplicar(d):
    salas={a['codigo']:a for a in d['ambientes']}
    portas={p['codigo']:p for p in d['portas']}
    objetos=d['equipamentos_geometria']
    def ret(code,x,y,w,h,nome=None):
        a=salas[code]
        dx,dy=x-a['x'],y-a['y']
        for e in objetos+d['infra_pontos']:
            if e['ambiente']==code:
                e['x']=round(e['x']+dx,3)
                e['y']=round(e['y']+dy,3)
        a.update(x=x,y=y,w=w,h=h,poligono=[[x,y],[round(x+w,3),y],[round(x+w,3),round(y+h,3)],[x,round(y+h,3)]],area_proposta=round(w*h,2),dimensoes_livres=f'{w:.2f} x {h:.2f} m')
        if nome:a.update(nome=nome,funcao=nome)
    def nova(code,ref,x,y,w,h,nome):
        a=deepcopy(salas[ref]);a.update(codigo=code,x=x,y=y,equipamentos='Conforme layout V05',fonte='Revisão acadêmica V05',capacidade='A validar')
        salas[code]=a;d['ambientes'].append(a);ret(code,x,y,w,h,nome)
    def vao(code,de,para,x,y,eixo,largura=1.4,tipo='slide',nota='Acesso controlado'):
        p=portas.get(code)
        if not p:
            p=deepcopy(portas['D49']);p['codigo']=code;portas[code]=p;d['portas'].append(p)
        p.update(de=de,para=para,x=x,y=y,eixo=eixo,vao_livre=largura,tipo=tipo,fechamento=nota)
    def tirar(*codes):
        d['portas'][:]=[p for p in d['portas'] if p['codigo'] not in codes]
    def mob(code,room,nome,x,y,w,h,alt,tipo='box'):
        e=deepcopy(next(i for i in objetos if i['codigo']=='C08-AN'))
        e.update(codigo=code,ambiente=room,nome=nome,x=x,y=y,w=w,h=h,altura=alt,tipo=tipo,fonte='Hipótese de mobiliário V05');objetos.append(e)
    # A sequência ocupa o extremo norte da ala leste.
    ret('C10',26.6,22.8,5.8,6)
    ret('C09',26.6,20.4,5.8,2.2,'Antecâmara de transferência e escovação')
    ret('C05',26.6,16.4,5.8,3.8)
    ret('C12',26.6,7.6,5.8,3.6)
    ret('C13',26.6,11.4,5.8,2)
    ret('C14',26.6,13.6,5.8,2.6)
    ret('C08',16.2,7.6,3.8,4)
    next(e for e in objetos if e['codigo']=='C08-AN').update(x=18.8,y=9.7)
    # Descanso e sanitário da equipe conservam o antigo perímetro em L.
    salas['C06'].update(nome='Apoio e descanso da equipe',funcao='Pausa da equipe após a barreira',capacidade='2 profissionais',equipamentos='Assentos, armário e banco')
    salas['C07'].update(nome='Sanitário da equipe',funcao='Sanitário no setor de apoio')
    ret('CR',24,7.6,2.4,15.6)
    nova('CB','C06',24,23.4,2.4,5.4,'Vestiário de barreira da equipe')
    salas['CB'].update(equipamentos='Banco de transposição e armários',utilidades='Iluminação e ventilação a compatibilizar')
    mob('CB-ARM','CB','Armários de troca',24.08,26.3,.45,1.9,1.7)
    mob('CB-BAN','CB','Banco de troca',24.08,24.2,.45,1,.45)
    # Galeria interna fechada para material estéril destinado à APS.
    for code,y in [('M02',23.4),('M03',26.2)]:
        ret(code,17.8,y,6,2.6)
    # Equipamentos passantes devem permanecer alinhados com seus processos.
    for code,x in [('M03-LAV',19.6),('M02-AUT',19.5),('M02-PRE',21.2)]:
        next(e for e in objetos if e['codigo']==code)['x']=x
    nova('ML','CR',16.2,23.4,1.4,5.4,'Galeria de distribuição limpa')
    # O apoio técnico tem porta para manutenção por passagem própria ao leste.
    # Divide a circulação em trecho sujo contínuo e acesso de manutenção independente
    # via porta CR, fora das horas de atendimento. Sem saída ao jardim.
    tirar('D52','D62','D42','D47','D49','D60','D51','D57')
    vao('D40','CR','C05',26.5,18.1,'v',1.6)
    vao('D41','C05','C09',28.3,20.3,'h',1.6)
    vao('D48','CR','C09',26.5,21.5,'v',1.4)
    vao('D49N','C09','C10',28.3,22.7,'h',1.6)
    vao('D53','C10','CS',32.5,26.8,'v',1.2)
    vao('D54','CS','C12',32.5,9.3,'v',1.2)
    vao('D55','CS','C13',32.5,12.4,'v',1)
    vao('D60N','CR','C14',26.5,15.3,'v',1.2)
    vao('D61','CB','EXTERIOR',25.2,28.9,'h',1.2)
    vao('D63','CB','CR',25.2,23.3,'h',1.2)
    vao('D64','CX','C08',18.1,11.7,'h',1.2)
    vao('D65','M01','ML',16.9,23.3,'h',1.1)
    vao('D66','ML','EXTERIOR',16.9,28.9,'h',1.1)
    # M02 needs controlled access from the staff side, separated from change space.
    vao('D67','M01','M02',22.7,23.3,'h',1.0,nota='Somente equipe CME conforme procedimento validado')
    vao('D45','CR','CP',25.2,7.5,'h',1.6,'slide','Transferência assistida sob controle de admissão')
    vao('D35','CP','EXTERIOR',34.7,6.2,'v',1.6,'double','Remoção assistida para embarque lateral')
    # HVAC é avaliado junto à antecâmara e acessado pela cobertura.
    d['infra_pontos'].append(dict(ambiente='C09',simbolo='AV',descricao='Reserva em forro para controle e leitura de diferencial de pressão. Acesso técnico pela cobertura.',x=31.8,y=21.7,fonte='Hipótese V05 sujeita a projeto HVAC'))
    d['infra_pontos'].append(dict(ambiente='C10',simbolo='VAC',descricao='Terminal de vácuo clínico. Rede independente da climatização.',x=31.9,y=24.1,fonte='Hipótese V05 sujeita a projeto de gases'))
    # Símbolo físico do controlador diferencial junto da porta, fora do vão.
    mob('C09-DP','C09','Indicador de diferencial de pressão',31.72,22.42,.32,.10,1.5)
    # Equipamento C09-ESC à direita da faixa de transferência.
    next(e for e in objetos if e['codigo']=='C05-L').update(x=26.8,y=19.45)
    next(e for e in objetos if e['codigo']=='C05-M').update(x=30.6,y=16.7)
    next(e for e in objetos if e['codigo']=='M01-BC').update(x=18.15,y=20.55)
    next(p for p in d['infra_pontos'] if p['ambiente']=='C06' and p['simbolo']=='N').update(x=23.55,y=11.3)
    next(e for e in objetos if e['codigo']=='C10-BOM').update(x=30.95,y=24.55)
    for code in ['M02-BC','M03-BC']:
        next(e for e in objetos if e['codigo']==code).update(x=17.95,w=.60,h=2.25)
    next(e for e in objetos if e['codigo']=='M03-BC').update(x=21.05,y=26.45,w=2.50,h=.60)
    # Evitar abertura da sala cirúrgica para trajeto geral, incluindo no retorno à RPA.
    paths={
    'F02':('Paciente e maca · preparo, antecâmara, cirurgia',[(19.7,-2),(19.7,3),(20,3),(20,6.2),(25.2,6.2),(25.2,18.1),(28.3,18.1),(28.3,23.7),(28.75,23.7),(28.75,25.4)]),
    'F03':('Cirurgia à RPA pela antecâmara',[(28.75,25.4),(28.3,25.4),(28.3,21.5),(25.2,21.5),(25.2,16),(21.4,16)]),
    'F04':('Equipe · acesso norte, troca e escovação',[(25.2,31),(25.2,23.3),(25.2,21.5),(28.3,21.5),(29.7,21.5),(28.3,21.5),(28.3,23.7)]),
    'F05':('Estéril da CME à cirurgia',[(23.2,21.8),(24.8,21.8),(24.8,21.5),(28.3,21.5),(28.3,23.8)]),
    'F06':('Instrumental usado contido à CME',[(32,26.8),(33.6,26.8),(33.6,30.1),(19,30.1),(19,27.5)]),
    'F07':('Resíduos contidos ao abrigo',[(32,9.3),(33.6,9.3),(33.6,30.6),(32,30.6),(32,33)]),
    'F08':('Remoção assistida RPA ao embarque leste',[(21.4,16),(25.2,16),(25.2,6.2),(36.8,6.2)]),
    'F11':('Distribuição estéril para APS pelo norte',[(16.9,22.1),(16.9,30.8),(1.6,30.8),(1.6,27.5)]),
    'F13':('Manutenção técnica em janela controlada',[(36.5,6.2),(25.2,6.2),(25.2,15.3),(30,15.3)]),
    'F15':('Alta pela troca e recepção',[(21.4,16),(25.2,16),(25.2,18.1),(28.3,18.1),(25.2,18.1),(25.2,6.2),(20,6.2),(20,3),(19.7,3),(19.7,-2)])}
    for f in d['fluxos_geometria']:
        if f['codigo'] in paths:
            nome,pts=paths[f['codigo']]
            f.update(nome=nome,pontos=[list(p) for p in pts],comprimento_eixo_m=round(sum(dist(a,b) for a,b in zip(pts,pts[1:])),2))
    for a in salas.values():
        if a['codigo'][0] in 'CM':
            a['acessos']=', '.join(p['codigo'] for p in d['portas'] if a['codigo'] in (p['de'],p['para']))
            a['adjacencias']=', '.join(p['para'] if p['de']==a['codigo'] else p['de'] for p in d['portas'] if a['codigo'] in (p['de'],p['para']))
    return d
