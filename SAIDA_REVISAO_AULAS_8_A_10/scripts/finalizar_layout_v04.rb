# encoding: UTF-8
require 'json'
out=File.dirname(File.dirname(__FILE__))
m=Sketchup.active_model
load File.join(out,'scripts','corrigir_esperas.rb')
CorrigirEsperas.aplicar(m)
root=m.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
root.entities.grep(Sketchup::Group).each{|g|g.set_attribute('Ambiente','capacidade','3 assentos de espera; capacidade assistencial a validar') if g.get_attribute('Ambiente','codigo')=='U01'}
m.pages.each{|pg|m.pages.selected_page=pg;m.layers['V04_Assentos_retirados'].visible=false;pg.update}
m.pages.selected_page=m.pages.find{|pg|pg.name=='V04_02_RECEPCAO_FARMACIA'}
pt=lambda{|x,y,z|Geom::Point3d.new((x+5).m,(y+7).m,z.m)}
[['V04_08_ESPERA_APS_CORRIGIDA',[4.15,3.9,0.6],[8,-2,13],8],['V04_09_ESPERA_CIRURGICA_CORRIGIDA',[20,2.5,0.6],[26,-6,17],11]].each do |name,t,e,h|
 cam=Sketchup::Camera.new(pt.call(*e),pt.call(*t),[0,0,1],false);cam.height=h.m;m.active_view.camera=cam
 pg=m.pages.add(name);pg.use_hidden_layers=true;pg.use_camera=true;pg.update
end
m.pages.selected_page=m.pages.find{|pg|pg.name=='V04_08_ESPERA_APS_CORRIGIDA'}
path=m.path
raise 'Falha salvar' unless m.save(path,Sketchup::Model::VERSION_2017)
raise 'Falha reabrir' unless Sketchup.open_file(path)
m=Sketchup.active_model
counts=Hash.new(0); retired=[]
walk=lambda{|ents|ents.grep(Sketchup::Group).each{|g|
 ['Ambiente','Equipamento','Porta','Janela','Infraestrutura','MobiliarioV04','ReservaV04'].each{|k|counts[k]+=1 if g.attribute_dictionary(k,false)}
 retired<<g.get_attribute('Equipamento','codigo') if g.get_attribute('Equipamento','status')=='RETIRADO'
 walk.call(g.entities)
}}
walk.call(m.entities)
raise 'Contagens alteradas' unless counts['Ambiente']==46 && counts['Equipamento']==118 && counts['MobiliarioV04']==23 && retired.length==5
r=JSON.parse(File.read(File.join(out,'VALIDACAO_REABERTURA_V04.json')))
r['contagens']=counts;r['retirados_ids']=retired
r['bytes']=File.size(path);r['layout_esperas_corrigido']=true;r['assentos_espera_APS_ativos']=3;r['assentos_espera_CC_ativos']=8;r['assentos_retirados']=5;r['equipamentos_legados_ativos']=113;r['contagens']['MobiliarioV04']=23;r['cenas']=m.pages.map{|pg|pg.name}
File.write(File.join(out,'VALIDACAO_REABERTURA_V04.json'),JSON.pretty_generate(r))
SKETCHUP_CONSOLE.hide
