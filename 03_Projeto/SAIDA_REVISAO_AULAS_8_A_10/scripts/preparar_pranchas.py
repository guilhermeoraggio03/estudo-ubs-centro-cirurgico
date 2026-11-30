from pathlib import Path
import json,runpy
out=Path(__file__).resolve().parents[1]
d=json.loads((out.parent/'SAIDA_3D_FINAL_2026-11-16/programa_geometria_v02.json').read_text(encoding='utf-8'))
n=json.loads((out/'novos_objetos.json').read_text(encoding='utf-8'))
d['equipamentos_geometria'] += [dict(o,codigo=o['id']) for o in n['objetos']]
l=json.loads((out/'layout_esperas_corrigido.json').read_text(encoding='utf-8'))
entries={e['codigo']:e for e in l['assentos']}
active=[];retired=[]
for e in d['equipamentos_geometria']:
 a=entries.get(e['codigo'])
 if a:
  if not a['ativo']:retired.append(e);continue
  e.update({k:a[k] for k in ['x','y','angulo_graus']})
 if e['codigo']=='U01-BAL':e.update({k:l['balcao_U01'][k] for k in ['x','y','w','h']})
 if e['codigo'] in ['U16-M01','U16-M02']:e['angulo_graus']=90
 if e['codigo']=='C04-M01':e['x']=33.0
 active.append(e)
active.append(dict(codigo='U01-M01',ambiente='U01',nome='Cadeira equipe recepção',tipo='chair',x=5.5,y=4.3,w=.48,h=.48,altura=.85,angulo_graus=-90,fonte='Hipótese funcional V04; ergonomia a validar'))
d['equipamentos_geometria']=active;d['equipamentos_retirados']=retired
desk=next(e for e in active if e['codigo']=='U16-BAL')
for e in active:
 if e['codigo']=='U16-M02':e.update(x=desk['x']+.5,y=desk['y']+desk['h']+.2,angulo_graus=0,nome='Cadeira de visita administrativa')
postos=json.loads((out/'postos_consulta.json').read_text(encoding='utf-8'))
for posto in postos['consultorios']:
 if not posto['aprovado_geometria']:continue
 for mov in posto['movidos']:
  for e in active:
   if e['codigo']==mov['codigo']:e.update(x=mov['x'],y=mov['y'])
 o=posto['cadeira_profissional'].copy();o['codigo']=o['id'];o['angulo_graus']={'+Y':180,'+X':90,'-X':-90,'-Y':0}[o['olhar']];active.append(o)
for r in d['ambientes']:
 if r['codigo']=='U01':r['capacidade']='3 assentos de espera; capacidade assistencial a validar'
d['versao']='V04 mobiliario complementar'
(out/'programa_geometria_v04.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
s=(out.parent/'SAIDA_3D_FINAL_2026-11-16/scripts/pranchas.py').read_text(encoding='utf-8')
s=s.replace("P='SAIDA_3D_FINAL_2026-11-16'","P='SAIDA_REVISAO_AULAS_8_A_10'").replace('programa_geometria_v02.json','programa_geometria_v04.json').replace('V02 •','V04 •')
old="   X,Y=xy(x,y);d.rect(X,Y,e['w']*scale,e['h']*scale,'none','#89989C',.35)"
new=old+"\n   if e['tipo']=='chair':\n    a=e.get('angulo_graus',0);W=e['w']*scale;H=e['h']*scale\n    if a==90:d.line(X,Y,X,Y+H,'#315E75',1.2)\n    elif a==-90:d.line(X+W,Y,X+W,Y+H,'#315E75',1.2)\n    elif a==180:d.line(X,Y,X+W,Y,'#315E75',1.2)\n    else:d.line(X,Y+H,X+W,Y+H,'#315E75',1.2)"
s=s.replace(old,new)
(out/'scripts/pranchas_v04.py').write_text(s,encoding='utf-8')
runpy.run_path(str(out/'scripts/pranchas_v04.py'))
