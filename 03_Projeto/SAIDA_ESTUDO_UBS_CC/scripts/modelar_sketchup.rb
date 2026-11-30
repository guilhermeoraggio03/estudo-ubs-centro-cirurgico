# encoding: UTF-8
# Gerador original para SketchUp Make 2017 / Ruby 2.2.4.
# Lê dados rastreáveis. Não executa conteúdo dos documentos de referência.
require 'json'
require 'fileutils'
module EstudoUBSCC
  extend self
  BASE=File.dirname(__FILE__)
  def p3(x,y,z=0); Geom::Point3d.new((x+5).m,(y+7).m,z.m); end
  def mat(name,color)
    m=@model.materials[name] || @model.materials.add(name)
    m.color=color.start_with?('#') ? Sketchup::Color.new(*color[1..-1].scan(/../).map{|v|v.to_i(16)}) : color
    m
  end
  def group(parent,name,layer)
    g=parent.add_group; g.name=name;g.layer=@model.layers[layer] || @model.layers.add(layer); g
  end
  def face(ents,pts,material)
    f=ents.add_face(pts);return nil unless f
    f.reverse! if f.normal.z<0
    f.material=material;f.back_material=material;f
  end
  def box(parent,name,layer,x,y,z,w,h,height,material)
    return if w<0.0001 || h<0.0001 || height<0.0001
    g=group(parent,name,layer)
    f=face(g.entities,[p3(x,y,z),p3(x+w,y,z),p3(x+w,y+h,z),p3(x,y+h,z)],material)
    f.pushpull(height.m) if f && height>0
    g.entities.grep(Sketchup::Face).each{|q|q.material=material;q.back_material=material}
    g
  end
  def line(parent,a,b,color=@ink)
    e=parent.add_line(p3(*a),p3(*b));e.material=color if e;e
  end
  def text(parent,name,txt,x,y,z,size,layer='Nomes_areas')
    g=group(parent,name,layer)
    g.entities.add_3d_text(txt,TextAlignLeft,'Arial',false,false,size.m,0,0,true,0)
    g.entities.grep(Sketchup::Face).each{|f|f.material=@ink;f.back_material=@ink}
    bb=g.bounds
    g.transform!(Geom::Transformation.translation(p3(x,y,z)-Geom::Point3d.new(bb.center.x,bb.center.y,bb.min.z)))
    g
  end
  def top(cx=17.4,cy=14.5,height=46)
    cam=Sketchup::Camera.new(p3(cx,cy,80),p3(cx,cy,0),[0,1,0],false)
    cam.height=height.m;@model.active_view.camera=cam
  end
  def layer(name,on);@model.layers[name].visible=on if @model.layers[name];end
  def scene(name,cx,cy,height,iso=false,flux=false,infra=false)
    layer('Paredes_altas',iso);layer('Fluxos',flux);layer('Infra_reservas',infra)
    layer('Implantacao',name!='04_Bloco_cirurgico');layer('Cotas',!iso)
    if iso
      @model.active_view.camera=Sketchup::Camera.new(p3(64,-48,58),p3(17,15,0),[0,0,1],false)
      @model.active_view.camera.height=45.m
    else
      top(cx,cy,height)
    end
    pg=@model.pages.add(name);pg.use_camera=true;pg.use_hidden_layers=true;pg.update
    pg
  end
  def run
    @data=JSON.parse(File.read(File.join(BASE,'dados.json'),:encoding=>'UTF-8'))
    @model=Sketchup.active_model
    raise 'Abra um modelo novo sem alterações antes de gerar.' unless @model.path.empty? && !@model.modified?
    @model.start_operation('Estudo original APS e cirurgia H-A1',true)
    @model.entities.clear!
    @model.description='Estudo preliminar original. Hipóteses A1: uma sala, duas RPA, CME II local, terreno45x45m. Sem conformidade/aprovação declarada. Ver memorial e programa.'
    units=@model.options['UnitsOptions'];units['LengthUnit']=4;units['LengthPrecision']=2;units['LengthFormat']=0;units['SuppressUnitsDisplay']=false;units['LengthSnapEnabled']=false
    @model.rendering_options['BackgroundColor']=Sketchup::Color.new(255,255,255)
    @model.rendering_options['DisplaySky']=false;@model.rendering_options['DisplayGround']=false
    @model.rendering_options['DrawHorizon']=false;@model.rendering_options['DrawSilhouettes']=false
    @model.rendering_options['EdgeDisplayMode']=1
    @ink=mat('Tinta desenho','#233A45');@wall=mat('Paredes cinza','#71808A');@wood=mat('Portas','#B99667');@equip=mat('Equipamentos','#D3E0E4');@glass=mat('Vidro azul','#7BBBD0');@green=mat('Paisagismo','#DCE6D0');@pave=mat('Pavimento externo','#F0EEE7')
    sector={'UBS'=>'#DFEDEE','CC_publico'=>'#ECE3D3','CC'=>'#E1E5F3','CME'=>'#E2EEDF','Servico'=>'#F1DFD9','Tecnico'=>'#E5E6E6','Circulacao'=>'#F8F5EC'}
    @root=group(@model.entities,'ESTUDO_H_A1_ORIGINAL','Projeto')
    @root.set_attribute('Programa','versao',@data['versao'])
    @data['areas'].each{|k,v|@root.set_attribute('QuadroAreas',k,v)}
    site=group(@root.entities,'Terreno hipotetico 45x45m - norte projeto +Y','Implantacao')
    box(site.entities,'Plataforma terreno','Implantacao',-5,-7,-0.18,45,45,0.12,@pave)
    # Vias e áreas abertas são reservas; sem aprovação de recuos/afastamentos.
    box(site.entities,'Jardim e rota coberta removao 2.20m','Implantacao',13.8,0,-0.04,2.2,29,0.05,@green)
    box(site.entities,'Faixa de servico norte coberta','Implantacao',16,29,-0.035,18.8,2.2,0.05,@pave)
    box(site.entities,'Reserva expansao 48m2 nao construida','Implantacao',0,32,-0.03,12,4,0.04,@green)
    box(site.entities,'Reserva baia ambulancia - validar manobra','Implantacao',13.1,-7,-0.025,3.6,7,0.04,@equip)
    box(site.entities,'Rota externa coberta APS servico','Implantacao',0,29,-0.025,16,2.2,0.04,@pave)
    text(site.entities,'Norte','N PROJETO\nHIPOTESE',36,33,0.06,0.25,'Implantacao')
    line(site.entities,[36,31,0.1],[36,34,0.1]);line(site.entities,[36,34,0.1],[35.6,33.3,0.1]);line(site.entities,[36,34,0.1],[36.4,33.3,0.1])
    text(site.entities,'Reserva','EXPANSAO 48 m2\nNAO CONSTRUIDA',6,34,0.07,0.22,'Implantacao')
    text(site.entities,'Alerta','ESTUDO PRELIMINAR ORIGINAL - H-A1\nTerreno e norte hipoteticos; validar especialidades e licenciamento',17,-5,0.08,0.3,'Implantacao')
    @data['ambientes'].each do |r|
      sec=r['setor'];g=group(@root.entities,r['codigo']+' | '+r['nome'],'Setor_'+sec)
      r.each{|k,v|g.set_attribute('Ambiente',k,v.is_a?(Array)||v.is_a?(Hash) ? JSON.generate(v) : v) unless v.nil?}
      fm=mat('Piso_'+sec,sector[sec]||'#EEEEEE')
      pts=r['poligono'].map{|xy|p3(xy[0],xy[1],0)}
      f=face(g.entities,pts,fm);f.pushpull(-0.08.m) if f
      label=r['codigo']+'  '+format('%0.2f m2',r['area_proposta'])+'\n'+r['nome'].scan(/.{1,24}(?:\s|$)|.{1,24}/).map{|s|s.strip}.join('\n')
      # Código e área legíveis no centro de cada ambiente; nomes completos na tabela.
      label=r['codigo']+' | '+format('%0.2f m2',r['area_proposta'])+'\n'+r['nome']
      label=label.gsub('\\n',"\n")
      if r['tipo']=='circulacao'
        text(g.entities,'Identificacao '+r['codigo'],r['codigo']+' - '+r['dimensoes_livres'].split(';')[0],r['x']+r['w']/2.0,r['y']+r['h']/2.0,1.14,0.16)
      else
        short=r['nome'].split(' ');ls=[''];short.each{|word| ls[-1].length+word.length>22 ? ls<<word : ls[-1]+=(ls[-1].empty? ? '' : ' ')+word}
        text(g.entities,'Identificacao '+r['codigo'],r['codigo']+' | '+format('%0.2f m2',r['area_proposta'])+"\n"+ls.join("\n"),r['x']+r['w']/2.0,r['y']+r['h']*0.65,1.14,[0.18,r['h']*0.065].min)
      end
    end
    wg=group(@root.entities,'Paredes espessura principal 0.20m; altura3.80m','Paredes_planta')
    @data['paredes_blocos'].each_with_index{|w,i|box(wg.entities,'Parede '+i.to_s,w['tag'],w['x'],w['y'],w['z'],w['w'],w['h'],w['altura'],@wall)}
    dg=group(@root.entities,'Portas - vaos livres nominais e giros','Portas_Janelas')
    @data['portas'].each do |p|
      g=group(dg.entities,p['codigo']+' '+p['de']+' > '+p['para']+' '+p['tipo'],'Portas_Janelas')
      p.each{|k,v|g.set_attribute('Porta',k,v)}
      x,y,w,s=p.values_at('x','y','vao_livre','lado');t=p['tipo']
      if t=='passbox'
        box(g.entities,p['codigo']+' caixa intertravada','Portas_Janelas',x-0.22,y-w/2.0,0.8,0.44,w,1,@equip)
      elsif t=='slide'
        if p['eixo']=='h'
          box(g.entities,p['codigo']+' folha correr','Portas_Janelas',x-w/2.0,y+0.12,0,w,0.04,2.1,@wood)
          line(g.entities,[x-w/2.0,y,1.16],[x+w/2.0,y,1.16])
        else
          box(g.entities,p['codigo']+' folha correr','Portas_Janelas',x+0.12,y-w/2.0,0,0.04,w,2.1,@wood)
          line(g.entities,[x,y-w/2.0,1.16],[x,y+w/2.0,1.16])
        end
      elsif t!='open'
        n=t=='double' ? 2 : 1;l=w/n
        n.times do |j|
          if p['eixo']=='h'
            hx=x-w/2.0+j*w;hy=y;sign=j==1 ? -1 : 1
            box(g.entities,p['codigo']+' folha '+j.to_s,'Portas_Janelas',hx-0.02,hy+[s*l,0].min,0,0.04,l,2.1,@wood)
            pts=(0..16).map{|k|a=k*Math::PI/32;p3(hx+sign*l*Math.cos(a),hy+s*l*Math.sin(a),1.15)}
          else
            hx=x;hy=y-w/2.0+j*w;sign=j==1 ? -1 : 1
            box(g.entities,p['codigo']+' folha '+j.to_s,'Portas_Janelas',hx+[s*l,0].min,hy-0.02,0,l,0.04,2.1,@wood)
            pts=(0..16).map{|k|a=k*Math::PI/32;p3(hx+s*l*Math.sin(a),hy+sign*l*Math.cos(a),1.15)}
          end
          g.entities.add_curve(pts)
        end
      end
    end
    @data['janelas'].each do |j|
      x,y,w=j.values_at('x','y','largura')
      if j['eixo']=='h';box(dg.entities,j['codigo'],'Portas_Janelas',x-w/2.0,y-0.035,1.1,w,0.07,1.2,@glass)
      else;box(dg.entities,j['codigo'],'Portas_Janelas',x-0.035,y-w/2.0,1.1,0.07,w,1.2,@glass);end
    end
    fg=group(@root.entities,'Mobiliario e equipamentos em escala - fabricantes pendentes','Mobiliario')
    @data['equipamentos_geometria'].each do |e|
      x,y,w,h,z=e.values_at('x','y','w','h','altura');typ=e['tipo'];g=nil
      if typ=='turn' || typ=='focus'
        g=group(fg.entities,e['codigo']+' '+e['nome'],'Mobiliario')
        g.entities.add_circle(p3(x+w/2.0,y+h/2.0,typ=='focus' ? 2.7 : 0.03),[0,0,1],(w/2.0).m,32)
      elsif typ=='subspace'
        next
      else
        g=box(fg.entities,e['codigo']+' '+e['nome'],'Mobiliario',x,y,0.03,w,h,z,@equip)
        if typ=='bed';box(g.entities,e['codigo']+' almofada','Mobiliario',x+0.03,y+h-0.4,z+0.035,w-0.06,0.32,0.09,mat('Colchoes','#A6C4D1'));end
      end
      e.each{|k,v|g.set_attribute('Equipamento',k,v)} if g
    end
    flg=group(@root.entities,'Fluxos - polilinhas funcionais; ver controles externos','Fluxos')
    @data['fluxos_geometria'].each do |f|
      g=group(flg.entities,f['codigo']+' '+f['nome'],'Fluxos');m=mat('Fluxo_'+f['codigo'],f['cor'])
      f['pontos'].each_cons(2){|a,b|line(g.entities,[a[0],a[1],1.2],[b[0],b[1],1.2],m)}
      a,b=f['pontos'][-2..-1];dx=b[0]-a[0];dy=b[1]-a[1];len=Math.sqrt(dx*dx+dy*dy)
      if len>0
        ux=dx/len;uy=dy/len
        face(g.entities,[p3(b[0],b[1],1.21),p3(b[0]-0.4*ux+0.15*uy,b[1]-0.4*uy-0.15*ux,1.21),p3(b[0]-0.4*ux-0.15*uy,b[1]-0.4*uy+0.15*ux,1.21)],m)
      end
    end
    ig=group(@root.entities,'Pontos e reservas infraestrutura - NAO EXECUTIVO','Infra_reservas')
    @data['infra_pontos'].each_with_index do |p,i|
      g=group(ig.entities,p['ambiente']+' '+p['simbolo']+' '+i.to_s,'Infra_reservas');g.entities.add_circle(p3(p['x'],p['y'],1.25),[0,0,1],0.1.m,12)
      text(g.entities,p['descricao'],p['simbolo'],p['x'],p['y'],1.26,0.12,'Infra_reservas')
      p.each{|k,v|g.set_attribute('Infraestrutura',k,v)}
    end
    cg=group(@root.entities,'Cotas principais em metros','Cotas')
    [[[0,0,0],[13.8,0,0],[0,-1.4,0]],[[16,0,0],[34.8,0,0],[0,-1.4,0]],[[0,0,0],[0,29,0],[-1.1,0,0]],[[26.6,14,0],[32.4,14,0],[0,-0.35,0]],[[26.6,14,0],[26.6,20,0],[-0.35,0,0]],[[24,19,0],[26.4,19,0],[0,0,0.1]]].each do |a,b,o|
      cg.entities.add_dimension_linear(p3(*a),p3(*b),Geom::Vector3d.new(o[0].m,o[1].m,o[2].m))
    end
    @model.set_attribute('Projeto','Hipoteses',@data['hipoteses'].join('; '))
    @model.commit_operation
    scene('01_Planta_geral',17.4,14.5,43)
    scene('02_Setorizacao',17.4,14.5,35)
    scene('03_Fluxos',17.4,14.5,42,false,true)
    scene('04_Bloco_cirurgico',25.4,14.5,32)
    scene('05_Infra_reservas',25.4,14.5,32,false,false,true)
    scene('06_Volumetria_sem_cobertura',17.4,14.5,46,true)
    @model.pages.selected_page=@model.pages[0]
    layer('Paredes_altas',false);layer('Fluxos',false);layer('Infra_reservas',false);layer('Implantacao',true);layer('Cotas',true);top
    path=File.join(BASE,'UBS_CC_HA1_SketchUp2017.skp')
    ok=@model.save(path,Sketchup::Model::VERSION_2017)
    raise 'Falha ao salvar SKP' unless ok && File.size(path)>10000
    report={:sketchup=>Sketchup.version,:ruby=>RUBY_VERSION,:saved=>ok,:path=>path,:bytes=>File.size(path),:scenes=>@model.pages.map{|p|p.name},:root_entities=>@model.entities.length,:room_count=>@data['ambientes'].length,:wall_boxes=>@data['paredes_blocos'].length}
    File.write(File.join(BASE,'criacao_sketchup.json'),JSON.pretty_generate(report))
    @model.active_view.refresh
    puts JSON.generate(report)
    true
  rescue Exception=>e
    @model.abort_operation rescue nil
    File.write(File.join(BASE,'ERRO.txt'),e.message+"\n"+e.backtrace.join("\n"))
    puts e.message;puts e.backtrace
    false
  end
end
EstudoUBSCC.run
