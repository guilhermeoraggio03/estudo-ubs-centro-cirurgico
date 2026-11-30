"""Recorta apenas a interface das capturas reais; não altera o modelo fotografado."""
from pathlib import Path
from PIL import Image
import json,hashlib
OUT=Path(__file__).resolve().parents[1]
mapping={
 '08_EXTERIOR_MODELO_ABERTO':'08_3D_EXTERIOR_GERAL',
 '09_FACHADAS_MODELO_ABERTO':'09_3D_FACHADAS_ACESSOS',
 '10_SERVICO_MODELO_ABERTO':'10_3D_SERVICO_CME_TECNICAS',
 '11_INTERIOR_GERAL_MODELO_ABERTO':'11_3D_INTERIOR_SEM_COBERTURA',
 '12_CC_RPA_CME_MODELO_ABERTO':'12_3D_CIRURGIA_RPA_CME',
 '13_CIRURGIA_CORTE_MODELO_ABERTO':'13_3D_CIRURGIA_CORTE_110',
 '14_RPA_CORTE_MODELO_ABERTO':'14_3D_RPA_CORTE_110',
 '15_CME_CORTE_MODELO_ABERTO':'15_3D_CME_CORTE_110',
}
report=[]
for source,target in mapping.items():
 p=OUT/'capturas'/f'{source}.png';q=OUT/'vistas_3d'/f'{target}.png'
 im=Image.open(p);im.load();assert im.width==1906 and 1070<=im.height<=1076,im.size
 rect=(2,151,1618,1044) if source.startswith(('08','09','10','11')) else (2,115,1618,1044)
 result=im.crop(rect);result.save(q)
 report.append(dict(cena=target,captura=p.name,arquivo=q.name,metodo='Captura real do SketchUp2017 reaberto; recorte apenas da interface',retangulo_pixels=rect,dimensoes=result.size,sha256_captura=hashlib.sha256(p.read_bytes()).hexdigest(),sha256_vista=hashlib.sha256(q.read_bytes()).hexdigest()))
(OUT/'PROCEDENCIA_VISTAS_3D.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(f'{len(report)} capturas reais recortadas; geometria não retocada.')
