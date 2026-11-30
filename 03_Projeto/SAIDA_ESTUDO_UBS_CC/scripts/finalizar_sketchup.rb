# encoding: UTF-8
require 'json'
require 'fileutils'
module EstudoUBSCC
  def estilo_final
    ro=@model.rendering_options
    {'RenderMode'=>3,'DrawGround'=>false,'DrawHorizon'=>false,'DrawSilhouettes'=>false,'DisplaySketchAxes'=>false,'DisplayColorByLayer'=>false,'EdgeDisplayMode'=>1,'EdgeColorMode'=>0,'BackgroundColor'=>Sketchup::Color.new(255,255,255),'SkyColor'=>Sketchup::Color.new(255,255,255)}.each{|k,v|ro[k]=v}
    @model.styles.update_selected_style
  end
  def finalizar
    @model=Sketchup.active_model
    @root=@model.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
    raise 'Modelo de estudo não encontrado' unless @root
    @ink=@model.materials['Tinta desenho'];@pave=@model.materials['Pavimento externo'];@glass=@model.materials['Vidro azul']
    @model.start_operation('Apresentacao e reservas do estudo',true)
    # Um contorno de subárea complementa a partição U17, sem somar área novamente.
    fg=@root.entities.grep(Sketchup::Group).find{|g|g.name.start_with?('Mobiliario e equipamentos')}
    unless fg.entities.grep(Sketchup::Group).any?{|g|g.get_attribute('Equipamento','codigo')=='U17-S'}
      e=@data['equipamentos_geometria'].find{|q|q['codigo']=='U17-S'}
      g=group(fg.entities,e['codigo']+' '+e['nome'],'Mobiliario')
      x,y,w,h=e.values_at('x','y','w','h')
      [[x,y],[x+w,y],[x+w,y+h],[x,y+h],[x,y]].each_cons(2){|a,b|line(g.entities,[a[0],a[1],0.02],[b[0],b[1],0.02])}
      e.each{|k,v|g.set_attribute('Equipamento',k,v)}
    end
    # Planos de cobertura reservados, desligados nas plantas; não detalham estrutura.
    unless @model.layers['Coberturas_reserva']
      rg=group(@root.entities,'Reservas cobertura e marquises - validar estrutura e drenagem','Coberturas_reserva')
      rm=mat('Cobertura reserva','#CED5D7')
      [[0,0,13.8,29],[16,0,18.8,29],[-2.8,18.8,2.6,3.6],[29.8,31.8,4.4,3.4],[13.8,0,2.2,29],[16,29,18.8,2.2],[13.1,-7,3.6,7]].each_with_index{|a,i|box(rg.entities,'Plano reserva cobertura '+i.to_s,'Coberturas_reserva',a[0],a[1],3.8,a[2],a[3],0.12,rm)}
      layer('Coberturas_reserva',false)
    end
    # T03 é área técnica reservada cercada; gate não flutua no espaço.
    unless @model.layers['Reserva_gases_envolvente']
      gg=group(@root.entities,'T03 envolvente de reserva tecnica; afastamentos pendentes','Reserva_gases_envolvente')
      mm=mat('Grade reserva tecnica','#849A9F');mm.alpha=0.25
      [[36.9,25.9,0.08,4.2],[39.5,25.9,0.08,4.2],[36.9,30.1,2.68,0.08],[36.9,25.86,0.75,0.08],[38.85,25.86,0.73,0.08]].each_with_index{|a,i|box(gg.entities,'Grade reserva '+i.to_s,'Reserva_gases_envolvente',a[0],a[1],0,a[2],a[3],1.8,mm)}
    end
    cg=@root.entities.grep(Sketchup::Group).find{|g|g.name.start_with?('Cotas principais')}
    text(cg.entities,'Nivel piso APS','PISO +0.00 m',9,-0.8,0.06,0.22,'Cotas')
    text(cg.entities,'Nivel piso CC','PISO +0.00 m',22,-0.8,0.06,0.22,'Cotas')
    text(cg.entities,'Niveis bloco','PISO 0.00 | FORRO +2.80 | PAREDE +3.80 m\nNiveis e reserva de forro: hipoteses'.gsub('\\n',"\n"),27,31.5,0.06,0.19,'Cotas')
    @model.commit_operation
    # Atualizar cenas para os mesmos materiais, camadas e ortoprojeção.
    @model.pages.each_with_index do |pg,i|
      @model.pages.selected_page=pg
      layer('Coberturas_reserva',false)
      layer('Paredes_altas',i==5);layer('Fluxos',i==2);layer('Infra_reservas',i==4);layer('Cotas',i!=5)
      layer('Implantacao',i!=3)
      if i==5
        @model.active_view.camera=Sketchup::Camera.new(p3(65,-49,62),p3(17.4,14.5,0),[0,0,1],false)
        @model.active_view.camera.height=48.m
        @model.active_view.camera.aspect_ratio=1.5
      elsif i==3 || i==4
        top(25.4,14.5,32)
        @model.active_view.camera.aspect_ratio=0.74
      else
        top(17.4,14.5,i==1 ? 37 : 46)
        @model.active_view.camera.aspect_ratio=1.14
      end
      estilo_final
      pg.use_hidden_layers=true;pg.use_camera=true;pg.update
    end
    unless @model.pages.any?{|p|p.name=='07_Cirurgia_RPA_CME_ampliada'}
      layer('Paredes_altas',false);layer('Fluxos',false);layer('Infra_reservas',false);layer('Implantacao',false);layer('Cotas',false)
      top(25.4,18.2,24);@model.active_view.camera.aspect_ratio=0.95
      estilo_final
      pg=@model.pages.add('07_Cirurgia_RPA_CME_ampliada');pg.use_hidden_layers=true;pg.use_camera=true;pg.update
    end
    @model.pages.selected_page=@model.pages[0]
    layer('Paredes_altas',false);layer('Fluxos',false);layer('Infra_reservas',false);layer('Implantacao',true);layer('Cotas',true);layer('Coberturas_reserva',false)
    top(17.4,14.5,46);@model.active_view.camera.aspect_ratio=1.14;estilo_final
    @model.pages[0].update
    path=File.join(BASE,'UBS_CC_HA1_SketchUp2017.skp')
    raise 'Falha ao salvar revisão' unless @model.save(path,Sketchup::Model::VERSION_2017)
    dest=File.read(File.join(BASE,'destino.txt'),:encoding=>'UTF-8').strip
    FileUtils.mkdir_p(dest)
    FileUtils.cp(path,File.join(dest,'UBS_CC_HA1_SketchUp2017.skp'))
    File.write(File.join(BASE,'finalizacao.json'),JSON.pretty_generate({:saved=>true,:bytes=>File.size(path),:scene_count=>@model.pages.length,:destino=>dest,:reparo_inicial=>'CEdge354564 comprimento nulo removida pelo verificador nativo; demais verificacoes apos reabertura'}))
    puts 'FINALIZADO E COPIADO: '+File.join(dest,'UBS_CC_HA1_SketchUp2017.skp')
    true
  rescue Exception=>e
    @model.abort_operation rescue nil
    File.write(File.join(BASE,'ERRO_FINALIZACAO.txt'),e.message+"\n"+e.backtrace.join("\n"))
    puts e.message;puts e.backtrace;false
  end
end
EstudoUBSCC.finalizar
