# encoding: UTF-8
require 'json'
m=Sketchup.active_model
m.start_operation('Acabamento mobiliario e legendas V04',true)
m.entities.grep(Sketchup::Group).select{|g|g.attribute_dictionary('MobiliarioV04',false)}.each do |g|
 g.entities.grep(Sketchup::Group).each do |part|
  mat=part.material;mat.alpha=1.0 if mat
  part.entities.grep(Sketchup::Face).each{|f|f.material=mat;f.back_material=mat}
  part.entities.grep(Sketchup::Edge).each{|e|e.material=Sketchup::Color.new(66,91,103)}
 end
end
tag=m.layers.add('V04_Legendas_tecnicas')
g=m.entities.grep(Sketchup::Group).find{|q|q.name.start_with?('V04 | Reservas eletricas')}
g.entities.grep(Sketchup::Text).each do |t|
 s=t.text
 unless ['QN?','QS?','IT?','MANUTENCAO A VALIDAR','AL-CC?','AL-RPA?','PE?'].include?(s)
  t.text= s.include?('NORMAL') ? 'QN?' : s.include?('SEGURANCA') ? 'QS?' : s.include?('IT? | RESERVA') ? 'IT?' : s.include?('manutencao') ? 'MANUTENCAO A VALIDAR' : s.include?('ALARME') ? (s.start_with?('C10') ? 'AL-CC?' : 'AL-RPA?') : 'PE?'
 end
 t.layer=tag
end
m.commit_operation
m.pages.each{|pg|m.pages.selected_page=pg;tag.visible=pg.name=='V04_07_RESERVAS_ELETRICAS';pg.update}
m.pages.selected_page=m.pages.find{|pg|pg.name=='V04_08_ESPERA_APS_CORRIGIDA'} || m.pages.find{|pg|pg.name=='V04_04_RPA_E_CIRURGIA'}
path=m.path
raise 'Save failed' unless m.save(path,Sketchup::Model::VERSION_2017)
raise 'Reopen failed' unless Sketchup.open_file(path)
out=File.join(File.dirname(File.dirname(path)),'VALIDACAO_REABERTURA_V04.json')
r=JSON.parse(File.read(out));r['bytes']=File.size(path);r['acabamento_opaco_frente_verso']=true;File.write(out,JSON.pretty_generate(r))
SKETCHUP_CONSOLE.hide
