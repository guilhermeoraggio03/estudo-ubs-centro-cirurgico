from pathlib import Path
import json,hashlib,csv,zipfile,shutil
import fitz,openpyxl,ezdxf
from PIL import Image,ImageStat
OUT=Path(__file__).resolve().parents[1]
OLD=OUT.parent/'SAIDA_ESTUDO_UBS_CC'
HIST=OUT/'auditoria'/'historico_corrigido';HIST.mkdir(parents=True,exist_ok=True)
# Preservar os rastros de desenvolvimento fora do pacote de entrega final.
for p in [OUT/'ERRO_3D.txt',OUT/'EXPORTACOES_3D.json',OUT/'EXPORTACAO_ULTIMA.json',OUT/'capturas'/'13_SALA_CIRURGICA_MODELO_ABERTO.png',*(OUT/'vistas_3d').glob('0[12]_*.png'),*(OUT/'modelo').glob('*.skb')]:
 if p.exists():shutil.move(str(p),str(HIST/p.name))
refs=OUT/'auditoria'/'fontes_e_decisoes';refs.mkdir(parents=True,exist_ok=True)
for name in ['LEITURA_AULAS.md','LEITURA_PROGRAMA_FONTES.md','NORMAS_VERIFICADAS.md','inventario_arquivos.csv','inventario_zip.csv','inventario_sha256.json','PRESERVACAO_E_FERRAMENTAS.md','REVISAO_INDEPENDENTE.md','REVISAO_3D_ARQUITETURA.md','REVISAO_3D_TECNICA.md','REVISAO_3D_EQUIPAMENTOS.md']:
 shutil.copy2(OLD/'auditoria'/name,refs/name)
for name in ['DECISAO_DE_ESCOPO.md','MEMORIAL.md','SINTESE_E_MEMORIAL.pdf']:
 shutil.copy2(OLD/name,refs/name)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
original=OLD/'modelo'/'UBS_CC_HA1_SketchUp2017.skp'
assert sha(original)=='ae9471e96122f9862b34b70bbcbee148685ff918f0dcad9e8b3323e73e77c2f4','Original alterado!'
inventory=json.loads((OLD/'auditoria'/'inventario_sha256.json').read_text(encoding='utf-8'))
preserved=[]
for x in inventory['arquivos']:
 p=OUT.parent/x['arquivo']
 assert p.exists() and sha(p)==x['sha256'],f"Fonte alterada ou ausente: {x['arquivo']}"
 preserved.append(x['arquivo'])
report=json.loads((OUT/'VALIDACAO_3D_REABERTO.json').read_text(encoding='utf-8'))
model=OUT/'modelo'/'UNIDADE_SAUDE_HA1_3D_FINAL_2017.skp'
assert model.stat().st_size==report['bytes'] and report['reabertura_apos_retirada_soleiras']
assert report['contagens']==dict(Ambiente=46,Porta=56,Janela=19,Equipamento=118,Infraestrutura=84)
assert len(report['cenas'])==15 and report['travessas_inferiores_restantes']==0
assert len(report['travessas_inferiores_retiradas'])==51 and len(report['peitoris_ajustados'])==6
assert max(abs(r['delta']) for r in report['areas_medidas'])<0.01
assert abs(report['soma_poligonos_m2']-871.22)<1e-6
pdfs=[]
for p in sorted(OUT.rglob('*.pdf')):
 doc=fitz.open(p);assert len(doc)>0 and not doc.is_encrypted
 texts=[page.get_text() for page in doc];assert all(len(t.strip())>20 for t in texts),p
 for pg in doc:pg.get_pixmap(matrix=fitz.Matrix(.25,.25))
 pdfs.append(dict(arquivo=str(p.relative_to(OUT)),paginas=len(doc),bytes=p.stat().st_size));doc.close()
images=[]
for p in sorted((OUT/'vistas_3d').glob('*.png')):
 im=Image.open(p);im.load();stat=ImageStat.Stat(im.convert('RGB'));assert max(stat.stddev)>12
 images.append(dict(arquivo=p.name,dimensoes=im.size,sha256=sha(p)))
assert len(images)==8 and len(set(i['sha256'] for i in images))==8
provenance=json.loads((OUT/'PROCEDENCIA_VISTAS_3D.json').read_text(encoding='utf-8'))
for x in provenance:
 assert sha(OUT/'vistas_3d'/x['arquivo'])==x['sha256_vista']
 assert sha(OUT/'capturas'/x['captura'])==x['sha256_captura']
 im=Image.open(OUT/'capturas'/x['captura']).crop(x['retangulo_pixels'])
 assert im.tobytes()==Image.open(OUT/'vistas_3d'/x['arquivo']).tobytes()
book=OUT/'PROGRAMA_E_RASTREABILIDADE.xlsx'
wb=openpyxl.load_workbook(book,data_only=False);cached=openpyxl.load_workbook(book,data_only=True)
formulas=[(s.title,c.coordinate) for s in wb for row in s for c in row if c.data_type=='f']
assert len(wb.sheetnames)==8 and len(formulas)==51
assert all(cached[s][c].value is not None for s,c in formulas)
assert not [(s.title,c.coordinate,c.value) for s in cached for row in s for c in row if c.data_type=='e']
dx=ezdxf.readfile(OUT/'pranchas'/'BASE_EDITAVEL.dxf');assert not dx.audit().errors
summary=dict(modelo_sha256=sha(model),modelo_bytes=model.stat().st_size,original_preservado_sha256=sha(original),fontes_originais_hash_conferido=len(preserved),reabertura_nativa=report['reabertura_apos_retirada_soleiras'],contagens=report['contagens'],cenas=15,portas_travessas_inferiores=0,peitoris_corrigidos=6,pdfs=pdfs,vistas=images,excel_abas=wb.sheetnames,excel_formulas=51,excel_erros=0,dxf_erros=0,area_poligonos_m2=871.22,bruta_edificada_sem_marquisas_m2=969.72,cobertura_projecao_m2=1100.08,limite='Estudo preliminar; inspeção visual não prova conformidade, operação clínica, estrutura ou instalações. Exportador2017 em lote instável; vistas3D são capturas reais sem retoque de geometria.')
(OUT/'auditoria'/'VERIFICACAO_FINAL_ARQUIVOS.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
allfiles=sorted(p for p in OUT.rglob('*') if p.is_file() and 'historico_corrigido' not in p.parts and '__pycache__' not in p.parts and p.suffix not in ['.zip','.skb'] and p.name!='MANIFESTO_ENTREGA.csv')
with (OUT/'MANIFESTO_ENTREGA.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['arquivo','bytes','sha256'])
 for p in allfiles:w.writerow([p.relative_to(OUT).as_posix(),p.stat().st_size,sha(p)])
package=OUT/'ENTREGA_3D_FINAL_SKETCHUP2017.zip'
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in allfiles+[OUT/'MANIFESTO_ENTREGA.csv']:z.write(p,p.relative_to(OUT))
with zipfile.ZipFile(package) as z:assert z.testzip() is None;count=len(z.namelist())
print(json.dumps(dict(zip=str(package),bytes_zip=package.stat().st_size,arquivos=count,modelo_bytes=model.stat().st_size,modelo_sha256=sha(model),pdfs=len(pdfs),vistas=len(images),cenas=15,original_preservado=True),ensure_ascii=True))
