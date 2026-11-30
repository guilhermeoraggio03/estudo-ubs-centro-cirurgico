require 'json'
m=Sketchup.active_model
m.start_operation('Legibilidade das reservas V03',true)
g=m.entities.grep(Sketchup::Group).find{|x|x.name=='INFRA_V03_RESERVAS_CONCEITUAIS_NAO_EQUIPAMENTOS'}
g.entities.grep(Sketchup::Text).each{|x|x.erase!}
p=lambda{|x,y,z|Geom::Point3d.new((x+5).m,(y+7).m,z.m)}
g.entities.grep(Sketchup::Edge).each{|e|e.material=Sketchup::Color.new(210,80,30)}
[['RT-APS',6.9,16],['RT-CC',25.2,17],['QT-C14 N/E/IT?',28,27],['MANUT. PENDENTE',28,28.2],['RESERVAS - SEM CALCULO',18,30]].each{|t,x,y|g.entities.add_text(t,p.call(x,y,3.2))}
m.commit_operation
path=m.path
raise 'save failed' unless m.save(path,Sketchup::Model::VERSION_2017)
raise 'reopen failed' unless Sketchup.open_file(path)
m=Sketchup.active_model
out=File.join(File.dirname(File.dirname(path)),'VALIDACAO_REABERTURA_V03.json')
d=JSON.parse(File.read(out));d['bytes']=File.size(path);d['rotas_legendas_revisadas']=true;File.write(out,JSON.pretty_generate(d))
SKETCHUP_CONSOLE.hide