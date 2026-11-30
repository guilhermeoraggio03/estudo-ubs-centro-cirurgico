# encoding: UTF-8
module EstudoUBSCC
  def proxima_exportacao
    if @exps.empty?
      @model.pages.selected_page=@model.pages.find{|p|p.name=='08_3D_EXTERIOR_GERAL'}
      File.write(File.join(FINAL3D,'EXPORTACOES_3D.json'),JSON.pretty_generate(@expresults))
      return
    end
    name=@exps.shift
    @model.pages.selected_page=@model.pages.find{|p|p.name==name}
    @model.active_view.refresh
    UI.start_timer(1.2,false) do
      out=File.join(FINAL3D,'vistas_3d',name+'.png')
      ok=@model.active_view.write_image(out)
      @expresults<<{:cena=>name,:ok=>ok,:bytes=>File.size(out)}
      File.write(File.join(FINAL3D,'EXPORTACOES_3D.json'),JSON.pretty_generate(@expresults))
      UI.start_timer(0.6,false){proxima_exportacao}
    end
  end
  def exportar_todas
    @model=Sketchup.active_model;@exps=@model.pages.map{|p|p.name}.reject{|n|n.start_with?('06_')};@expresults=[]
    FileUtils.mkdir_p(File.join(FINAL3D,'vistas_3d'))
    SKETCHUP_CONSOLE.hide
    proxima_exportacao
  end
end
EstudoUBSCC.exportar_todas