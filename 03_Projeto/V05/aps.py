"""Reorganização dos ambientes da APS. Coordenadas locais em metros."""
from copy import deepcopy


def aplicar(d):
    salas = {r['codigo']: r for r in d['ambientes']}
    antes = deepcopy(salas)
    troca = {'U05':'U14','U14':'U05','U06':'U15','U15':'U06','U12':'U13','U13':'U12'}
    fonte = 'Revisão V05 do grupo, 18/11/2026. Geometria de estudo.'
    for codigo, destino in troca.items():
        for campo in ('x','y','w','h','poligono','area_proposta','dimensoes_livres'):
            salas[codigo][campo] = deepcopy(antes[destino][campo])
    for grupo in ('equipamentos_geometria','infra_pontos'):
        for e in d[grupo]:
            codigo = e['ambiente']
            if codigo not in troca:
                continue
            a, b = antes[codigo], salas[codigo]
            dx = e['x'] - a['x']
            if a['x'] != b['x']:
                dx = b['w'] - dx - e.get('w',0)
                if e.get('olhar') in ('+X','-X'):
                    e['olhar'] = {'+X':'-X','-X':'+X'}[e['olhar']]
                    e['angulo_graus'] = -e['angulo_graus']
            e['x'] = round(b['x']+dx,3)
            e['y'] = round(b['y'] + min(e['y'] - a['y'], b['h']-e.get('h',0)-0.05),3)
    def renomear(codigo,nome,**kwargs):
        salas[codigo].update(nome=nome,funcao=nome,fonte=fonte,**kwargs)
    for codigo, nome in [('U05','Consultório clínico 1'),('U06','Consultório clínico 2'),('U10','Consultório clínico 3')]:
        renomear(codigo,nome,**{k:antes['U05'][k] for k in ('capacidade','equipamentos','utilidades')})
    renomear('U07','Guarda de insumos de medicação',capacidade='Acesso da equipe',equipamentos='Estantes fechadas',utilidades='Iluminação e elétrica normal',privacidade='equipe',fluxos='Acesso interno pela sala U15')
    renomear('T01','Apoio de manutenção APS',capacidade='Equipe de manutenção',equipamentos='Armário de ferramentas',utilidades='Elétrica normal e iluminação',referencia_area='Reaproveitamento de abrigo existente no estudo')
    d['equipamentos_geometria'] = [e for e in d['equipamentos_geometria'] if e['ambiente'] not in ('U07','U10','T01')]
    for e in list(d['equipamentos_geometria']):
        if e['ambiente']=='U05':
            novo = deepcopy(e)
            local= salas['U05']
            novo.update(ambiente='U10',codigo=e['codigo'].replace('U05','U10'),fonte=fonte,
                        x=round(salas['U10']['x']+local['w']-(e['x']-local['x'])-e['w'],3),
                        y=round(salas['U10']['y']+e['y']-local['y'],3))
            if 'id' in novo: novo['id']=novo['codigo']
            d['equipamentos_geometria'].append(novo)
    def movel(sala,codigo,nome,x,y,w,h,z,tipo):
        d['equipamentos_geometria'].append(dict(ambiente=sala,codigo=sala+'-'+codigo,nome=nome,x=x,y=y,w=w,h=h,altura=z,tipo=tipo,fonte=fonte))
    movel('U07','EST','Armário de insumos',0.35,14.55,1.95,0.50,1.8,'cabinet')
    movel('T01','ARM','Armário de ferramentas',-2.45,21.45,1.75,0.55,1.8,'cabinet')
    movel('U13','LV','Lavatório de mãos',12.7,8.0,0.60,0.52,0.85,'sink')
    movel('U13','MES','Mesa de vacinação',10.15,7.35,1.2,0.6,0.74,'box')
    movel('U13','(P)','Cadeira de vacinação',10.5,8.03,0.5,0.55,0.85,'chair')
    movel('U13','(E)','Cadeira profissional',10.5,6.73,0.45,0.45,0.85,'chair')
    d['infra_pontos']=[p for p in d['infra_pontos'] if not (p['ambiente'] in ('U07','T01') and p['simbolo']!='N' or p['ambiente']=='U10' and p['simbolo'] not in ('N','H'))]
    for porta in d['portas']:
        for campo in ('de','para'):
            porta[campo]=troca.get(porta[campo],porta[campo])
        if porta['codigo']=='D20': porta['y']=6.95
        if porta['codigo'] in ('D10','D21'): porta['tipo']='slide'
        if porta['codigo']=='D17': porta['fechamento']='Acesso reservado à equipe da medicação'
    for janela in d['janelas']:
        cod=janela['codigo'][2:]
        if cod in troca: janela['codigo']='J-'+troca[cod]
    for cod in [*troca,'U07','U10','T01']:
        salas[cod]['acessos']=', '.join(p['codigo'] for p in d['portas'] if cod in (p['de'],p['para']))
    # A porta de vacinação é a primeira à direita; escuta dispõe de recinto próprio.
    f=next(f for f in d['fluxos_geometria'] if f['codigo']=='F01')
    f.update(nome='Vacinação APS pela recepção',pontos=[[6.9,-3],[6.9,6.95],[9.0,6.95]],comprimento_eixo_m=12.05)
    salas['U13']['fluxos']='F01'
    salas['U12']['fluxos']='Recepção, circulação e acolhimento em sala fechada'
    return d

