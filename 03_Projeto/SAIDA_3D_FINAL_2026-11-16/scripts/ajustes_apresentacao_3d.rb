# encoding: UTF-8
module EstudoUBSCC
  def ajustes_apresentacao
    @model=Sketchup.active_model
    @root=@model.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
    @model.start_operation('Vistas de corte e liberar rota de servico',true)
    # Os apoios norte são retirados da passagem: marquise em balanço conceitual,
    # dimensionamento estrutural posterior. Nenhuma área de cobertura adicionada.
    roofg=@root.entities.grep(Sketchup::Group).find{|g|g.name.start_with?('Coberturas completas')}
    roofg.entities.grep(Sketchup::Group).each do |g|
      g.entities.grep(Sketchup::Group).select{|q|q.name=='Apoio marquise fora dos vaos'}.each{|q|q.erase!}
    end
    dgroup=@root.entities.grep(Sketchup::Group).find{|g|g.name.start_with?('Portas -')}
    @model.layers.add('2D_Giros') unless @model.layers['2D_Giros']
    dgroup.entities.grep(Sketchup::Group).each do |g|
      next unless g.get_attribute('Porta','codigo')
      es=g.entities.grep(Sketchup::Edge)
      next if es.empty?
      # Curvas de giro são indicação da planta, não parte da folha física.
      gg=g.entities.add_group(es);gg.name='Indicacao 2D de giro/acesso';gg.layer=@model.layers['2D_Giros']
    end
    site=@root.entities.grep(Sketchup::Group).find{|g|g.name.start_with?('Terreno hipotetico')}
    @model.layers.add('2D_Anotacoes_terreno') unless @model.layers['2D_Anotacoes_terreno']
    site.entities.grep(Sketchup::Group).select{|g|['Norte','Reserva','Alerta'].include?(g.name)}.each{|g|g.layer=@model.layers['2D_Anotacoes_terreno']}
    @model.commit_operation
    @model.pages.each do |pg|
      @model.pages.selected_page=pg
      is3d=pg.name.match(/^(06_|08_|09_|10_|11_|12_|13_|14_|15_)/)
      layer('2D_Giros',!is3d);layer('2D_Anotacoes_terreno',!is3d)
      pg.update
    end
    pg=@model.pages.find{|p|p.name=='13_3D_SALA_CIRURGICA'}
    @model.pages.selected_page=pg
    modo_3d(false,false);layer('3D_Paredes',false);layer('Paredes_planta',true)
    cam=Sketchup::Camera.new(p3(35,9,16),p3(29.5,17,0.8),[0,0,1],false);cam.height=10.8.m;@model.active_view.camera=cam
    pg.name='13_3D_CIRURGIA_CORTE_110';pg.update
    [[14,'RPA',[27,9,20],[20,17.1,0.7],13.0],[15,'CME',[30,17,25],[20,24.5,0.7],15.0]].each do |n,label,eye,target,h|
      camera3d(eye,target,h,format('%02d_3D_%s_CORTE_110',n,label),false,false)
      layer('3D_Paredes',false);layer('Paredes_planta',true);layer('2D_Giros',false);layer('2D_Anotacoes_terreno',false)
      @model.pages.selected_page.update
    end
    @model.pages.selected_page=@model.pages.find{|p|p.name=='08_3D_EXTERIOR_GERAL'}
    final=File.join(FINAL3D,'modelo','UNIDADE_SAUDE_HA1_3D_FINAL_2017.skp')
    raise 'Falha salvamento ajustes' unless @model.save(final,Sketchup::Model::VERSION_2017)
    raise 'Falha reabertura ajustes' unless Sketchup.open_file(final)
    @model=Sketchup.active_model
    report=JSON.parse(File.read(File.join(FINAL3D,'VALIDACAO_3D_REABERTO.json'),:encoding=>'UTF-8'))
    report['bytes']=File.size(final);report['cenas']=@model.pages.map{|p|p.name}
    report['reabertura_apos_ajustes']=true
    report['ajustes_visuais']='Cortes apresentados a1.10m; paredes completas3.80m nas vistas externas; giros separados da geometriafisica; apoios norte retirados da passagem; vao entre pilares baia3.33m sujeitoa validacao'
    File.write(File.join(FINAL3D,'VALIDACAO_3D_REABERTO.json'),JSON.pretty_generate(report))
    SKETCHUP_CONSOLE.hide
  rescue Exception=>e
    @model.abort_operation rescue nil
    File.write(File.join(FINAL3D,'ERRO_AJUSTES_3D.txt'),e.message+"\n"+e.backtrace.join("\n"))
    puts e.message;puts e.backtrace
  end
end
EstudoUBSCC.ajustes_apresentacao
