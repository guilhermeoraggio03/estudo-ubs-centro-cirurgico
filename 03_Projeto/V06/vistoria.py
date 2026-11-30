from pathlib import Path
import csv
import json
import math
from shapely.geometry import Polygon, box, Point, LineString

def arcos_portas(d):
    areas = {}
    for p in d['portas']:
        if p['tipo'] not in ('swing','double') or not p['lado']:
            continue
        w=p['vao_livre']
        folhas = 2 if p['tipo']=='double' else 1
        partes=[]
        for i in range(folhas):
            eixo_v=p['eixo']=='v'
            x,y=p['x'],p['y']
            hx=x if eixo_v else x-w/2+i*w
            hy=y-w/2+i*w if eixo_v else y
            vertices=[(hx,hy)]
            for k in range(49):
                arco=math.pi*k/96
                a=w/folhas*(1-2*i)*math.cos(arco)
                b=w/folhas*p['lado']*math.sin(arco)
                vertices.append((hx+(b if eixo_v else a),hy+(a if eixo_v else b)))
            partes.append(Polygon(vertices))
        areas[p['codigo']]=partes
    return areas

def vistoria(d, arquivo):
    arcos=arcos_portas(d)
    campos = ['ambiente','nome','area_calculada_m2','area_informada_m2','portas','itens_contados','itens_direcionais','frentes_em_planta','rotas_que_atravessam_o_recinto','projecoes_fora_do_recinto','pares_com_projecao_comum','teste_frontal_loucas_60cm','colisoes_com_abertura_das_folhas','ressalvas']
    with arquivo.open('w', encoding='utf-8-sig', newline='') as fp:
        writer=csv.writer(fp, delimiter=';')
        writer.writerow(campos)
        for sala in d['ambientes']:
            codigo=sala['codigo']
            poly=Polygon(sala['poligono'])
            itens=[e for e in d['equipamentos_geometria'] if e['ambiente']==codigo]
            solids={e['codigo']:box(e['x'],e['y'],e['x']+e['w'],e['y']+e['h']) for e in itens if e['tipo'] not in ('turn','focus','subspace')}
            fora=[cod for cod,b in solids.items() if b.difference(poly).area>.01]
            comum=[]
            for i,(cod,b) in enumerate(solids.items()):
                for cod2,b2 in list(solids.items())[i+1:]:
                    if b.intersection(b2).area>.012:comum.append(cod+' / '+cod2)
            frentes=[]
            loucas=[]
            for e in itens:
                if e['tipo'] not in ('chair','toilet','sink') and not any(w in e['nome'].casefold() for w in ('bancada','balcão','mesa de trabalho')):continue
                ang=e.get('angulo_graus') or 0
                rumo=('S','SE','L','NE','N','NO','O','SO')[round(ang/45)%8]
                frentes.append(f"{e['codigo']} {rumo}")
                if e['tipo'] not in ('toilet','sink'):continue
                rad=math.radians(ang)
                dx,dy=math.sin(rad),-math.cos(rad)
                cx,cy=solids[e['codigo']].centroid.coords[0]
                dist=(abs(dx)*e['w']+abs(dy)*e['h'])/2
                ox,oy=cx+dist*dx,cy+dist*dy
                faixa=Polygon([(ox+dx*a+dy*b,oy+dy*a-dx*b) for a,b in [(0,-.18),(.6,-.18),(.6,.18),(0,.18)]])
                obs=[id2 for id2,b in solids.items() if id2!=e['codigo'] and b.intersection(faixa).area>.005]
                if faixa.difference(poly).area>.005:obs.append('limite do ambiente')
                loucas.append(e['codigo']+' '+(', '.join(obs) if obs else 'livre'))
            portas=[p['codigo'] for p in d['portas'] if codigo in (p['de'],p['para'])]
            fluxos=[f['codigo'] for f in d['fluxos_geometria'] if LineString(f['pontos']).intersection(poly).length>.1]
            choques=[cod+' / '+p for cod,b in solids.items() for p in portas if any(b.intersection(q).area>.008 for q in arcos.get(p,[]))]
            notas=['Recebimento, operação e acessibilidade requerem conferência profissional.']
            if comum:notas.append('Rever pares em projeção por altura e uso.')
            if fora:notas.append('Verificar passantes e vínculos nas divisórias.')
            if not portas:notas.append('Conferir acesso físico.')
            writer.writerow([codigo,sala['nome'],round(poly.area,2),sala['area_proposta'],' '.join(portas),len(itens),len(frentes),' | '.join(frentes),' '.join(fluxos),' | '.join(fora),' | '.join(comum),' | '.join(loucas),' | '.join(choques),' '.join(notas)])

if __name__=='__main__':
    local=Path(__file__).resolve().parent
    vistoria(json.loads((local/'dados.json').read_text(encoding='utf8')),local/'VISTORIA_AMBIENTES_V06.csv')
