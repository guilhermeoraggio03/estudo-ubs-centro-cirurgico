# encoding: UTF-8
# Geometria visual simplificada, Ruby 2.2 / SketchUp 2017.
# Mantem grupos, nomes e atributos Equipamento; nao modifica o programa.
module EstudoUBSCC
  def mob_parts(g,e)
    x=e['x'].to_f;y=e['y'].to_f;w=e['w'].to_f;d=e['h'].to_f;z=e['altura'].to_f
    typ=e['tipo'];name=e['nome'].to_s;code=e['codigo'];ents=g.entities
    metal=mat('MOB inox','#AAB9BF');white=mat('MOB ceramica','#F1F3F1')
    blue=mat('MOB estofado','#729EAE');dark=mat('MOB estrutura','#425B67')
    top=mat('MOB tampos','#DBD5C4');screen=mat('MOB tela','#183B4C')
    b=lambda{|n,xx,yy,zz,ww,dd,hh,m|box(ents,code+' '+n,'Mobiliario',xx,yy,zz,ww,dd,hh,m)}
    legs=lambda{|height|
      lx=[x+0.04,x+w-0.09];ly=[y+0.04,y+d-0.09]
      lx.each{|xx|ly.each{|yy|b.call('pe',xx,yy,0.03,0.045,0.045,[height-0.03,0.03].max,metal)}}
    }
    slab=lambda{|height,material|
      legs.call(height-0.06);b.call('tampo',x,y,height-0.06,w,d,0.06,material)
    }
    if typ=='turn' || typ=='subspace'
      # Reserva de piso: contorno discreto, sem solido elevado.
      if typ=='turn'
        ents.add_circle(p3(x+w/2.0,y+d/2.0,0.015),[0,0,1],(w/2.0).m,32).each{|edge|edge.material=mat('MOB reserva','#CAD8CF')}
      else
        [[x,y,x+w,y],[x+w,y,x+w,y+d],[x+w,y+d,x,y+d],[x,y+d,x,y]].each{|a|line(ents,[a[0],a[1],0.015],[a[2],a[3],0.015],mat('MOB reserva','#CAD8CF'))}
      end
    elsif typ=='focus'
      # O valor altura e o nivel do foco, nunca altura de extrusao desde o piso.
      cx=x+w/2.0;cy=y+d/2.0
      circle=ents.add_circle(p3(cx,cy,z-0.08),[0,0,1],([w,d].min*0.38).m,24)
      f=ents.add_face(circle);if f;f.reverse! if f.normal.z<0;f.material=white;f.pushpull(0.08.m);end
      b.call('haste',cx-0.025,cy-0.025,z,0.05,0.05,0.18,metal)
      b.call('braco',x+0.1,cy-0.03,z+0.15,w*0.65,0.06,0.06,metal)
    elsif typ=='chair'
      legs.call(0.41);b.call('assento',x,y,0.41,w,d,0.06,blue)
      b.call('encosto',x,y+d-0.055,0.47,w,0.055,0.38,blue)
    elsif typ=='toilet'
      b.call('base',x+w*0.23,y+d*0.22,0.03,w*0.54,d*0.58,0.28,white)
      b.call('bacia',x,y+0.04,0.30,w,d*0.75,0.12,white)
      b.call('assento',x+0.04,y+0.08,0.42,w-0.08,d*0.62,0.025,top)
      b.call('caixa',x+0.025,y+d-0.14,0.37,w-0.05,0.14,0.38,white)
    elsif typ=='sink'
      # Cuba formada por quatro bordas e fundo: cavidade visivel.
      rim=0.045;depth=(name.downcase.include?('tanque') || name.downcase.include?('despejo')) ? 0.28 : 0.14
      b.call('fundo cuba',x+rim,y+rim,z-depth,w-2*rim,d-2*rim,0.025,white)
      b.call('borda frente',x,y,z-depth,w,rim,depth,white)
      b.call('borda fundo',x,y+d-rim,z-depth,w,rim,depth,white)
      b.call('borda esquerda',x,y+rim,z-depth,rim,d-2*rim,depth,white)
      b.call('borda direita',x+w-rim,y+rim,z-depth,rim,d-2*rim,depth,white)
      count=(code=='C09-ESC' || name.downcase.include?('separados')) ? 2 : 1
      count.times do |i|
        tx=x+w*(i+1).to_f/(count+1).to_f
        b.call('torneira',tx-0.015,y+d-0.08,z,0.03,0.03,0.16,metal)
        b.call('bico',tx-0.015,y+d-0.17,z+0.13,0.03,0.12,0.03,metal)
      end
      # Lavatarios acessiveis ficam abertos embaixo, sem armario.
      if name.downcase.include?('separados')
        b.call('separador cubas',x+w/2.0-0.025,y,z-depth,0.05,d,depth,white)
      end
    elsif typ=='bed'
      if name.downcase.include?('poltrona') || code=='U10-OD'
        b.call('pedestal',x+w*0.30,y+d*0.25,0.03,w*0.40,d*0.45,0.36,dark)
        b.call('assento',x+0.05,y+d*0.20,0.40,w-0.10,d*0.45,0.14,blue)
        b.call('encosto reclinado',x+0.05,y+d*0.62,0.48,w-0.10,d*0.30,0.30,blue)
        b.call('apoio pernas',x+0.08,y+0.04,0.36,w-0.16,d*0.22,0.12,blue)
        [x,x+w-0.055].each{|xx|b.call('braco',xx,y+d*0.30,0.57,0.055,d*0.48,0.08,dark)}
      elsif code=='C10-MESA'
        b.call('base',x+w*0.16,y+d*0.30,0.03,w*0.68,d*0.40,0.10,metal)
        b.call('coluna',x+w*0.35,y+d*0.44,0.13,w*0.30,d*0.13,z-0.25,metal)
        3.times{|i|b.call('segmento mesa',x,y+i*d/3.0,z-0.10,w,d/3.0-0.025,0.10,blue)}
      else
        legs.call(z-0.18);b.call('estrado',x,y,z-0.18,w,d,0.07,metal)
        b.call('colchao',x+0.025,y+0.025,z-0.11,w-0.05,d-0.05,0.11,blue)
        b.call('travesseiro',x+0.06,y+d-0.38,z,w-0.12,0.30,0.055,white)
        if code.start_with?('C11')
          [x,x+w-0.025].each{|xx|b.call('grade',xx,y+0.48,z+0.03,0.025,d*0.50,0.18,metal)}
        end
      end
    elsif name.downcase.include?('estante')
      b.call('lateral',x,y,0.03,0.025,d,z-0.03,metal)
      b.call('lateral',x+w-0.025,y,0.03,0.025,d,z-0.03,metal)
      5.times{|i|b.call('prateleira',x,y,0.10+i*(z-0.15)/4.0,w,d,0.025,top)}
    elsif code=='M03-LAV' || code=='M02-AUT'
      b.call('gabinete barreira',x,y,0.08,w,d,z-0.08,metal)
      [y,y+d-0.025].each{|yy|b.call('porta processo',x+0.10,yy,0.42,w-0.20,0.025,z-0.60,dark)}
      b.call('painel',x+w*0.65,y+0.001,1.17,w*0.23,0.025,0.22,screen)
    elsif code=='C10-MON' || code=='C10-BOM'
      b.call('base suporte',x,y,0.03,w,d,0.05,metal)
      b.call('haste',x+w/2.0-0.018,y+d/2.0-0.018,0.08,0.036,0.036,z-0.35,metal)
      b.call('display',x+0.025,y+d*0.35,z-0.28,w-0.05,d*0.30,0.28,dark)
      b.call('tela',x+0.05,y+d*0.35+0.002,z-0.24,w-0.10,0.008,0.18,screen)
    elsif code=='C10-AN' || code=='C08-AN' || code=='C11-EM' || code=='C10-BIS'
      b.call('carro',x+0.025,y+0.025,0.12,w-0.05,d-0.05,z*0.63,white)
      3.times{|i|b.call('gaveta',x+0.06,y+0.019,0.24+i*z*0.14,w-0.12,0.018,0.025,dark)}
      b.call('tampo',x,y,z*0.63+0.12,w,d,0.05,metal)
      b.call('monitor',x+w*0.17,y+d*0.45,z*0.63+0.17,w*0.66,d*0.18,[z*0.22,0.12].max,dark)
      b.call('tela',x+w*0.23,y+d*0.45+0.002,z*0.63+0.20,w*0.54,0.008,[z*0.15,0.08].max,screen)
    elsif name.downcase.include?('arm') || name.downcase.include?('locker') || code=='U13-F'
      b.call('armario',x,y,0.04,w,d,z-0.04,white)
      b.call('puxador',x+w*0.82,y+0.015,z*0.45,0.025,0.025,0.18,metal)
      if w>0.7;line(ents,[x+w/2.0,y+0.001,0.08],[x+w/2.0,y+0.001,z-0.05],dark);end
    elsif code=='T01-CP' || code=='T03-GAS'
      # Reservas tecnicas de forma reconhecivel, sem escolher fabricante.
      n=code=='T03-GAS' ? 4 : 2
      n.times do |i|
        ww=w/n.to_f*0.70;xx=x+(i+0.15)*w/n.to_f
        circle=ents.add_circle(p3(xx+ww/2.0,y+d/2.0,0.08),[0,0,1],(ww/2.0).m,16)
        f=ents.add_face(circle);if f;f.reverse! if f.normal.z<0;f.material=metal;f.pushpull((z-0.14).m);end
      end
    else
      # Mesas, postos, banco e bancadas, sempre com espaco inferior legivel.
      slab.call(z,top)
      if name.downcase.include?('bancada')
        b.call('modulo inferior',x+0.03,y+d*0.30,0.12,w*0.34,d*0.65,z-0.20,white)
      end
    end
  end
  def mobiliario_final
    found={}
    walk=lambda{|ents|ents.grep(Sketchup::Group).each{|g|
      code=g.get_attribute('Equipamento','codigo')
      found[code]=g if code
      walk.call(g.entities) unless code
    }}
    walk.call(@root.entities)
    parent=@root.entities.grep(Sketchup::Group).find{|g|g.name.include?('Mobiliario')}
    parent=group(@root.entities,'Mobiliario e equipamentos','Mobiliario') unless parent
    @data['equipamentos_geometria'].each do |e|
      g=found[e['codigo']] || group(parent.entities,e['codigo']+' '+e['nome'],'Mobiliario')
      g.entities.clear!
      # Existing source groups have identity transforms; coordinates use p3 local metres.
      g.transformation=Geom::Transformation.new
      g.layer=@model.layers['Mobiliario'] || @model.layers.add('Mobiliario')
      e.each{|k,v|g.set_attribute('Equipamento',k,v)}
      mob_parts(g,e)
    end
    @model.set_attribute('Projeto','Mobiliario3D','118 registros estilizados; envelopes e codigos preservados; fabricantes pendentes')
    true
  end
end
