# encoding: UTF-8
require 'json'
module PostosConsulta
 DATA_JSON=%q|[{"ambiente": "U05", "aprovado_geometria": true, "motivos": [], "deslocamento_y": 0.6, "deslocamento_x": 0, "movidos": [{"codigo": "U05-D", "x": 2.8, "y": 6.3}, {"codigo": "U05-S0", "x": 2.9, "y": 7.2}, {"codigo": "U05-S1", "x": 3.6, "y": 7.2}], "cadeira_profissional": {"id": "U05-M02", "ambiente": "U05", "nome": "Cadeira profissional do consultório", "tipo": "chair", "x": 3.1, "y": 5.7, "w": 0.45, "h": 0.45, "altura": 0.85, "olhar": "+Y", "fonte": "Hipótese funcional; ergonomia e fluxos a validar com equipe."}}, {"ambiente": "U06", "aprovado_geometria": true, "motivos": [], "deslocamento_y": 0.6, "deslocamento_x": 0, "movidos": [{"codigo": "U06-D", "x": 2.8, "y": 9.9}, {"codigo": "U06-S0", "x": 2.9, "y": 10.799999999999999}, {"codigo": "U06-S1", "x": 3.6, "y": 10.799999999999999}], "cadeira_profissional": {"id": "U06-M02", "ambiente": "U06", "nome": "Cadeira profissional do consultório", "tipo": "chair", "x": 3.1, "y": 9.3, "w": 0.45, "h": 0.45, "altura": 0.85, "olhar": "+Y", "fonte": "Hipótese funcional; ergonomia e fluxos a validar com equipe."}}, {"ambiente": "U09", "aprovado_geometria": true, "motivos": [], "deslocamento_y": 0.6, "deslocamento_x": 0, "movidos": [{"codigo": "U09-D", "x": 2.8, "y": 16.3}, {"codigo": "U09-S0", "x": 2.9, "y": 17.200000000000003}, {"codigo": "U09-S1", "x": 3.6, "y": 17.200000000000003}], "cadeira_profissional": {"id": "U09-M02", "ambiente": "U09", "nome": "Cadeira profissional do consultório", "tipo": "chair", "x": 3.1, "y": 15.7, "w": 0.45, "h": 0.45, "altura": 0.85, "olhar": "+Y", "fonte": "Hipótese funcional; ergonomia e fluxos a validar com equipe."}}, {"ambiente": "U12", "aprovado_geometria": true, "motivos": [], "deslocamento_y": 0, "deslocamento_x": 0, "alternativa": "Cadeira lateral voltada para a mesa; três móveis legados mantidos", "movidos": [{"codigo": "U12-D", "x": 8.65, "y": 5.7}, {"codigo": "U12-S0", "x": 8.75, "y": 6.6000000000000005}, {"codigo": "U12-S1", "x": 9.4, "y": 6.6000000000000005}], "cadeira_profissional": {"id": "U12-M02", "ambiente": "U12", "nome": "Cadeira profissional do consultório", "tipo": "chair", "x": 10.15, "y": 5.8500000000000005, "w": 0.45, "h": 0.45, "altura": 0.85, "olhar": "-X", "fonte": "Hipótese funcional lateral; ergonomia e fluxos a validar com equipe."}}, {"ambiente": "U14", "aprovado_geometria": true, "motivos": [], "deslocamento_y": 0.3, "deslocamento_x": 0, "movidos": [{"codigo": "U14-D", "x": 8.65, "y": 13.000000000000002}, {"codigo": "U14-S0", "x": 8.75, "y": 13.9}, {"codigo": "U14-S1", "x": 9.4, "y": 13.9}], "cadeira_profissional": {"id": "U14-M02", "ambiente": "U14", "nome": "Cadeira profissional do consultório", "tipo": "chair", "x": 8.95, "y": 12.45, "w": 0.45, "h": 0.45, "altura": 0.85, "olhar": "+Y", "fonte": "Hipótese funcional; ergonomia e fluxos a validar com equipe."}}, {"ambiente": "C02", "aprovado_geometria": true, "motivos": [], "deslocamento_y": 0.3, "deslocamento_x": 0, "movidos": [{"codigo": "C02-D", "x": 24.35, "y": 0.8}, {"codigo": "C02-S0", "x": 24.45, "y": 1.7}, {"codigo": "C02-S1", "x": 25.099999999999998, "y": 1.7}], "cadeira_profissional": {"id": "C02-M02", "ambiente": "C02", "nome": "Cadeira profissional do consultório", "tipo": "chair", "x": 24.65, "y": 0.25, "w": 0.45, "h": 0.45, "altura": 0.85, "olhar": "+Y", "fonte": "Hipótese funcional; ergonomia e fluxos a validar com equipe."}}, {"ambiente": "C01", "aprovado_geometria": true, "motivos": [], "movidos": [], "cadeira_profissional": {"id": "C01-M01", "ambiente": "C01", "nome": "Cadeira de atendimento da recepção cirúrgica", "tipo": "chair", "x": 22.35, "y": 1.35, "w": 0.45, "h": 0.45, "altura": 0.85, "olhar": "-Y", "fonte": "Hipótese funcional de atendimento; ergonomia e operação a validar."}}]|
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
