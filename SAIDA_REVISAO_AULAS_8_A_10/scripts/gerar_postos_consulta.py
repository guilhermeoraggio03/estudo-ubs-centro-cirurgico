import json
from pathlib import Path
from shapely.geometry import box, Point, LineString, Polygon
root=Path(__file__).resolve().parents[2]; out=root/'SAIDA_REVISAO_AULAS_8_A_10'
p=json.loads((root/'SAIDA_3D_FINAL_2026-11-16/programa_geometria_v02.json').read_text(encoding='utf8'))
new=json.loads((out/'novos_objetos.json').read_text(encoding='utf8'))['objetos']
records=[]
for c in ['U05','U06','U09','U12','U14','C02']:
 room=next(a for a in p['ambientes'] if a['codigo']==c)
 old=[e for e in p['equipamentos_geometria'] if e['ambiente']==c]
 for dx,dy,cx,gap in ([(0,.6,.3,.6)] if c in ('U05','U06','U09') else [(dx,dy,cx,.55) for dx in (0,.3,-.3) for dy in (.30,.35,.40,.45,.50) for cx in (.3,.6)]):
  moves=[dict(e,x=e['x']+dx,y=e['y']+dy) for e in old if e['codigo'] in (c+'-D',c+'-S0',c+'-S1')]
  table=next(e for e in moves if e['codigo']==c+'-D')
  chair={'id':c+'-M02','ambiente':c,'nome':'Cadeira profissional do consultório','tipo':'chair','x':round(table['x']+cx,4),'y':round(table['y']-gap,4),'w':.45,'h':.45,'altura':.85,'olhar':'+Y','fonte':'Hipótese funcional; ergonomia e fluxos a validar com equipe.'}
  proposed=moves+[chair]; problems=[]
  for obj in proposed:
   code=obj.get('codigo',obj.get('id')); b=box(obj['x'],obj['y'],obj['x']+obj['w'],obj['y']+obj['h'])
   if not Polygon(room['poligono']).buffer(1e-8).covers(b): problems.append(code+': fora do ambiente')
   for other in [e for e in old if e['codigo'] not in (c+'-D',c+'-S0',c+'-S1')]+[e for e in new if e['ambiente']==c]:
    q=box(other['x'],other['y'],other['x']+other['w'],other['y']+other['h'])
    if b.intersection(q).area>1e-7: problems.append(code+': conflito com '+other.get('codigo',other.get('id')))
   for d in p['portas']:
    if c not in (d['de'],d['para']): continue
    if d['tipo']=='swing': zone=Point(d['x'],d['y']).buffer(d['vao_livre'])
    elif d['eixo']=='v': zone=box(d['x']-.6,d['y']-d['vao_livre']/2,d['x']+.6,d['y']+d['vao_livre']/2)
    else: zone=box(d['x']-d['vao_livre']/2,d['y']-.6,d['x']+d['vao_livre']/2,d['y']+.6)
    if b.intersection(zone).area>1e-7: problems.append(code+': área conservadora porta '+d['codigo'])
   for f in p['fluxos_geometria']:
    if b.intersection(LineString(f['pontos']).buffer(.6,cap_style=2,join_style=2)).area>1e-7: problems.append(code+': faixa de fluxo '+f['codigo'])
  result={'ambiente':c,'aprovado_geometria':not problems,'motivos':problems,'deslocamento_y':dy,'deslocamento_x':dx,'movidos':[{'codigo':e['codigo'],'x':e['x'],'y':e['y']} for e in moves], 'cadeira_profissional':chair}
  if not problems: break
 if c=='U12' and not result['aprovado_geometria']:
  table=next(e for e in old if e['codigo']==c+'-D')
  chair={'id':c+'-M02','ambiente':c,'nome':'Cadeira profissional do consultório','tipo':'chair','x':table['x']+table['w']+.10,'y':table['y']+.15,'w':.45,'h':.45,'altura':.85,'olhar':'-X','fonte':'Hipótese funcional lateral; ergonomia e fluxos a validar com equipe.'}
  b=box(chair['x'],chair['y'],chair['x']+.45,chair['y']+.45)
  obstacles=[e for e in old]+[e for e in new if e['ambiente']==c]
  safe=Polygon(room['poligono']).covers(b) and all(b.intersection(box(e['x'],e['y'],e['x']+e['w'],e['y']+e['h'])).area<1e-7 for e in obstacles)
  safe=safe and all(b.intersection(LineString(f['pontos']).buffer(.6,cap_style=2,join_style=2)).area<1e-7 for f in p['fluxos_geometria'])
  if safe:
   result={'ambiente':c,'aprovado_geometria':True,'motivos':[],'deslocamento_y':0,'deslocamento_x':0,'alternativa':'Cadeira lateral voltada para a mesa; três móveis legados mantidos','movidos':[{'codigo':e['codigo'],'x':e['x'],'y':e['y']} for e in old if e['codigo'] in (c+'-D',c+'-S0',c+'-S1')],'cadeira_profissional':chair}
 records.append(result)
