# encoding: UTF-8
require 'json'
out=File.dirname(__FILE__)
base=File.dirname(out)
src=File.read(File.join(base,'SAIDA_ESTUDO_UBS_CC/scripts/modelar_sketchup.rb'),:encoding=>'UTF-8')
vol=File.read(File.join(base,'SAIDA_3D_FINAL_2026-11-16/scripts/finalizar_3d.rb'),:encoding=>'UTF-8')
load File.join(base,'SAIDA_3D_FINAL_2026-11-16/scripts/biblioteca_sketchup.rb')
load File.join(base,'SAIDA_3D_FINAL_2026-11-16/scripts/mobiliario_3d.rb')
module EstudoUBSCC
 extend self
end
load File.join(out,'loucas.rb')
api=EstudoUBSCC
api.module_eval(vol[/  def importar_paredes.*?(?=  def run_final3d)/m])
begin
 m=Sketchup.active_model
 original=File.join(base,'SAIDA_REVISAO_AULAS_8_A_10/modelo/UNIDADE_SAUDE_HA1_REVISAO_V04_2017.skp')
 raise 'abrir origem' unless File.basename(m.path)=='ubs_v05_input.skp' || File.basename(m.path)==File.basename(original) || Sketchup.open_file(original)
 m=Sketchup.active_model
 target=File.join(out,'UBS_CC_V05_2017.skp')
 d=JSON.parse(File.read(File.join(out,'dados.json'),:encoding=>'UTF-8'))
 m.start_operation('Revisao academica V05',true)
 m.pages.to_a.each{|pg|m.pages.erase(pg)}
 root=m.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
 m.entities.to_a.each{|g|g.erase! unless g==root}
 root.entities.to_a.each{|g|g.erase! unless g.is_a?(Sketchup::Group) && ['Implantacao','3D_Coberturas','3D_Fachadas','3D_Paisagismo'].include?(g.layer.name)}
 api.instance_variable_set(:@root,root)
 api.instance_variable_set(:@model,m)
 api.instance_variable_set(:@data,d)
 setup=src[/    @ink=mat.*?(?=    @root=group)/m]
 rooms=src[/    @data\['ambientes'\].each do \|r\|.*?(?=    fg=group)/m]
 rooms=rooms.sub(/    wg=group.*?(?=    dg=group)/m,'')
 flows=src[/    flg=group.*?(?=    cg=group)/m]
 rooms=rooms.sub("      if t=='passbox'", %q{      if t=='open'
        p['eixo']=='h' ? line(g.entities,[x-w/2.0,y,0.005],[x+w/2.0,y,0.005]) : line(g.entities,[x,y-w/2.0,0.005],[x,y+w/2.0,0.005])
      elsif t=='passbox'})
 api.instance_eval(setup+rooms+flows)
 m=Sketchup.active_model
 api.instance_eval do
  @metal=mat('Perfis V05','#506066')
  @stone=mat('Peitoris V05','#BAC2BE')
  @glass.alpha=0.45
  malha=JSON.parse(File.read(File.join(out,'malha.json')))
  importar_paredes('Alvenaria total','3D_Paredes',malha['completa'],@wall)
  importar_paredes('Corte horizontal','Paredes_planta',malha['corte'],@wall)
  esquadrias_finais
  fg=group(root.entities,'V05 mobiliário e equipamentos','Mobiliario')
  d['equipamentos_geometria'].each do |e|
   g=group(fg.entities,e['codigo']+' '+e['nome'],'Mobiliario')
   e.each{|k,v|g.set_attribute('Equipamento',k,v) unless v.nil?}
   mob_v05(g,e)
  end
  site=root.entities.grep(Sketchup::Group).find{|g|g.layer.name=='Implantacao'}
  site.entities.grep(Sketchup::Group).each{|g|
   g.erase! if g.name.downcase.include?('baia')
   g.name='Jardim contemplativo' if g.valid? && g.name.start_with?('Jardim')
  }
  roof=root.entities.grep(Sketchup::Group).find{|g|g.layer.name=='3D_Coberturas'}
  roof.entities.grep(Sketchup::Group).each{|g|g.erase! if g.name=='Marquise contabilizada 2'}
  landscape=root.entities.grep(Sketchup::Group).find{|g|g.layer.name=='3D_Paisagismo'}
  landscape.entities.grep(Sketchup::Group).each{|g|g.erase! if g.name=='Canteiro 4'}
  box(site.entities,'Embarque assistido leste','Implantacao',35.05,3.5,-0.04,4.5,5.5,0.055,@equip)
  box(roof.entities,'Marquise do embarque leste','3D_Coberturas',35.05,3.5,3.42,4.5,5.5,0.14,@stone)
  box(site.entities,'Canteiro interno contemplativo','Implantacao',14.05,1,0,1.7,26,0.15,@green)
  box(site.entities,'Jardim leste norte','Implantacao',35.8,10,0,3.7,10,0.04,@green)
  root.set_attribute('Programa','versao',d['versao'])
  d['areas'].each{|k,v|root.set_attribute('QuadroAreas',k,v)}
  m.description='V05. Revisão de acessos, programa e fluxos. Ver memorial V05.'
 m.options['PageOptions']['ShowTransition']=false
  ['Projeto','Mobiliario','Portas_Janelas','Implantacao'].each{|l|layer(l,true)}
  [['01 Planta geral',17.4,14.5,46],['02 APS',6.9,14,34],['03 Centro cirurgico',25.4,15,35],['04 Fluxos',17.4,14.5,46],['05 Reservas',25.4,19,26],['06 Axonometria',17,14,49],['07 Exterior',17,14,54]].each_with_index do |q,i|
   n,x,y,h=q
   layer('Paredes_planta',i<5);layer('3D_Paredes',i>=5);layer('Nomes_areas',i<3);layer('3D_Coberturas',i==6);layer('3D_Fachadas',i>=5);layer('3D_Paisagismo',i==6);layer('Fluxos',i==3);layer('Infra_reservas',i==4)
   if i<5
    top(x,y,h)
   else
    cam=Sketchup::Camera.new(p3(53,-39,65),p3(x,y,0),[0,0,1],false);cam.height=h.m;m.active_view.camera=cam
   end
   pg=m.pages.add(n);pg.update
  end
 end
 api.instance_eval do
  layer('Portas_Janelas',false);layer('Paredes_planta',false);layer('3D_Paredes',false);layer('3D_Coberturas',false);layer('3D_Fachadas',false);layer('Implantacao',false);layer('3D_Paisagismo',false)
  [['08 Sanitarios APS',2.6,1.4,6.5],['09 Uso da sala de vacina',11,7.1,6.3],['10 Centro cirurgico interno',29.0,22.5,16]].each do |name,x,y,h|
   cam=Sketchup::Camera.new(p3(x+4,y-7,9),p3(x,y,0.6),[0,0,1],false);cam.height=h.m;m.active_view.camera=cam
   m.pages.add(name).update
  end
 end
 m.commit_operation
 m.pages.selected_page=m.pages[0]
 m.definitions.purge_unused
 raise 'salvar' unless m.save(target,Sketchup::Model::VERSION_2017)
 raise 'reabrir' unless Sketchup.open_file(target)
 m=Sketchup.active_model
 groups=[]
 visit=lambda{|ents|ents.grep(Sketchup::Group).each{|g|groups<<g;visit.call(g.entities)}}
 visit.call(m.entities)
 counts={}
 {'Ambiente'=>'ambientes','Equipamento'=>'equipamentos_geometria','Porta'=>'portas','Janela'=>'janelas','Infraestrutura'=>'infra_pontos'}.each{|k,v|
  counts[k]=groups.count{|g|g.attribute_dictionary(k,false)}
  raise k+' divergente '+counts[k].to_s+' / '+d[v].size.to_s unless counts[k]==d[v].size
 }
 fixtures=groups.select{|g|['sink','toilet'].include?(g.get_attribute('Equipamento','tipo'))}
 measured=fixtures.map{|g|
  typ=g.get_attribute('Equipamento','tipo')
  checks=g.entities.grep(Sketchup::Group).map{|c|c.name}
  ok=typ=='sink' ? checks.include?('Chapa de fixação na parede') : g.bounds.min.z.abs<0.001
  raise 'Falha apoio '+g.name unless ok
  {:codigo=>g.get_attribute('Equipamento','codigo'),:tipo=>typ,:orientacao=>g.get_attribute('Equipamento','angulo_graus',0),:z_min_m=>g.bounds.min.z.to_m.round(3),:apoio_modelado=>ok}
 }
 File.write(File.join(out,'LOUCAS_REABERTAS.json'),JSON.pretty_generate(measured))
 File.write(File.join(out,'REABERTURA.json'),JSON.pretty_generate({:sketchup=>Sketchup.version,:bytes=>File.size(target),:contagens=>counts,:cenas=>m.pages.map{|p|p.name}}))
 [0,2,5,6,7,8,9].each{|i|m.pages.selected_page=m.pages[i];m.active_view.refresh;m.active_view.write_image(:filename=>File.join(out,'Vista_'+i.to_s+'.png'),:width=>1600,:height=>1100,:antialias=>true)}
rescue Exception=>e
 File.write(File.join(out,'erro_ruby.txt'),e.message+"\n"+e.backtrace.join("\n"))
ensure
 Sketchup.quit
end



