"""Compila um mapa autocontido para consultar e percorrer os eixos em planta."""
import json
from pathlib import Path
from shapely.geometry import Polygon

out=Path(__file__).resolve().parent
def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

arch=read(out/'dados.json') if (out/'dados.json').exists() else read(out.parent/'V06/dados.json')
rooms=[]
for a in arch['ambientes']:
    p=Polygon(a['poligono']).representative_point()
    rooms.append(dict(id=a['codigo'],name=a['nome'],sector=a['setor'],poly=a['poligono'],label=[p.x,p.y]))
data=dict(rooms=rooms,doors=read(out/'GRAFO_ARESTAS.json'),openings=arch['portas'],
          routes=read(out/'fluxos.json'),walks=read(out/'itinerarios.json'),
          conflicts=read(out/'CONFLITOS_FLUXOS_V08.geojson')['features'],
          walls=[[a[k] for k in ('x','y','w','h')] for a in arch['paredes_blocos'] if a['z']<0.81 and a['altura']+a['z']>0.81],
          equipment=[[a[k] for k in ('x','y','w','h')] for a in arch['equipamentos_geometria'] if a['tipo'] not in ('focus','subspace','turn')])
template=(out/'mapa.template.html').read_text(encoding='utf8')
(out/'MAPA_DOS_FLUXOS.html').write_text(template.replace('/*DADOS*/null',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')),encoding='utf8')
