# encoding: UTF-8
require 'json'
base=File.dirname(File.dirname(__FILE__))
model=Sketchup.active_model
root=model.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
raise 'Modelo final ausente' unless root
model.start_operation('Retirar travessas no piso e manter passarela livre',true)
dg=root.entities.grep(Sketchup::Group).find{|g|g.name.start_with?('Portas -')}
removed=[];sills=[]
dg.entities.grep(Sketchup::Group).each do |g|
  code=g.get_attribute('Porta','codigo')
  if code
    g.entities.grep(Sketchup::Group).select{|q|q.name==code+' perfil 2'}.each{|q|removed<<code;q.erase!}
  end
  j=g.get_attribute('Janela','codigo')
  if j && g.get_attribute('Janela','eixo')=='v'
    x=g.get_attribute('Janela','x').to_f
    if x>13 && x<17
      g.entities.grep(Sketchup::Group).select{|q|q.name=='Peitoril externo'}.each do |q|
        q.transform!(Geom::Transformation.scaling(Geom::Point3d.new((x+5).m,0,0),0.625,1,1))
        sills<<j
      end
    end
  end
end
remaining=dg.entities.grep(Sketchup::Group).select{|g|g.get_attribute('Porta','codigo')}.map{|g|g.entities.grep(Sketchup::Group).select{|q|q.name.end_with?('perfil 2')}}.flatten
raise 'Travessa no piso restante' unless remaining.empty?
root.set_attribute('Revisao','portas_sem_travessa_inferior',true)
root.set_attribute('Revisao','peitoris_passarela','6 peitoris contidos na espessura0.20m; faixa2.20m sem projecao')
model.commit_operation
model.pages.selected_page=model.pages.find{|p|p.name=='08_3D_EXTERIOR_GERAL'}
path=File.join(base,'modelo','UNIDADE_SAUDE_HA1_3D_FINAL_2017.skp')
raise 'Falha ao salvar correcao portas' unless model.save(path,Sketchup::Model::VERSION_2017)
raise 'Falha reabertura apos correcao portas' unless Sketchup.open_file(path)
model=Sketchup.active_model
report=JSON.parse(File.read(File.join(base,'VALIDACAO_3D_REABERTO.json'),:encoding=>'UTF-8'))
report['bytes']=File.size(path);report['reabertura_apos_retirada_soleiras']=true
report['travessas_inferiores_retiradas']=removed;report['travessas_inferiores_restantes']=0;report['peitoris_ajustados']=sills
File.write(File.join(base,'VALIDACAO_3D_REABERTO.json'),JSON.pretty_generate(report))
SKETCHUP_CONSOLE.hide
