from pathlib import Path
import hashlib,json,zipfile,csv
root=Path(__file__).resolve().parents[2]
out=root/'SAIDA_ESTUDO_UBS_CC'/'auditoria'
sha=lambda b:hashlib.sha256(b).hexdigest()
files=[]
for p in root.rglob('*'):
 if not p.is_file() or 'SAIDA_ESTUDO_UBS_CC' in p.parts or p.name=='rdc50_extract_temp.txt':continue
 files.append({'arquivo':str(p.relative_to(root)),'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())})
zips=list(root.parent.glob('*Instala*Hospital*.zip'))
entries=[]
for z in zips:
 with zipfile.ZipFile(z) as f:
  for e in f.infolist():
   if e.is_dir():continue
   h=sha(f.read(e))
   entries.append({'zip':str(z),'entrada':e.filename,'bytes':e.file_size,'sha256':h,'copias_locais':[p['arquivo'] for p in files if p['sha256']==h]})
duplicates={h:[x['arquivo'] for x in files if x['sha256']==h] for h in set(x['sha256'] for x in files)}
data={'arquivos':files,'zip_entradas':entries,'duplicatas_locais':{k:v for k,v in duplicates.items() if len(v)>1}}
(out/'inventario_sha256.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
for name,rows in [('inventario_arquivos.csv',files),('inventario_zip.csv',entries)]:
 with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print(json.dumps({'arquivos_locais':len(files),'zip_entradas':len(entries),'zip_sem_copia_local':[e['entrada'] for e in entries if not e['copias_locais']],'duplicatas_locais':data['duplicatas_locais']},ensure_ascii=False))
