# encoding: UTF-8
require 'json'
module CorrigirEsperas
  DATA_JSON = %q|[{"codigo": "U01-A1", "ambiente": "U01", "ativo": true, "original": {"x": 0.4, "y": 3.2}, "x": 0.3, "y": 3.2, "w": 0.48, "h": 0.48, "angulo_graus": 90, "olhar": "+X", "decisao": "Posicionado junto à parede para orientar a espera"}, {"codigo": "U01-A2", "ambiente": "U01", "ativo": true, "original": {"x": 1.0, "y": 3.2}, "x": 0.3, "y": 3.82, "w": 0.48, "h": 0.48, "angulo_graus": 90, "olhar": "+X", "decisao": "Posicionado junto à parede para orientar a espera"}, {"codigo": "U01-A3", "ambiente": "U01", "ativo": true, "original": {"x": 1.6, "y": 3.2}, "x": 0.3, "y": 4.44, "w": 0.48, "h": 0.48, "angulo_graus": 90, "olhar": "+X", "decisao": "Posicionado junto à parede para orientar a espera"}, {"codigo": "U01-A4", "ambiente": "U01", "ativo": false, "original": {"x": 2.1999999999999997, "y": 3.2}, "x": null, "y": null, "w": 0.48, "h": 0.48, "angulo_graus": null, "olhar": null, "decisao": "Ocultado para preservar acesso e circulação; mantido no modelo e inventário"}, {"codigo": "U01-A5", "ambiente": "U01", "ativo": false, "original": {"x": 0.4, "y": 3.9000000000000004}, "x": null, "y": null, "w": 0.48, "h": 0.48, "angulo_graus": null, "olhar": null, "decisao": "Ocultado para preservar acesso e circulação; mantido no modelo e inventário"}, {"codigo": "U01-A6", "ambiente": "U01", "ativo": false, "original": {"x": 1.0, "y": 3.9000000000000004}, "x": null, "y": null, "w": 0.48, "h": 0.48, "angulo_graus": null, "olhar": null, "decisao": "Ocultado para preservar acesso e circulação; mantido no modelo e inventário"}, {"codigo": "U01-A7", "ambiente": "U01", "ativo": false, "original": {"x": 1.6, "y": 3.9000000000000004}, "x": null, "y": null, "w": 0.48, "h": 0.48, "angulo_graus": null, "olhar": null, "decisao": "Ocultado para preservar acesso e circulação; mantido no modelo e inventário"}, {"codigo": "U01-A8", "ambiente": "U01", "ativo": false, "original": {"x": 2.1999999999999997, "y": 3.9000000000000004}, "x": null, "y": null, "w": 0.48, "h": 0.48, "angulo_graus": null, "olhar": null, "decisao": "Ocultado para preservar acesso e circulação; mantido no modelo e inventário"}, {"codigo": "C01-A1", "ambiente": "C01", "ativo": true, "original": {"x": 16.4, "y": 0.4}, "x": 16.3, "y": 0.35, "w": 0.48, "h": 0.48, "angulo_graus": 90, "olhar": "+X", "decisao": "Posicionado junto à parede para orientar a espera"}, {"codigo": "C01-A2", "ambiente": "C01", "ativo": true, "original": {"x": 17.0, "y": 0.4}, "x": 16.3, "y": 0.91, "w": 0.48, "h": 0.48, "angulo_graus": 90, "olhar": "+X", "decisao": "Posicionado junto à parede para orientar a espera"}, {"codigo": "C01-A3", "ambiente": "C01", "ativo": true, "original": {"x": 17.599999999999998, "y": 0.4}, "x": 16.3, "y": 1.47, "w": 0.48, "h": 0.48, "angulo_graus": 90, "olhar": "+X", "decisao": "Posicionado junto à parede para orientar a espera"}, {"codigo": "C01-A4", "ambiente": "C01", "ativo": true, "original": {"x": 18.2, "y": 0.4}, "x": 16.3, "y": 2.03, "w": 0.48, "h": 0.48, "angulo_graus": 90, "olhar": "+X", "decisao": "Posicionado junto à parede para orientar a espera"}, {"codigo": "C01-A5", "ambiente": "C01", "ativo": true, "original": {"x": 16.4, "y": 1.1}, "x": 16.3, "y": 2.59, "w": 0.48, "h": 0.48, "angulo_graus": 90, "olhar": "+X", "decisao": "Posicionado junto à parede para orientar a espera"}, {"codigo": "C01-A6", "ambiente": "C01", "ativo": true, "original": {"x": 17.0, "y": 1.1}, "x": 16.9, "y": 4.22, "w": 0.48, "h": 0.48, "angulo_graus": 0, "olhar": "-Y", "decisao": "Posicionado junto à parede para orientar a espera"}, {"codigo": "C01-A7", "ambiente": "C01", "ativo": true, "original": {"x": 17.599999999999998, "y": 1.1}, "x": 17.48, "y": 4.22, "w": 0.48, "h": 0.48, "angulo_graus": 0, "olhar": "-Y", "decisao": "Posicionado junto à parede para orientar a espera"}, {"codigo": "C01-A8", "ambiente": "C01", "ativo": true, "original": {"x": 18.2, "y": 1.1}, "x": 18.06, "y": 4.22, "w": 0.48, "h": 0.48, "angulo_graus": 0, "olhar": "-Y", "decisao": "Posicionado junto à parede para orientar a espera"}]|
  def self.aplicar(model)
    entries=JSON.parse(DATA_JSON)
    found={}; novos={}
    walk=lambda do |entities|
      entities.grep(Sketchup::Group).each do |g|
        code=g.get_attribute('Equipamento','codigo')
        found[code]=g if code && entries.any?{|e|e['codigo']==code}
        found[code]=g if code=='U01-BAL'
        nid=g.get_attribute('MobiliarioV04','id')
        novos[nid]=g if nid
        walk.call(g.entities)
      end
    end
    walk.call(model.entities)
    missing=entries.map{|e|e['codigo']}.reject{|c|found[c]}
    missing << 'U01-BAL' unless found['U01-BAL']
    ['U16-M01','U16-M02','C04-M01'].each{|c| missing << c unless novos[c]}
    raise 'Assentos ausentes: '+missing.join(', ') unless missing.empty?
    model.start_operation('Corrigir esperas',true)
    begin
      retired=model.layers['V04_Assentos_retirados'] || model.layers.add('V04_Assentos_retirados')
      retired.visible=false
      entries.each do |e|
        g=found[e['codigo']]
        next if g.get_attribute('LayoutEsperaV04','aplicado')
        if e['ativo']
          ox=e['original']['x']+5.0+0.24; oy=e['original']['y']+7.0+0.24
          nx=e['x']+5.0+0.24; ny=e['y']+7.0+0.24
          rotation=Geom::Transformation.rotation(Geom::Point3d.new(ox.m,oy.m,0),Z_AXIS,e['angulo_graus'].degrees)
          move=Geom::Transformation.translation(Geom::Vector3d.new((nx-ox).m,(ny-oy).m,0))
          g.transform!(move*rotation)
          g.set_attribute('Equipamento','x',e['x']); g.set_attribute('Equipamento','y',e['y'])
          g.hidden=false
        else
          g.hidden=true; g.layer=retired
          g.set_attribute('Equipamento','status','RETIRADO')
        end
        g.set_attribute('LayoutEsperaV04','aplicado',true)
        g.set_attribute('LayoutEsperaV04','ativo',e['ativo'])
        g.set_attribute('LayoutEsperaV04','orientacao',e['olhar'].to_s)
        g.set_attribute('LayoutEsperaV04','justificativa',e['decisao'])
      end
      bal=found['U01-BAL']
      unless bal.get_attribute('LayoutEsperaV04','aplicado')
        origin=Geom::Point3d.new(9.7.m,10.4.m,0)
        scale=Geom::Transformation.scaling(origin,0.65/1.4,0.80/0.65,1.0)
        shift=Geom::Transformation.translation(Geom::Vector3d.new(0,0.8.m,0))
        bal.transform!(shift*scale)
        {'x'=>4.7,'y'=>4.2,'w'=>0.65,'h'=>0.80}.each{|k,v|bal.set_attribute('Equipamento',k,v)}
        bal.set_attribute('LayoutEsperaV04','aplicado',true)
        bal.set_attribute('LayoutEsperaV04','hipotese','Balcão compacto; acessibilidade e operação a validar')
      end
      ['U16-M01','U16-M02'].each do |id|
        g=novos[id]; next if g.get_attribute('LayoutEsperaV04','ajustado')
        x=g.get_attribute('MobiliarioV04','x').to_f+5.24; y=g.get_attribute('MobiliarioV04','y').to_f+7.24
        g.transform!(Geom::Transformation.rotation(Geom::Point3d.new(x.m,y.m,0),Z_AXIS,90.degrees))
        g.set_attribute('LayoutEsperaV04','ajustado',true); g.set_attribute('LayoutEsperaV04','orientacao','+X')
      end
      g=novos['C04-M01']
      unless g.get_attribute('LayoutEsperaV04','ajustado')
        dx=33.0-g.get_attribute('MobiliarioV04','x').to_f
        g.transform!(Geom::Transformation.translation(Geom::Vector3d.new(dx.m,0,0)))
        g.set_attribute('MobiliarioV04','x',33.0); g.set_attribute('LayoutEsperaV04','ajustado',true)
      end
      unless model.get_attribute('LayoutEsperaV04','cadeira_staff')
        tag=model.layers['Mobiliario_V04'] || model.layers.add('Mobiliario_V04')
        g=model.entities.add_group; g.name='U01-M01 Cadeira equipe recepção'; g.layer=tag
        {'id'=>'U01-M01','ambiente'=>'U01','nome'=>'Cadeira equipe recepção','tipo'=>'chair','x'=>5.5,'y'=>4.3,'w'=>0.48,'h'=>0.48,'altura'=>0.85,'fonte'=>'Hipótese funcional; operação e ergonomia a validar'}.each{|k,v|g.set_attribute('MobiliarioV04',k,v)}
        structure=model.materials['V04 estrutura']; upholstery=model.materials['V04 estofado']
        make=lambda do |xx,yy,zz,ww,dd,hh,material|
          part=g.entities.add_group; part.layer=tag
          face=part.entities.add_face([[xx,yy,zz],[xx+ww,yy,zz],[xx+ww,yy+dd,zz],[xx,yy+dd,zz]].map{|p|Geom::Point3d.new(p[0].m,p[1].m,p[2].m)})
          if face; face.reverse! if face.normal.z<0; face.pushpull(hh.m); end
          part.entities.grep(Sketchup::Face).each{|f|f.material=material;f.back_material=material}; part.material=material
        end
        x=10.5;y=11.3;w=0.48;d=0.48
        [x+0.04,x+w-0.08].each{|xx|[y+0.04,y+d-0.08].each{|yy|make.call(xx,yy,0.03,0.04,0.04,0.38,structure)}}
        make.call(x,y,0.41,w,d,0.06,upholstery);make.call(x,y+d-0.05,0.47,w,0.05,0.38,upholstery)
        g.transform!(Geom::Transformation.rotation(Geom::Point3d.new((x+0.24).m,(y+0.24).m,0),Z_AXIS,-90.degrees))
        g.set_attribute('LayoutEsperaV04','orientacao','-X')
        model.set_attribute('LayoutEsperaV04','cadeira_staff',true)
      end
      model.commit_operation
    rescue Exception => ex
      model.abort_operation
      raise ex
    end
    entries.count{|e|e['ativo']}
  end
end
