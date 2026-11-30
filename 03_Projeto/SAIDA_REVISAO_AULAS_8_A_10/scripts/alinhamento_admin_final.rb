# encoding: UTF-8
require 'json'
m=Sketchup.active_model
found={}
walk=lambda{|es|es.grep(Sketchup::Group).each{|g|
 a=g.get_attribute('Equipamento','codigo');b=g.get_attribute('MobiliarioV04','id');found[a||b]=g if a||b;walk.call(g.entities)
}}
walk.call(m.entities)
g=found['U16-M02'];desk=found['U16-BAL']
unless g.get_attribute('RevisaoFinal','alinhado')
 x=g.get_attribute('MobiliarioV04','x').to_f;y=g.get_attribute('MobiliarioV04','y').to_f
 nx=desk.get_attribute('Equipamento','x').to_f+0.5;ny=desk.get_attribute('Equipamento','y').to_f+desk.get_attribute('Equipamento','h').to_f+0.2
 p=Geom::Point3d.new((x+5.24).m,(y+7.24).m,0)
 g.transform!(Geom::Transformation.translation(Geom::Vector3d.new((nx-x).m,(ny-y).m,0))*Geom::Transformation.rotation(p,Z_AXIS,-90.degrees))
 g.set_attribute('MobiliarioV04','x',nx);g.set_attribute('MobiliarioV04','y',ny);g.set_attribute('MobiliarioV04','nome','Cadeira de visita administrativa')
 g.set_attribute('RevisaoFinal','alinhado',true);g.set_attribute('LayoutEsperaV04','orientacao','-Y')
end
path=m.path;m.pages.selected_page=m.pages.find{|p|p.name=='V04_08_ESPERA_APS_CORRIGIDA'}
raise 'Falha salvar alinhamento' unless m.save(path,Sketchup::Model::VERSION_2017)
raise 'Falha reabrir alinhamento' unless Sketchup.open_file(path)
out=File.join(File.dirname(File.dirname(path)),'VALIDACAO_REABERTURA_V04.json');r=JSON.parse(File.read(out));r['bytes']=File.size(path);r['alinhamento_U16_final']=true;File.write(out,JSON.pretty_generate(r))
SKETCHUP_CONSOLE.hide
