# encoding: UTF-8
# SketchUp 2017, Ruby 2.2. Só executa sobre uma cópia de trabalho da V06.
require 'json'
require 'fileutils'
module FluxosUBSV07
  extend self
  def status(s)
    File.open(File.join(ENV.fetch('UBS_FLUXOS_SAIDA'),'progresso_sketchup.log'),'a'){|f|f.puts(s)}
  end
  def pt(x,y,z)
    Geom::Point3d.new((x+5).m,(y+7).m,z.m)
  end
  def face(parent, vertices, z, color)
    g=parent.add_group
    g.name='Símbolo de circulação'
    f=g.entities.add_face(vertices.map{|x,y|pt(x,y,z)})
    if f
      f.reverse! if f.normal.z<0
      f.material=color
      f.back_material=color
      f.edges.each{|e|e.hidden=true}
    end
  end
  def disk(parent,center,r,z,color)
    x,y=center
    face(parent,(0...24).map{|i|a=i*Math::PI/12;[x+r*Math.cos(a),y+r*Math.sin(a)]},z,color)
  end
  def draw(parent,route,ink,white)
    points=route.fetch('pontos')
    points.each_cons(2) do |a,b|
      x,y=a;xx,yy=b
      length=Math.hypot(xx-x,yy-y)
      next if length<0.005
      u=(xx-x)/length;v=(yy-y)/length
      [[0.16,3.52,white],[0.11,3.53,ink]].each do |r,z,col|
        face(parent,[[x-v*r,y+u*r],[xx-v*r,yy+u*r],[xx+v*r,yy-u*r],[x+v*r,y-u*r]],z,col)
      end
      next if length<0.8
      n=[(length/2.4).ceil,1].max
      n.times do |i|
        s=length*(i+0.55)/n
        cx=x+u*s;cy=y+v*s
        tip=[cx+u*0.32,cy+v*0.32]
        face(parent,[tip,[cx-u*0.18-v*0.28,cy-v*0.18+u*0.28],[cx-u*0.18+v*0.28,cy-v*0.18-u*0.28]],3.55,ink)
      end
    end
    disk(parent,points.first,0.34,3.56,ink)
    disk(parent,points.first,0.17,3.57,white)
    x,y=points.last
    face(parent,[[x-0.29,y-0.29],[x+0.29,y-0.29],[x+0.29,y+0.29],[x-0.29,y+0.29]],3.58,ink)
  end
  def material(m,name,color)
    mat=m.materials[name]||m.materials.add(name)
    mat.color=Sketchup::Color.new(*color.delete('#').scan(/../).map{|v|v.to_i(16)})
    mat
  end
  def run(out)
    status('Modelo-base')
    m=Sketchup.active_model
    raise 'A operação requer uma cópia temporária da V06.' unless File.basename(m.path).downcase=='ubs_fluxos_input.skp'
    routes=JSON.parse(File.read(File.join(out,'fluxos.json'),:encoding=>'UTF-8'))
    walks=JSON.parse(File.read(File.join(out,'itinerarios.json'),:encoding=>'UTF-8'))
    nodes=walks.inject({}){|h,i|h[i['codigo']]=i;h}
    root=m.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
    raise 'Modelo-base desconhecido.' unless root
    m.start_operation('Reconstruir percursos da planta',true)
    data=JSON.parse(File.read(File.join(out,'dados.json'),:encoding=>'UTF-8'))
    points=JSON.parse(File.read(File.join(out,'pontos.json'),:encoding=>'UTF-8'))
    groups=[]
    scan=lambda{|entities|entities.grep(Sketchup::Group).each{|g|groups<<g;scan.call(g.entities)}}
    scan.call(root.entities)
    required=data['equipamentos_geometria'].inject({}){|hash,item|hash[item['codigo']]=item;hash}
    moves={}
    groups.select{|g|g.attribute_dictionary('Equipamento',false)}.each do |g|
      code=g.get_attribute('Equipamento','codigo')
      dest=required.fetch(code)
      oldxywh=%w[x y w h].map{|k|g.get_attribute('Equipamento',k).to_f}
      oldang=g.get_attribute('Equipamento','angulo_graus',0).to_f
      newang=dest.fetch('angulo_graus',0).to_f
      targetxywh=dest.values_at('x','y','w','h')
      next if oldxywh==targetxywh && oldang==newang
      x,y,w,h=oldxywh; xx,yy,ww,hh=targetxywh
      cx=x+w/2.0;cy=y+h/2.0
      g.transform!(Geom::Transformation.rotation(pt(cx,cy,0),Z_AXIS,(newang-oldang).degrees)) if oldang!=newang
      g.transform!(Geom::Transformation.translation([(xx+ww/2.0-cx).m,(yy+hh/2.0-cy).m,0]))
      dest.each{|k,v|g.set_attribute('Equipamento',k,v) if v.is_a?(String) || v.is_a?(Numeric)}
      moves[code]={:origem=>oldxywh,:destino=>targetxywh,:giro=>newang-oldang}
    end
    point_index=points.inject({}){|hash,p|hash[p['id']]=p;hash}
    groups.select{|g|g.attribute_dictionary('PontoV06',false)}.each do |g|
      id=g.get_attribute('PontoV06','id')
      p=point_index.fetch(id)
      x,y=%w[x y].map{|k|g.get_attribute('PontoV06',k)}
      next if x==p['x'] && y==p['y']
      g.transform!(Geom::Transformation.translation([(p['x']-x).m,(p['y']-y).m,0]))
      %w[x y].each{|k|g.set_attribute('PontoV06',k,p[k])}
      moves[id]={:origem=>[x,y],:destino=>[p['x'],p['y']]}
    end
    old=root.entities.grep(Sketchup::Group).select{|g|g.layer.name=='Fluxos'}
    raise 'Camada de circulação anterior inesperada.' unless old.size==1
    old.first.erase!
    obsolete=m.pages.find{|p|p.name=='04 Fluxos'}
    base=m.pages.find{|p|p.name=='01 Planta geral'}
    m.pages.selected_page=base
    status('Cenas herdadas')
    m.pages.erase(obsolete) if obsolete
    m.options['PageOptions']['ShowTransition']=false
    white=material(m,'V07 contorno de percurso','#FFFFFF')
    tags={}
    pages={}
    routes.each do |r|
      id=r.fetch('codigo')
      status('Geometria '+id)
      tag=m.layers.add('V07 Fluxo '+id)
      tags[id]=tag
      g=root.entities.add_group
      g.name=id+' | '+r.fetch('nome')
      g.layer=tag
      g.set_attribute('FluxoV07','codigo',id)
      g.set_attribute('FluxoV07','sequencia',JSON.generate(nodes.fetch(id).fetch('sequencia')))
      g.set_attribute('FluxoV07','portas',JSON.generate(nodes.fetch(id).fetch('portas')))
      g.set_attribute('FluxoV07','pontos_m',JSON.generate(r.fetch('pontos')))
      g.set_attribute('FluxoV07','controle',r.fetch('controle'))
      draw(g.entities,r,material(m,'V07 '+id,r.fetch('cor')),white)
      tag.visible=false
    end
    groups.each do |g|
      next unless g.valid?
      next unless g.attribute_dictionary('Ambiente',false)
      room=g.get_attribute('Ambiente','codigo')
      uses=walks.select{|i|i.fetch('sequencia').include?(room)}.map{|i|i['codigo']}
      g.set_attribute('Ambiente','fluxos',uses.empty? ? 'Sem percurso principal representado' : uses.join(', '))
    end
    status('Visibilidade')
    m.pages.to_a.each{|pg|tags.each_value{|tag|pg.set_visibility(tag,false)}}
    routes.each do |r|
      id=r['codigo']
      status('Cena '+id)
      m.pages.selected_page=base
      ['Nomes_areas','Infra_reservas','Fluxos','Cotas','V06_Eletrica','V06_Gases','3D_Coberturas','3D_Paisagismo','3D_Fachadas','3D_Paredes'].each{|name|l=m.layers[name];l.visible=false if l}
      ['Mobiliario','Portas_Janelas','Paredes_planta','Implantacao','Projeto'].each{|name|l=m.layers[name];l.visible=true if l}
      tags.each{|key,tag|tag.visible=(key==id)}
      xs,ys=r['pontos'].transpose
      x=(xs.min+xs.max)/2.0;y=(ys.min+ys.max)/2.0
      cam=Sketchup::Camera.new(pt(x,y,90),pt(x,y,0),[0,1,0],false)
      cam.height=[ys.max-ys.min+5,(xs.max-xs.min+6)*0.84,10].max.m
      m.active_view.camera=cam
      pg=m.pages.add(id+' '+r['nome'])
      pg.description=[r['origem'],r['destino'],r['controle']].join(' | ')
      pg.use_hidden_layers=true
      pg.update
      pages[id]=pg.name
    end
    # Explicitar a visibilidade dos percursos também nas cenas herdadas.
    m.pages.to_a.each{|pg|tags.each{|id,tag|pg.set_visibility(tag,pg.name==pages[id])}}
    m.description='V07. Percursos por cenário. Círculo: origem. Quadrado: destino. Consulte o atlas e o mapa interativo.'
    root.set_attribute('Programa','versao','V07 | Revisão de fluxos')
    first=m.pages.find{|pg|pg.name==pages.fetch('F01')}
    m.pages.selected_page=first
    m.commit_operation
    target=File.join(out,'UBS_CC_V07_2017.skp')
    status('Gravação e reabertura')
    raise 'Falha ao salvar V07' unless m.save(target,Sketchup::Model::VERSION_2017)
    raise 'Falha ao reabrir V07' unless Sketchup.open_file(target)
    m=Sketchup.active_model
    results=[]
    dir=File.join(out,'vistas')
    FileUtils.mkdir_p(dir)
    root=m.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
    groups=root.entities.grep(Sketchup::Group)
    all=[]
    visit=lambda{|ents|ents.grep(Sketchup::Group).each{|g|all<<g;visit.call(g.entities)}}
    visit.call(root.entities)
    counts={}
    {'Ambiente'=>53,'Equipamento'=>182,'Porta'=>61,'PontoV06'=>131}.each{|dict,expect|
      counts[dict]=all.count{|g|g.attribute_dictionary(dict,false)}
      raise dict+' divergente' unless counts[dict]==expect
    }
    m.pages.to_a.each do |pg|
      m.pages.selected_page=pg
      m.active_view.refresh
      id=pages.key(pg.name)
      visible=m.layers.select{|l|l.name.start_with?('V07 Fluxo ') && l.visible?}.map{|l|l.name.split.last}
      raise 'Camada em cena errada: '+pg.name+' '+visible.inspect unless visible==(id ? [id] : [])
      next unless id || pg.name=='06 Axonometria'
      if id
        g=groups.find{|obj|obj.get_attribute('FluxoV07','codigo')==id}
        r=routes.find{|obj|obj['codigo']==id}
        raise 'Coordenadas divergentes' unless JSON.parse(g.get_attribute('FluxoV07','pontos_m'))==r['pontos']
        raise 'Portas divergentes' unless JSON.parse(g.get_attribute('FluxoV07','portas'))==nodes[id]['portas']
        results<<{:codigo=>id,:cena=>pg.name,:camada_visivel=>visible,:simbolos=>g.entities.length}
      end
      png=File.join(dir,(id||'Axonometria')+'.png')
      raise 'Falha na exportação de '+png unless m.active_view.write_image(:filename=>png,:width=>1440,:height=>1000,:antialias=>true)
    end
    raise 'Faltam percursos' unless results.size==routes.size
    moves.each do |code,move|
      furniture=all.find{|g|g.get_attribute('Equipamento','codigo')==code}
      if furniture
        bb=furniture.bounds
        x,y,w,h=move[:destino]
        measured=[bb.min.x.to_m-5,bb.min.y.to_m-7,bb.width.to_m,bb.height.to_m]
        raise 'Projeção divergente '+code+' '+measured.inspect if measured.zip([x,y,w,h]).any?{|a,b|(a-b).abs>0.10}
        move[:medido_em_planta_m]=measured.map{|v|v.round(3)}
      else
        g=all.find{|obj|obj.get_attribute('PontoV06','id')==code}
        raise 'Posição do ponto divergente' unless %w[x y].map{|k|g.get_attribute('PontoV06',k)}==move[:destino]
      end
    end
    report={:sketchup=>Sketchup.version,:bytes=>File.size(target),:contagens=>counts,:reposicionamentos=>moves,:total_cenas=>m.pages.size,:percursos=>results}
    File.write(File.join(out,'REABERTURA_V07.json'),JSON.pretty_generate(report))
  end
end
begin
  FluxosUBSV07.run(ENV.fetch('UBS_FLUXOS_SAIDA'))
rescue Exception=>e
  File.write(File.join(ENV.fetch('UBS_FLUXOS_SAIDA'),'erro_sketchup.txt'),([e.message]+e.backtrace).join("\n"))
ensure
  Sketchup.quit
end
