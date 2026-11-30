"""Reutiliza a triangulação do projeto com a abertura e a verga de D77."""
from pathlib import Path
import json, hashlib
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles, orient_polygons
out=Path(__file__).resolve().parent
SOURCE=out/'dados.json'
walls=json.loads(SOURCE.read_text(encoding='utf8'))['paredes_blocos']
original=(out.parent/'SAIDA_3D_FINAL_2026-11-16/scripts/preparar_malha.py').read_text(encoding='utf8')
exec(original[original.index('levels='):original.index("(OUT/'malha_paredes.json')")])
base=json.loads((out.parent/'V06/malha.json').read_text(encoding='utf8'))
for chave,m in [('completa',full),('corte',plan)]:
    delta=base[chave]['volume_m3']-m['volume_m3']
    assert abs(delta-1.20*.20*(2.10 if chave=='completa' else 1.10))<.00001,(chave,delta)
(out/'malha.json').write_text(json.dumps(dict(completa=full,corte=plan),separators=(',',':')),encoding='utf8')
