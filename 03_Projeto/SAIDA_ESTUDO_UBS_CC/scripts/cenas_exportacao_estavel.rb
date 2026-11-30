# encoding: UTF-8
require 'json'
module EstudoUBSCC
  def cam_estavel(cx,cy,height,iso=false)
    if iso
      c=Sketchup::Camera.new(p3(57,-40,55),p3(17.4,14.5,0.7),[0,0,1],false)
    else
      c=Sketchup::Camera.new(p3(cx,cy,80),p3(cx,cy,0),[0,1,0],false)
    end
    c.height=height.m;c.aspect_ratio=0.0;@model.active_view.camera=c
  end
  def estado_cena(i)
    layer('Paredes_altas',i==5);layer('Fluxos',i==2);layer('Infra_reservas',i==4)
    layer('Implantacao',i==0 || i==2 || i==5);layer('Cotas',i==0 || i==3)
    layer('Nomes_areas',i!=5);layer('Coberturas_reserva',false)
    configs=[[17.4,14.5,46],[17.4,14.5,34],[17.4,14.5,43],[25.4,14.5,32],[25.4,14.5,32],[17.4,14.5,47],[25.4,18.2,24]]
    a=configs[i];cam_estavel(a[0],a[1],a[2],i==5)
  end
  def export_proximo
    if @export_i>=@export_jobs.length
      estado_cena(0)
      @model.pages.selected_page=@model.pages[0]
      @model.active_view.refresh
      File.write(File.join(@dest,'EXPORTACOES_NATIVAS.json'),JSON.pretty_generate(@export_results))
      puts 'EXPORTACOES ESTAVEIS CONCLUIDAS'
      return
    end
    i,name=@export_jobs[@export_i]
    estado_cena(i)
    @model.active_view.refresh
    UI.start_timer(0.7,false) do
      w=3000;h=(w.to_f*@model.active_view.vpheight/@model.active_view.vpwidth).round
      fn=File.join(@dest,name)
      ok=@model.active_view.write_image(:filename=>fn,:width=>w,:height=>h,:antialias=>true,:transparent=>false)
      @export_results<<{:nome=>name,:resultado=>ok,:width=>w,:height=>h,:bytes=>File.size(fn),:cena=>i+1,:camera_perspectiva=>@model.active_view.camera.perspective?}
      @export_i+=1
      UI.start_timer(0.3,false){export_proximo}
    end
  end
  def preparar_cenas_estaveis
    @model=Sketchup.active_model
    @data=JSON.parse(File.read(File.join(BASE,'dados.json'),:encoding=>'UTF-8'))
    @root=@model.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
    @dest=File.read(File.join(BASE,'destino.txt'),:encoding=>'UTF-8').strip
    @model.options['PageOptions']['ShowTransition']=false
    @model.options['PageOptions']['TransitionTime']=0.0
    @model.shadow_info['DisplayShadows']=false
    @model.shadow_info['UseSunForAllShading']=false
    @model.shadow_info['Light']=60
    @model.shadow_info['Dark']=25
    @ink=@model.materials['Tinta desenho']
    @model.start_operation('Cenas consistentes e aberturas abertas',true)
    dg=@root.entities.grep(Sketchup::Group).find{|g|g.name.start_with?('Portas -')}
    @data['portas'].select{|p|p['tipo']=='open'}.each do |p|
      next if dg.entities.grep(Sketchup::Group).any?{|g|g.get_attribute('Porta','codigo')==p['codigo']}
      g=group(dg.entities,p['codigo']+' abertura sem folha','Portas_Janelas')
      p.each{|k,v|g.set_attribute('Porta',k,v)}
      x,y,w=p.values_at('x','y','vao_livre')
      if p['eixo']=='h';line(g.entities,[x-w/2.0,y,0.02],[x+w/2.0,y,0.02])
      else;line(g.entities,[x,y-w/2.0,0.02],[x,y+w/2.0,0.02]);end
    end
    {'Piso_UBS'=>[164,202,210],'Piso_CC_publico'=>[210,188,157],'Piso_CC'=>[177,179,216],'Piso_CME'=>[158,199,160],'Piso_Servico'=>[213,173,156],'Piso_Circulacao'=>[222,215,195],'Piso_Tecnico'=>[180,185,190]}.each{|name,rgb|@model.materials[name].color=Sketchup::Color.new(*rgb)}
    @model.commit_operation
    @model.rendering_options['RenderMode']=2;@model.rendering_options['Texture']=false
    @model.rendering_options['DrawGround']=false;@model.rendering_options['DrawHorizon']=false;@model.rendering_options['DisplaySketchAxes']=false
    @model.rendering_options['BackgroundColor']=Sketchup::Color.new(255,255,255)
    @model.styles.update_selected_style
    @model.pages.each_with_index do |pg,i|
      pg.use_rendering_options=false
      @model.pages.selected_page=pg
      estado_cena(i)
      pg.use_camera=true;pg.use_hidden_layers=true;pg.update
    end
    @model.pages.selected_page=@model.pages[0];estado_cena(0);@model.pages[0].update
    final=File.join(@dest,'UBS_CC_HA1_SketchUp2017.skp')
    raise 'Falha ao salvar cenas' unless @model.save(final,Sketchup::Model::VERSION_2017)
    raise 'Falha ao reabrir cenas' unless Sketchup.open_file(final)
    @model=Sketchup.active_model;@root=@model.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
    count=[];walk(@root.entities){|e|count<<e.get_attribute('Porta','codigo') if e.is_a?(Sketchup::Group) && e.get_attribute('Porta','codigo')}
    raise 'Contagem de aberturas' unless count.length==56
    report=JSON.parse(File.read(File.join(@dest,'VALIDACAO_REABERTURA.json'),:encoding=>'UTF-8'))
    report['portas_aberturas']=count.length;report['bytes_skp']=File.size(final);report['cenas_sem_transicao']=true;report['camera_sem_aspecto_fixo']=true
    File.write(File.join(@dest,'VALIDACAO_REABERTURA.json'),JSON.pretty_generate(report))
    @export_jobs=[[0,'MODELO_PLANTA_GERAL.png'],[2,'MODELO_FLUXOS.png'],[3,'MODELO_BLOCO_CC_CME.png'],[5,'MODELO_VOLUMETRIA.png'],[6,'MODELO_CIRURGIA_RPA_CME_AMPLIADA.png']]
    @export_results=[];@export_i=0
    SKETCHUP_CONSOLE.hide
    UI.start_timer(0.5,false){export_proximo}
    true
  rescue Exception=>e
    File.write(File.join(BASE,'ERRO_CENAS.txt'),e.message+"\n"+e.backtrace.join("\n"))
    puts e.message;puts e.backtrace;false
  end
end
EstudoUBSCC.preparar_cenas_estaveis
