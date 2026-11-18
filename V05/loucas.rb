# encoding: UTF-8
module EstudoUBSCC
  # As dimensões do cadastro delimitam a projeção final, já orientada.
  def mob_v05(group, item)
    angle=item['angulo_graus'].to_f
    x,y,w,h=item.values_at('x','y','w','h')
    cx=x+w/2.0; cy=y+h/2.0
    native=item.dup
    if (angle.abs%180-90).abs<0.001
      native.merge!('x'=>cx-h/2.0,'y'=>cy-w/2.0,'w'=>h,'h'=>w)
    end

    xx,yy,ww,hh,z=native.values_at('x','y','w','h','altura')
    matmetal=mat('Ferragens V05','#889FA1')
    case item['tipo']
    when 'toilet'
      porcelain=mat('Louça sanitária V05','#F4F6F2')
      body=group.entities.add_group
      body.name='Bacia cerâmica com cavidade e pé apoiado no piso'
      levels=[[0,0.29,0.27],[0.10,0.27,0.24],[0.30,0.44,0.38],[0.405,0.48,0.39],[0.425,0.47,0.38],[0.425,0.34,0.28],[0.36,0.32,0.26],[0.235,0.12,0.12]]
      rings=levels.map{|zz,rx,ry|(0...32).map{|i|a=2*Math::PI*i/32;p3(cx+ww*rx*Math.cos(a),yy+hh*0.42+hh*ry*Math.sin(a),zz)}}
      rings.each_cons(2){|a,b|32.times{|i|j=(i+1)%32;[[a[i],a[j],b[j]],[a[i],b[j],b[i]]].each{|tri|f=body.entities.add_face(tri);if f;f.material=porcelain;f.back_material=porcelain;end}}}
      [rings.first,rings.last].each{|r|f=body.entities.add_face(r);f.material=porcelain;f.back_material=porcelain if f}
      body.entities.grep(Sketchup::Edge).each{|edge|if edge.faces.size==2 && edge.faces[0].normal.dot(edge.faces[1].normal)>0.85;edge.soft=true;edge.smooth=true;end}
      box(group.entities,'Caixa acoplada','Mobiliario',xx+0.025,yy+hh-0.14,0.36,ww-0.05,0.14,0.40,porcelain)
      box(group.entities,'Acionamento','Mobiliario',cx-0.023,yy+hh-0.09,0.76,0.046,0.035,0.004,matmetal)
    when 'grabbar'
      box(group.entities,'Barra de apoio','Mobiliario',xx,yy,item.fetch('cota_base',0.72),ww,hh,0.05,matmetal)
      # Fixações entre a barra e a parede limítrofe mais próxima.
      room=@data['ambientes'].find{|r|r['codigo']==item['ambiente']}
      if ww<hh
        left=(xx-room['x']).abs < (room['x']+room['w']-xx-ww).abs
        wx=left ? room['x'] : room['x']+room['w']
        [0.15,0.85].each{|f|box(group.entities,'Fixação à parede','Mobiliario',[xx+ww/2,wx].min,yy+hh*f,0.73,(xx+ww/2-wx).abs,0.028,0.028,matmetal)}
      else
        wy=(yy-room['y']).abs < (room['y']+room['h']-yy-hh).abs ? room['y'] : room['y']+room['h']
        [0.15,0.85].each{|f|box(group.entities,'Fixação à parede','Mobiliario',xx+ww*f,[yy+hh/2,wy].min,0.73,0.028,(yy+hh/2-wy).abs,0.028,matmetal)}
      end
    when 'cart','screen'
      [0.14,0.86].each{|fx|[0.2,0.8].each{|fy|box(group.entities,'Rodízio','Mobiliario',xx+ww*fx-0.02,yy+hh*fy-0.02,0,0.04,0.04,0.10,matmetal)}}
      box(group.entities,item['nome'],'Mobiliario',xx,yy,0.10,ww,hh,z-0.10,mat('Laminado lavável','#DFE8E4'))
    when 'monitor'
      box(group.entities,'Base do monitor','Mobiliario',xx,yy,0,ww,hh,0.05,matmetal)
      box(group.entities,'Coluna','Mobiliario',cx-0.025,cy-0.025,0.05,0.05,0.05,z-0.28,matmetal)
      box(group.entities,'Visor','Mobiliario',xx,cy-0.04,z-0.25,ww,0.08,0.25,mat('Tela clínica','#324652'))
    else
      mob_parts(group,native)
    end
    if item['tipo']=='sink'
      depth=(item['nome'].downcase =~ /tanque|despejo/) ? 0.28 : 0.14
      # Duas mãos-francesas unem a cuba à face de fundo indicada no cadastro.
      gap=item['distancia_fundo_parede_m'].to_f
      [0.17,0.83].each do |f|
        px=xx+ww*f-0.018
        box(group.entities,'Suporte horizontal de cuba','Mobiliario',px,yy+0.08,z-depth-0.035,0.036,hh-0.08+gap,0.035,matmetal)
        box(group.entities,'Chapa de fixação na parede','Mobiliario',px,yy+hh+gap-0.025,z-depth-0.15,0.036,0.025,0.15,matmetal)
      end
      box(group.entities,'Descarga da cuba','Mobiliario',xx+ww*0.5-0.02,yy+hh*0.54,z-depth-0.13,0.04,0.04,0.13,matmetal)
      box(group.entities,'Retorno de esgoto à parede','Mobiliario',xx+ww*0.5-0.02,yy+hh*0.54,z-depth-0.14,0.04,hh*0.46+gap,0.04,matmetal)
    end
    if ['C10-AN','C08-AN','C11-EM','C10-BIS','M03-LAV','M02-AUT','T03-GAS'].include?(item['codigo']) || item['tipo']=='cabinet'
      floor=group.bounds.min.z.to_m
      if floor>0.001
        [0.20,0.80].each{|fx|[0.25,0.75].each{|fy|box(group.entities,'Apoio ao piso','Mobiliario',xx+ww*fx-0.035,yy+hh*fy-0.035,0,0.07,0.07,floor,matmetal)}}
      end
    end
    group.entities.grep(Sketchup::Group).each do |part|
      bb=part.bounds
      next unless (bb.min.z.to_m-0.03).abs<0.001 && bb.width>0 && bb.height>0
      box(group.entities,'Contato com piso '+part.name,'Mobiliario',bb.min.x.to_m-5,bb.min.y.to_m-7,0,bb.width.to_m,bb.height.to_m,0.03,part.material || matmetal)
    end
    group.transform!(Geom::Transformation.rotation(p3(cx,cy,0),Z_AXIS,angle.degrees)) unless angle==0
  end
end

