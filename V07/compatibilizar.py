"""Atualiza o cadastro e reemite as pranchas de instalações afetadas."""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from openpyxl import load_workbook

out=Path(__file__).resolve().parent
base=out.parent/'V06'
def read(path):
    return json.loads(path.read_text(encoding='utf8'))

points=read(base/'pontos.json')
marker=next(p for p in points if p['id']=='PT-IL-C14?')
assert marker['y']==27.152
marker['y']=26.702
marker['suporte']='Reserva de iluminação fora da projeção do gabinete IT reposicionado. Comando e luminária a definir.'
(out/'pontos.json').write_text(json.dumps(points,ensure_ascii=False,indent=1),encoding='utf8')
wb=load_workbook(base/'CADASTRO_INSTALACOES_V06.xlsx')
sheet=wb['Pontos']
cols={c.value:c.column for c in sheet[1]}
row=next(c.row for c in sheet['A'] if c.value==marker['id'])
for key in ('y','suporte'):
    sheet.cell(row,cols[key]).value=marker[key]
wb.save(out/'CADASTRO_INSTALACOES_V07.xlsx')
wb.close()

d=read(out/'dados.json')
walks=read(out/'itinerarios.json')
with (base/'PROGRAMA_V06.csv').open(encoding='utf-8-sig',newline='') as f:
    fields=next(csv.reader(f,delimiter=';'))
with (out/'PROGRAMA_V07.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fields,delimiter=';',extrasaction='ignore')
    w.writeheader()
    for room in d['ambientes']:
        key=room['codigo']
        room['fluxos']=', '.join(r['codigo'] for r in walks if any(s==key or s.startswith(key+'-') for s in r['sequencia'])) or 'Área mapeada sem eixo principal'
        room['adjacencias']=', '.join(p['para'] if p['de']==key else p['de'] for p in d['portas'] if key in (p['de'],p['para']))
        w.writerow(room)

target=out/'base_instalacoes'
target.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    # Reutiliza a representação de pontos validada na série 11–13. Os outros
    # desenhos temporários deste gerador não fazem parte da emissão V07.
    script=(base/'pranchas.py').read_text(encoding='utf8').replace('V06 • Norte','V07 • Norte')
    (folder/'pranchas.py').write_text(script,encoding='utf8')
    shutil.copy2(base/'suplementos.py',folder/'suplementos.py')
    proc=subprocess.run([sys.executable,str(folder/'pranchas.py'),str(out/'dados.json'),'--out',str(folder)],capture_output=True)
    if proc.returncode:raise RuntimeError(proc.stderr.decode(errors='replace'))
    for p in (folder/'pranchas').iterdir():
        if p.name.startswith(('11_','12_','13_')):
            shutil.copy2(p,target/p.name)