c='C01'; staff={'id':'C01-M01','ambiente':c,'nome':'Cadeira de atendimento da recepção cirúrgica','tipo':'chair','x':22.35,'y':1.35,'w':.45,'h':.45,'altura':.85,'olhar':'-Y','fonte':'Hipótese funcional de atendimento; ergonomia e operação a validar.'}
b=box(22.35,1.35,22.80,1.80); room=next(a for a in p['ambientes'] if a['codigo']==c)
problems=[]
if not Polygon(room['poligono']).covers(b): problems.append('fora do ambiente')
for e in [e for e in p['equipamentos_geometria'] if e['ambiente']==c]+[e for e in new if e['ambiente']==c]:
 if b.intersection(box(e['x'],e['y'],e['x']+e['w'],e['y']+e['h'])).area>1e-7: problems.append('conflito '+e.get('codigo',e.get('id')))
for d in p['portas']:
 if c in (d['de'],d['para']) and b.intersection(Point(d['x'],d['y']).buffer(d['vao_livre'])).area>1e-7: problems.append('porta '+d['codigo'])
for f in p['fluxos_geometria']:
 if b.intersection(LineString(f['pontos']).buffer(.6,cap_style=2,join_style=2)).area>1e-7: problems.append('fluxo '+f['codigo'])
records.append({'ambiente':c,'aprovado_geometria':not problems,'motivos':problems,'movidos':[],'cadeira_profissional':staff})
doc={'coordenadas':'metros JSON base, translação +5 X +7 Y no modelo','metodo':'Shapely: projeções dentro do ambiente, interseções de mobiliário, círculo conservador no raio da porta de giro, faixa de aproximação de 0,60 m em porta de correr, faixa de 1,20 m centrada nos fluxos. Não valida ergonomia ou acessibilidade. Os casos com conflito não são alterados.','consultorios':records}
(out/'postos_consulta.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf8')
data=json.dumps(records,ensure_ascii=False)
ruby='''# encoding: UTF-8
require 'json'
module PostosConsulta
 DATA_JSON=%q|'''+data+'''|
 def self.aplicar(model)
  records=JSON.parse(DATA_JSON).select{|r|r['aprovado_geometria']}
  found={}
  walk=lambda{|ents|ents.grep(Sketchup::Group).each{|g|c=g.get_attribute('Equipamento','codigo');found[c]=g if c;walk.call(g.entities)}}
  walk.call(model.entities)
  missing=records.map{|r|r['movidos'].map{|e|e['codigo']}}.flatten.reject{|c|found[c]}
  raise 'Equipamentos ausentes: '+missing.join(', ') unless missing.empty?
  model.start_operation('Postos de consulta',true)
  begin
   tag=model.layers['Mobiliario_V04'] || model.layers.add('Mobiliario_V04')
   metal=model.materials['MOB inox'] || model.materials.add('MOB inox'); metal.color=Sketchup::Color.new(170,185,191);metal.alpha=1.0
   blue=model.materials['MOB estofado'] || model.materials.add('MOB estofado');blue.color=Sketchup::Color.new(114,158,174);blue.alpha=1.0
   edge=model.materials['V04 arestas'] || model.materials.add('V04 arestas');edge.color=Sketchup::Color.new(66,91,103);edge.alpha=1.0
   records.each do |r|
    next if model.get_attribute('PostosConsulta',r['ambiente'])
    r['movidos'].each do |e|
     g=found[e['codigo']];dx=e['x']-g.get_attribute('Equipamento','x').to_f;dy=e['y']-g.get_attribute('Equipamento','y').to_f;g.transform!(Geom::Transformation.translation(Geom::Vector3d.new(dx.m,dy.m,0)))
     g.set_attribute('Equipamento','x',e['x']);g.set_attribute('Equipamento','y',e['y']);g.set_attribute('PostosConsulta','movido',true)
    end
    o=r['cadeira_profissional'];x=o['x']+5.0;y=o['y']+7.0;w=o['w'];d=o['h']
    g=model.entities.add_group;g.name=o['id']+' '+o['nome'];g.layer=tag
    o.each{|k,v|g.set_attribute('MobiliarioV04',k,v)}
    make=lambda do |n,xx,yy,zz,ww,dd,hh,mat|
     part=g.entities.add_group;part.name=n;part.layer=tag
     f=part.entities.add_face([[xx,yy,zz],[xx+ww,yy,zz],[xx+ww,yy+dd,zz],[xx,yy+dd,zz]].map{|p|Geom::Point3d.new(p[0].m,p[1].m,p[2].m)})
     if f;f.reverse! if f.normal.z<0;f.pushpull(hh.m);end
     part.entities.grep(Sketchup::Face).each{|face|face.material=mat;face.back_material=mat}
     part.entities.grep(Sketchup::Edge).each{|e|e.material=edge};part.material=mat
    end
    [x+0.04,x+w-0.08].each{|xx|[y+0.04,y+d-0.08].each{|yy|make.call('pé',xx,yy,0.03,0.04,0.04,0.38,metal)}}
    make.call('assento',x,y,0.41,w,d,0.06,blue);make.call('encosto',x,y+d-0.05,0.47,w,0.05,0.38,blue)
    g.transform!(Geom::Transformation.rotation(Geom::Point3d.new((x+w/2).m,(y+d/2).m,0),Z_AXIS,({'+Y'=>180,'+X'=>90,'-X'=>-90,'-Y'=>0}[o['olhar']] || 0).degrees))
    model.set_attribute('PostosConsulta',r['ambiente'],true)
   end
   model.commit_operation
  rescue Exception => e
   model.abort_operation;raise e
  end
  records.length
 end
end
'''
(out/'scripts/postos_consulta.rb').write_text(ruby,encoding='utf8')
for r in records: print(r['ambiente'],r['aprovado_geometria'],r['motivos'])
