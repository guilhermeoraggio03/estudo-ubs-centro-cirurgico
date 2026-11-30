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
load File.join(base,'V05','loucas.rb')
api=EstudoUBSCC
api.module_eval(vol[/  def importar_paredes.*?(?=  def run_final3d)/m])
begin
 m=Sketchup.active_model
 original=File.join(base,'SAIDA_REVISAO_AULAS_8_A_10/modelo/UNIDADE_SAUDE_HA1_REVISAO_V04_2017.skp')
 raise 'abrir origem' unless File.basename(m.path)=='ubs_v06_input.skp' || File.basename(m.path)==File.basename(original) || Sketchup.open_file(original)
 m=Sketchup.active_model
 target=File.join(out,'UBS_CC_V06_2017.skp')
 d=JSON.parse(File.read(File.join(out,'dados.json'),:encoding=>'UTF-8'))
 points=JSON.parse(File.read(File.join(out,'pontos.json'),:encoding=>'UTF-8'))
 m.start_operation('Revisao academica V06',true)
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
 # Representação aberta nos percursos. Duas folhas telescópicas junto ao pano lateral.
 rooms=rooms.sub(/      elsif t=='slide'.*?(?=      elsif t!='open')/m, %q{      elsif t=='slide'
        axis=p['eixo']=='h' ? 'x' : 'y'; cross=axis=='x' ? 'y' : 'x'
        coord=p[axis]
        openings=(@data['portas']+@data['janelas']).select{|j|j['codigo']!=p['codigo'] && j['eixo']==p['eixo'] && (j[cross]-p[cross]).abs<0.05}
        sides=[-1,1].map{|sg|
          distances=openings.map{|j|delta=(j[axis]-coord)*sg;delta>0 ? delta-(j['vao_livre']||j['largura'])/2.0-w/2.0 : 100}
          [distances.min||100,sg]
        }
        sg=sides.max[1]; pos=coord+sg*(w/2.0+0.02)-(sg<0 ? w/2.0 : 0)
        [0.035,0.085].each_with_index{|off,i|
         if axis=='x'
          box(g.entities,p['codigo']+' painel '+i.to_s,'Portas_Janelas',pos,y+off,0,w/2.0,0.025,2.1,@wood)
         else
          box(g.entities,p['codigo']+' painel '+i.to_s,'Portas_Janelas',x+off,pos,0,0.025,w/2.0,2.1,@wood)
         end
        }
})
 api.instance_eval(setup+rooms+flows)
 m=Sketchup.active_model
 api.instance_eval do
  @metal=mat('Perfis V06','#506066')
  @stone=mat('Peitoris V06','#BAC2BE')
  @glass.alpha=0.45
  malha=JSON.parse(File.read(File.join(out,'malha.json')))
  importar_paredes('Alvenaria total','3D_Paredes',malha['completa'],@wall)
  importar_paredes('Corte horizontal','Paredes_planta',malha['corte'],@wall)
  esquadrias_finais
  fg=group(root.entities,'V06 mobiliário e equipamentos','Mobiliario')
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
  roof.entities.grep(Sketchup::Group).each{|g|g.erase! if ['Marquise contabilizada 1','Marquise contabilizada 2'].include?(g.name)}
  [[16,10.4],[30,4.8]].each{|x,w|box(roof.entities,'Marquise norte até CT','3D_Coberturas',x,29,3.42,w,2.2,0.14,@stone)}

  landscape=root.entities.grep(Sketchup::Group).find{|g|g.layer.name=='3D_Paisagismo'}
  landscape.entities.grep(Sketchup::Group).each{|g|g.erase! if ['Canteiro 4','Canteiro 5'].include?(g.name)}
  box(site.entities,'Embarque assistido leste','Implantacao',35.05,3.5,-0.04,4.5,5.5,0.055,@equip)
  box(roof.entities,'Marquise do embarque leste','3D_Coberturas',35.05,3.5,3.42,4.5,5.5,0.14,@stone)
  box(site.entities,'Canteiro interno contemplativo','Implantacao',14.05,1,0,1.7,26,0.15,@green)
  box(site.entities,'Canteiro norte recuado da coleta','Implantacao',15,36.94,0,24.5,0.76,0.04,@green)
  landscape.entities.grep(Sketchup::Group).select{|g|['Arvore conceitual 6','Arvore conceitual 7'].include?(g.name)}.each{|g|g.transform!(Geom::Transformation.translation([0,0.54.m,0]))}
  box(site.entities,'Jardim leste norte','Implantacao',35.8,10,0,3.7,10,0.04,@green)
  d['envelopes'][2..-1].each_with_index do |a,i|
   x,y,w,h=a
   box(roof.entities,'Cobertura da transferência de usados','3D_Coberturas',x,y,3.80,w,h,0.12,@stone)
  end
  supports=group(fg.entities,'Interfaces dos postos de anestesia e recuperação','Mobiliario')
  [17.45,19.65].each_with_index do |cx,index|
   box(supports.entities,"Pedestal RPA #{index+1}",'Mobiliario',cx-0.06,18.23,0,0.12,0.10,1.24,@metal)
   box(supports.entities,"Régua de cabeceira #{index+1}",'Mobiliario',cx-0.40,18.23,1.24,0.80,0.10,0.12,@stone)
  end
  box(supports.entities,'Coluna suspensa anestesia','Mobiliario',30.24,23.82,2.42,0.12,0.12,0.70,@metal)
  box(supports.entities,'Pendente para anestesia','Mobiliario',29.91,23.75,2.30,0.78,0.35,0.13,@stone)
  points.each do |point|
   gas=point['tipo']=='gas'
   tag=gas ? 'V06_Gases' : 'V06_Eletrica'
   x,y=point.values_at('x','y')
   name=[point['id'],point['circuito'],point['equipamento']].compact.join(' | ')
   g=group(root.entities,name,tag)
   material=gas ? mat('Símbolos gases','#258568') : mat('Símbolos elétrica','#AD5428')
   z=point['z'] || 1.05
   dy=point['id']=='PT-C10-AN' ? 0.03 : -0.10
   box(g.entities,name,tag,x-0.055,y+dy,z-0.03,0.11,0.12,0.07,material)
   g.entities.add_text(gas ? point['id'] : point['circuito'],p3(x,y+dy,z+0.04))
   point.each{|k,v|g.set_attribute('PontoV06',k,v.is_a?(Array)||v.is_a?(Hash) ? JSON.generate(v) : v) unless v.nil?}
  end
  ['V06_Eletrica','V06_Gases'].each{|l|layer(l,false)}
  root.set_attribute('Programa','versao',d['versao'])
  d['areas'].each{|k,v|root.set_attribute('QuadroAreas',k,v)}
  m.description='V06. Revisão de acessos, programa e fluxos. Ver memorial V06.'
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
 api.instance_eval do
  layer('Portas_Janelas',true);layer('Paredes_planta',true);layer('Infra_reservas',false);layer('Fluxos',false)
  [['11 Tomadas e circuitos','V06_Eletrica'],['12 Terminais de gases','V06_Gases']].each do |name,tag|
   layer('V06_Eletrica',tag=='V06_Eletrica');layer('V06_Gases',tag=='V06_Gases')
   top(tag=='V06_Eletrica' ? 17.4 : 26.0,16,tag=='V06_Eletrica' ? 44 : 35)
   m.pages.add(name).update
  end
  layer('V06_Gases',false)
  layer('Mobiliario',true);layer('Nomes_areas',false)
  cam=Sketchup::Camera.new(p3(32,12,22),p3(29,21.5,0.45),[0,0,1],false);cam.height=14.m;m.active_view.camera=cam
  m.pages.add('13 Preparo e escovação').update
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
 marked=groups.select{|g|g.attribute_dictionary('PontoV06',false)}
 raise 'Pontos na reabertura divergentes' unless marked.map{|g|g.get_attribute('PontoV06','id')}.sort==points.map{|p|p['id']}.sort
 counts['Pontos eletricos e gases']=marked.size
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
 (0...m.pages.size).each{|i|m.pages.selected_page=m.pages[i];m.active_view.refresh;m.active_view.write_image(:filename=>File.join(out,'Vista_'+i.to_s+'.png'),:width=>1600,:height=>1100,:antialias=>true)}
rescue Exception=>e
 File.write(File.join(out,'erro_ruby.txt'),e.message+"\n"+e.backtrace.join("\n"))
ensure
 Sketchup.quit
end



