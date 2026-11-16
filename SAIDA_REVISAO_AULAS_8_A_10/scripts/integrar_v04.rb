# encoding: UTF-8
require 'json'
require 'fileutils'
module IntegrarV04
 extend self
 OUT=File.dirname(File.dirname(__FILE__))
 BASE=File.dirname(OUT)
 SOURCE=File.join(BASE,'SAIDA_REVISAO_AULAS_3_A_7','modelo','UNIDADE_SAUDE_HA1_REVISAO_V03_2017.skp')
 FINAL=File.join(OUT,'modelo','UNIDADE_SAUDE_HA1_REVISAO_V04_2017.skp')
 def p(x,y,z);Geom::Point3d.new((x+5).m,(y+7).m,z.m);end
 def scan(ents,counts)
  ents.each do |e|
   if e.is_a?(Sketchup::Group)
    counts.keys.each{|k|counts[k]+=1 if e.attribute_dictionary(k,false)}
    scan(e.entities,counts)
   end
  end
  counts
 end
 def scene(model,name,target,eye,h,tech=false,top=false)
  model.layers['V03_Infra_conceitual'].visible=false
  model.layers['V04_Eletrica_reservas_conceituais'].visible=tech
  model.layers['Paredes_planta'].visible=true
  ['3D_Paredes','3D_Coberturas','Coberturas_reserva','Nomes_areas','Cotas','Fluxos','Infra_reservas','3D_Paisagismo','3D_Fachadas','Implantacao'].each{|n|model.layers[n].visible=false if model.layers[n]}
  cam=Sketchup::Camera.new(p(*eye),p(*target),top ? [0,1,0] : [0,0,1],false);cam.height=h.m;model.active_view.camera=cam
  pg=model.pages.add(name);pg.use_camera=true;pg.use_hidden_layers=true;pg.use_rendering_options=false;pg.update
 end
 def run
  unless File.basename(Sketchup.active_model.path)==File.basename(SOURCE)
   raise 'Falha abrindo V03' unless Sketchup.open_file(SOURCE)
  end
  m=Sketchup.active_model
  legacy={'Ambiente'=>46,'Equipamento'=>118,'Porta'=>56,'Janela'=>19,'Infraestrutura'=>84}
  raise 'Base divergente' unless scan(m.entities,Hash[legacy.keys.map{|k|[k,0]}])==legacy
  m.start_operation('Aulas8a10 e mobiliario V04',true)
  load File.join(OUT,'scripts','mobiliario_v04.rb');MobiliarioV04.adicionar(m)
  load File.join(OUT,'scripts','eletrica_v04.rb');EletricaV04.adicionar(m)
  m.commit_operation
  m.pages.each do |pg|
   m.pages.selected_page=pg;m.layers['V04_Eletrica_reservas_conceituais'].visible=false;pg.update
  end
  scene(m,'V04_01_APS_CONSULTORIOS',[6.9,10.5,0.6],[15,-5,27],20)
  scene(m,'V04_02_RECEPCAO_FARMACIA',[6.9,2.8,0.6],[17,-12,23],16)
  scene(m,'V04_03_GRUPO_COPA_EQUIPE',[6.9,25,0.6],[17,12,26],19)
  scene(m,'V04_04_RPA_E_CIRURGIA',[25,17,0.7],[37,5,27],20)
  scene(m,'V04_05_CME_E_RESERVAS',[25,25.2,0.8],[36,15,26],20,true)
  scene(m,'V04_06_PLANTA_MOBILIADA',[17.4,14.5,0],[17.4,14.5,80],40,false,true)
  scene(m,'V04_07_RESERVAS_ELETRICAS',[29.5,27.4,1],[35,22,16],9,true)
  m.pages.selected_page=m.pages.find{|pg|pg.name=='V04_04_RPA_E_CIRURGIA'}
  FileUtils.mkdir_p(File.dirname(FINAL))
  raise 'Falha salvar2017' unless m.save(FINAL,Sketchup::Model::VERSION_2017)
  raise 'Falha reabrir V04' unless Sketchup.open_file(FINAL)
  m=Sketchup.active_model
  counts=scan(m.entities,Hash[(legacy.keys+['MobiliarioV04','ReservaV04']).map{|k|[k,0]}])
  legacy.each{|k,v|raise 'Contagem alterada '+k unless counts[k]==v}
  data=JSON.parse(File.read(File.join(BASE,'SAIDA_3D_FINAL_2026-11-16','programa_geometria_v02.json'),:encoding=>'UTF-8'))
  root=m.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
  areas=root.entities.grep(Sketchup::Group).select{|g|g.get_attribute('Ambiente','codigo')}.map do |g|
   code=g.get_attribute('Ambiente','codigo');r=data['ambientes'].find{|a|a['codigo']==code}
   a=g.entities.grep(Sketchup::Face).select{|f|f.normal.z.abs>0.99 && f.vertices.all?{|v|v.position.z.abs<0.001}}.inject(0.0){|s,f|s+f.area}/1.m.to_f**2
   raise 'Area divergente '+code if (a-r['area_proposta']).abs>0.01
   [code,a]
  end
  File.write(File.join(OUT,'VALIDACAO_REABERTURA_V04.json'),JSON.pretty_generate({:reaberto=>true,:versao=>Sketchup.version,:bytes=>File.size(FINAL),:contagens=>counts,:areas_medidas=>areas,:soma_poligonos=>areas.inject(0.0){|s,a|s+a[1]},:cenas=>m.pages.map{|pg|pg.name}}))
  SKETCHUP_CONSOLE.hide
 rescue Exception=>e
  m.abort_operation rescue nil
  File.write(File.join(OUT,'ERRO_V04.txt'),e.message+"\n"+e.backtrace.join("\n"))
  puts e.message
 end
end
IntegrarV04.run
