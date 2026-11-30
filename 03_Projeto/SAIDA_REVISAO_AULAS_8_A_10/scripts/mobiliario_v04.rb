# encoding: UTF-8
# Objetos hipotéticos, individuais e rastreáveis; Ruby 2.2 / SketchUp 2017.
require 'json'
module MobiliarioV04
  DATA_JSON = %q|[{"id": "U11-M01", "ambiente": "U11", "nome": "Cadeira para atividade coletiva", "tipo": "chair", "x": 1.0, "y": 25.25, "w": 0.48, "h": 0.48, "altura": 0.85, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U11-M02", "ambiente": "U11", "nome": "Cadeira para atividade coletiva", "tipo": "chair", "x": 1.75, "y": 25.25, "w": 0.48, "h": 0.48, "altura": 0.85, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U11-M03", "ambiente": "U11", "nome": "Cadeira para atividade coletiva", "tipo": "chair", "x": 2.5, "y": 25.25, "w": 0.48, "h": 0.48, "altura": 0.85, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U11-M04", "ambiente": "U11", "nome": "Cadeira para atividade coletiva", "tipo": "chair", "x": 3.25, "y": 25.25, "w": 0.48, "h": 0.48, "altura": 0.85, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U16-M01", "ambiente": "U16", "nome": "Cadeira de trabalho administrativo", "tipo": "chair", "x": 10.85, "y": 19.85, "w": 0.48, "h": 0.48, "altura": 0.85, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U16-M02", "ambiente": "U16", "nome": "Cadeira de trabalho administrativo", "tipo": "chair", "x": 10.85, "y": 20.6, "w": 0.48, "h": 0.48, "altura": 0.85, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U16-M03", "ambiente": "U16", "nome": "Armário administrativo", "tipo": "cabinet", "x": 8.6, "y": 19.85, "w": 0.8, "h": 0.4, "altura": 1.8, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U18-M01", "ambiente": "U18", "nome": "Cadeira de copa", "tipo": "chair", "x": 10.35, "y": 28.25, "w": 0.45, "h": 0.45, "altura": 0.85, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U18-M02", "ambiente": "U18", "nome": "Cadeira de copa", "tipo": "chair", "x": 11.1, "y": 28.25, "w": 0.45, "h": 0.45, "altura": 0.85, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U19-M01", "ambiente": "U19", "nome": "Estante complementar de dispensação", "tipo": "shelf", "x": 11.35, "y": 0.25, "w": 0.8, "h": 0.35, "altura": 1.8, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U21-M01", "ambiente": "U21", "nome": "Estante de almoxarifado", "tipo": "shelf", "x": 0.25, "y": 26.45, "w": 0.8, "h": 0.4, "altura": 1.8, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U21-M02", "ambiente": "U21", "nome": "Estante de almoxarifado", "tipo": "shelf", "x": 1.25, "y": 26.45, "w": 0.8, "h": 0.4, "altura": 1.8, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "C04-M01", "ambiente": "C04", "nome": "Cadeira de trabalho para registros", "tipo": "chair", "x": 32.3, "y": 1.5, "w": 0.48, "h": 0.48, "altura": 0.85, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "C04-M02", "ambiente": "C04", "nome": "Armário de registros", "tipo": "cabinet", "x": 32.05, "y": 2.25, "w": 0.7, "h": 0.4, "altura": 1.8, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "C05-M01", "ambiente": "C05", "nome": "Armário para pertences do paciente", "tipo": "cabinet", "x": 19.25, "y": 8.15, "w": 0.6, "h": 0.4, "altura": 1.5, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "C11-M01", "ambiente": "C11", "nome": "Monitor RPA em suporte móvel", "tipo": "monitor", "x": 16.5, "y": 16.8, "w": 0.35, "h": 0.35, "altura": 1.5, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "C11-M02", "ambiente": "C11", "nome": "Monitor RPA em suporte móvel", "tipo": "monitor", "x": 20.25, "y": 16.8, "w": 0.35, "h": 0.35, "altura": 1.5, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U05-M01", "ambiente": "U05", "nome": "Armário de apoio clínico", "tipo": "cabinet", "x": 1.5, "y": 5.45, "w": 0.7, "h": 0.4, "altura": 1.5, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U06-M01", "ambiente": "U06", "nome": "Armário de apoio clínico", "tipo": "cabinet", "x": 4.75, "y": 11.8, "w": 0.7, "h": 0.4, "altura": 1.5, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U09-M01", "ambiente": "U09", "nome": "Armário de apoio clínico", "tipo": "cabinet", "x": 1.25, "y": 18.2, "w": 0.7, "h": 0.4, "altura": 1.5, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U12-M01", "ambiente": "U12", "nome": "Armário de apoio clínico", "tipo": "cabinet", "x": 10.35, "y": 5.45, "w": 0.7, "h": 0.4, "altura": 1.5, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}, {"id": "U14-M01", "ambiente": "U14", "nome": "Armário de apoio clínico", "tipo": "cabinet", "x": 12.85, "y": 15.2, "w": 0.7, "h": 0.4, "altura": 1.5, "fonte": "Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo."}]|
  def self.adicionar(model)
    tag = model.layers['Mobiliario_V04'] || model.layers.add('Mobiliario_V04')
    mats = {}
    {'estrutura'=>'#AAB9BF','tampo'=>'#DED9CC','estofado'=>'#729EAE','tela'=>'#183B4C'}.each do |n,c|
      mats[n] = model.materials['V04 '+n] || model.materials.add('V04 '+n)
      mats[n].color = Sketchup::Color.new(*c[1..-1].scan(/../).map{|v|v.to_i(16)})
      mats[n].alpha = 1.0
    end
    JSON.parse(DATA_JSON).each do |o|
      g=model.entities.add_group; g.name=o['id']+' '+o['nome']; g.layer=tag
      o.each { |k,v| g.set_attribute('MobiliarioV04',k,v) }
      x=o['x']+5.0; y=o['y']+7.0; w=o['w']; d=o['h']; h=o['altura']
      make=lambda do |name,xx,yy,zz,ww,dd,hh,mat|
        part=g.entities.add_group; part.name=name; part.layer=tag
        pts=[[xx,yy,zz],[xx+ww,yy,zz],[xx+ww,yy+dd,zz],[xx,yy+dd,zz]].map{|p| Geom::Point3d.new(p[0].m,p[1].m,p[2].m)}
        face=part.entities.add_face(pts); if face; face.reverse! if face.normal.z<0; face.material=mats[mat]; face.back_material=mats[mat]; face.pushpull(hh.m); end
        part.material=mats[mat]
        part.entities.grep(Sketchup::Face).each{|f|f.material=mats[mat];f.back_material=mats[mat]}
        part.entities.grep(Sketchup::Edge).each{|edge|edge.material=Sketchup::Color.new(66,91,103)}
      end
      if o['tipo']=='chair'
        [x+0.04,x+w-0.08].each{|xx| [y+0.04,y+d-0.08].each{|yy| make.call('pé',xx,yy,0.03,0.04,0.04,0.38,'estrutura')}}
        make.call('assento',x,y,0.41,w,d,0.06,'estofado'); make.call('encosto',x,y+d-0.05,0.47,w,0.05,0.38,'estofado')
      elsif o['tipo']=='monitor'
        make.call('base',x,y,0.03,w,d,0.05,'estrutura'); make.call('haste',x+w/2-0.02,y+d/2-0.02,0.08,0.04,0.04,h-0.38,'estrutura')
        make.call('visor',x+0.03,y+d/2-0.05,h-0.30,w-0.06,0.10,0.25,'tela')
      elsif o['tipo']=='shelf'
        make.call('lateral',x,y,0.03,0.025,d,h-0.03,'estrutura'); make.call('lateral',x+w-0.025,y,0.03,0.025,d,h-0.03,'estrutura')
        5.times{|i| make.call('prateleira',x,y,0.1+i*(h-0.15)/4.0,w,d,0.025,'tampo')}
      else
        make.call('corpo',x,y,0.04,w,d,h-0.04,'tampo'); make.call('puxador',x+w*0.8,y-0.01,h*0.45,0.025,0.025,0.15,'estrutura')
      end
    end
    objects=JSON.parse(DATA_JSON); objects.length
  end
end
