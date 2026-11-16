# encoding: UTF-8
require 'json'
base=File.dirname(__FILE__)
load File.join(base,'biblioteca_sketchup.rb')
load File.join(base,'biblioteca_validacao.rb')
module EstudoUBSCC
  def retomar_final
    dest=File.read(File.join(BASE,'destino.txt'),:encoding=>'UTF-8').strip
    path=File.join(dest,'UBS_CC_HA1_SketchUp2017.skp')
    raise 'Reabertura inicial falhou' unless Sketchup.open_file(path)
    @model=Sketchup.active_model;@somente_validar=true
    ok=validar_exportar
    raise 'Validacao final falhou' unless ok
    @model=Sketchup.active_model
    @model.options['PageOptions']['ShowTransition']=false
    @model.options['PageOptions']['TransitionTime']=0.0
    @model.pages.selected_page=@model.pages[0]
    @model.active_view.camera.aspect_ratio=0.0
    @model.active_view.refresh
    @model.save(path,Sketchup::Model::VERSION_2017)
    report=JSON.parse(File.read(File.join(dest,'VALIDACAO_REABERTURA.json'),:encoding=>'UTF-8'))
    report['tipos_portas_conferidos']=@data['portas'].map{|p|[p['codigo'],p['tipo']]}.to_h
    report['exportacao_automatica_png']='Interrompida por BugSplat do SketchUp 2017; substituída por capturas reais de tela e pranchas vetoriais do mesmo JSON.'
    report['bytes_skp']=File.size(path)
    File.write(File.join(dest,'VALIDACAO_REABERTURA.json'),JSON.pretty_generate(report))
    puts 'ARQUIVO FINAL REABERTO E VALIDADO: '+path
    SKETCHUP_CONSOLE.hide
    true
  rescue Exception=>e
    File.write(File.join(BASE,'ERRO_RETOMADA.txt'),e.message+"\n"+e.backtrace.join("\n"))
    puts e.message;puts e.backtrace;false
  end
end
EstudoUBSCC.retomar_final
