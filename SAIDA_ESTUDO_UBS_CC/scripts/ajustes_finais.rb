# encoding: UTF-8
require 'json'
module EstudoUBSCC
  def ajustes_finais
    @model=Sketchup.active_model
    @root=@model.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
    @ink=@model.materials['Tinta desenho']
    site=@root.entities.grep(Sketchup::Group).find{|g|g.name.start_with?('Terreno hipotetico')}
    @model.start_operation('Soleiras niveladas e identificacoes legiveis',true)
    # Base gráfica externa aproximada ao piso, sem degrau intencional de 6cm.
    # O levantamento e o projeto de drenagem ainda definirão as cotas definitivas.
    site.entities.grep(Sketchup::Group).each do |g|
      next unless g.name.start_with?('Plataforma terreno','Jardim e rota','Faixa de servico','Reserva expansao','Reserva baia','Rota externa')
      target=g.name.start_with?('Plataforma terreno') ? -0.002 : -0.001
      shift=target.m-g.bounds.max.z
      g.transform!(Geom::Transformation.translation([0,0,shift]))
      g.set_attribute('Implantacao','nivel_representativo_m',target)
      g.set_attribute('Implantacao','premissa','Piso externo aproximado ao interno sem degrau intencional; cotas reais e drenagem pendentes')
    end
    [['C06',21.9,8.4,2.9,0.6,"C06 | 8.64 m2\nVEST. BARREIRA"],['C07',21.3,10.5,1.9,0.6,"C07 | 4.84 m2\nWC EQUIPE"],['U17',9.5,24.5,2.1,0.75,"U17 | 13.78 m2\nVEST./SANITARIO\nEQUIPE"]].each do |code,x,y,w,h,label|
      r=@root.entities.grep(Sketchup::Group).find{|g|g.get_attribute('Ambiente','codigo')==code}
      r.entities.grep(Sketchup::Group).select{|g|g.name=='Identificacao '+code || g.name=='Fundo identificacao '+code}.each{|g|g.erase!}
      mm=@model.materials['Piso_'+r.get_attribute('Ambiente','setor')]
      box(r.entities,'Fundo identificacao '+code,'Nomes_areas',x-w/2.0,y-h/2.0,1.135,w,h,0.002,mm)
      text(r.entities,'Identificacao '+code,label,x,y,1.14,0.13,'Nomes_areas')
    end
    @model.commit_operation
    @model.options['PageOptions']['ShowTransition']=false
    @model.pages.each do |pg|
      @model.pages.selected_page=pg
      old=pg.camera
      cam=Sketchup::Camera.new(old.eye,old.target,old.up,old.perspective?)
      cam.height=old.height unless old.perspective?
      cam.aspect_ratio=0.0
      @model.active_view.camera=cam
      pg.update(1)
    end
    @model.pages.selected_page=@model.pages[0]
    dest=File.read(File.join(BASE,'destino.txt'),:encoding=>'UTF-8').strip
    path=File.join(dest,'UBS_CC_HA1_SketchUp2017.skp')
    raise 'Falha ao salvar ajustes' unless @model.save(path,Sketchup::Model::VERSION_2017)
    raise 'Falha ao reabrir ajustes' unless Sketchup.open_file(path)
    @model=Sketchup.active_model
    report=JSON.parse(File.read(File.join(dest,'VALIDACAO_REABERTURA.json'),:encoding=>'UTF-8'))
    report['reaberto_apos_ajustes']=true
    report['bytes_skp']=File.size(path)
    report['niveis_externos']='Representação nivelada ao piso interno, sem degrau intencional; microdiferença gráfica de 1mm para evitar faces sobrepostas. Levantamento/drenagem pendentes.'
    File.write(File.join(dest,'VALIDACAO_REABERTURA.json'),JSON.pretty_generate(report))
    puts 'AJUSTES FINAIS SALVOS E REABERTOS'
    SKETCHUP_CONSOLE.hide
    true
  rescue Exception=>e
    File.write(File.join(BASE,'ERRO_AJUSTES.txt'),e.message+"\n"+e.backtrace.join("\n"))
    puts e.message;puts e.backtrace;false
  end
end
EstudoUBSCC.ajustes_finais
