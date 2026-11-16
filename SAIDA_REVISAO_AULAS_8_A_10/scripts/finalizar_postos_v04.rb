# encoding: UTF-8
require 'json'
out=File.dirname(File.dirname(__FILE__))
m=Sketchup.active_model
load File.join(out,'scripts','postos_consulta.rb')
PostosConsulta.aplicar(m)
m.pages.selected_page=m.pages.find{|p|p.name=='V04_08_ESPERA_APS_CORRIGIDA'}
path=m.path
raise 'Falha salvar postos' unless m.save(path,Sketchup::Model::VERSION_2017)
raise 'Falha reabertura postos' unless Sketchup.open_file(path)
m=Sketchup.active_model
counts=Hash.new(0);retired=[]
walk=lambda{|ents|ents.grep(Sketchup::Group).each{|g|
 ['Ambiente','Equipamento','Porta','Janela','Infraestrutura','MobiliarioV04','ReservaV04'].each{|k|counts[k]+=1 if g.attribute_dictionary(k,false)}
 retired<<g.get_attribute('Equipamento','codigo') if g.get_attribute('Equipamento','status')=='RETIRADO'
 walk.call(g.entities)
}}
walk.call(m.entities)
postos=JSON.parse(File.read(File.join(out,'postos_consulta.json'),:encoding=>'UTF-8'))['consultorios'].select{|x|x['aprovado_geometria']}
raise 'Contagens novas divergentes' unless counts['MobiliarioV04']==23+postos.length && counts['Equipamento']==118 && retired.length==5
r=JSON.parse(File.read(File.join(out,'VALIDACAO_REABERTURA_V04.json')))
r['contagens']=counts;r['bytes']=File.size(path);r['postos_profissionais_adicionados']=postos.map{|x|x['ambiente']};r['reabertura_final_postos']=true
File.write(File.join(out,'VALIDACAO_REABERTURA_V04.json'),JSON.pretty_generate(r))
SKETCHUP_CONSOLE.hide
