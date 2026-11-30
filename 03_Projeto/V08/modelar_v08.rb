# encoding: UTF-8
require 'json'
require 'fileutils'
base=File.dirname(File.dirname(__FILE__))
lib=File.join(base,'SAIDA_3D_FINAL_2026-11-16/scripts')
load File.join(lib,'biblioteca_sketchup.rb')
src=File.read(File.join(lib,'finalizar_3d.rb'),:encoding=>'UTF-8')
EstudoUBSCC.module_eval(src[/  def importar_paredes.*?(?=  def sinal_frente)/m])
flowsrc=File.read(File.join(base,'V07/modelar_fluxos.rb'),:encoding=>'UTF-8')
eval(flowsrc[0...flowsrc.index('  def run(out)')]+"\nend")
out=ENV.fetch('UBS_FLUXOS_SAIDA')
def input_file(out,file)
  JSON.parse(File.read(File.join(out,file),:encoding=>'UTF-8'))
end
def groups_under(entities)
  entities.grep(Sketchup::Group).inject([]){|a,g| a<<g; a.concat(groups_under(g.entities))}
end
def local_box(g)
  b=g.bounds
  [b.min.x.to_m-5,b.min.y.to_m-7,b.width.to_m,b.height.to_m].map{|n|n.round(3)}
end
begin
  m=Sketchup.active_model
  raise 'A origem precisa ser uma cópia temporária da V07' unless File.basename(m.path)=='ubs_v08_input.skp'
  data=input_file(out,'dados.json');pts=input_file(out,'pontos.json');mesh=input_file(out,'malha.json')
  routes=input_file(out,'fluxos.json');walks=input_file(out,'itinerarios.json')
  root=m.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
  groups=groups_under(root.entities)
  gas=groups.select{|g|g.get_attribute('PontoV06','tipo')=='gas'}
  legacy=groups.select{|g|g.get_attribute('Infraestrutura','simbolo')=='VAC' && g.get_attribute('Infraestrutura','ambiente')=='C10'}
  old_gas=gas.map{|g|g.get_attribute('PontoV06','id')}.sort
  raise 'Gases da origem divergentes' unless old_gas.size==11 && legacy.size==1
  report={:origem_gases_v07=>old_gas,:marcador_avulso_v07=>legacy.first.name}
  m.start_operation('V08 – acesso da equipe e conferência de gases',true)
  m.options['PageOptions']['ShowTransition']=false
  m.pages.selected_page=m.pages.find{|pg|pg.name=='01 Planta geral'}
  api=EstudoUBSCC
  api.instance_variable_set(:@root,root);api.instance_variable_set(:@model,m)
  api.instance_eval do
    [['Alvenaria total','3D_Paredes','completa'],['Corte horizontal','Paredes_planta','corte']].each do |name,layer,kind|
      g=root.entities.grep(Sketchup::Group).find{|obj|obj.name==name}
      material=g.entities.grep(Sketchup::Face).first.material
      raise 'Material de parede indisponível' unless material
      g.erase!
      importar_paredes(name,layer,mesh[kind],material)
    end
    door=data['portas'].find{|p|p['codigo']=='D77'}
    parent=root.entities.grep(Sketchup::Group).find{|g|g.name.start_with?('Portas -')}
    tag='Portas_Janelas';dg=group(parent.entities,'D77 C14 | CL',tag)
    door.each{|k,v|dg.set_attribute('Porta',k,v)}
    x,y,w,s=door.values_at('x','y','vao_livre','lado');hx=x-w/2.0
    box(dg.entities,'D77 folha para CL',tag,hx-0.04,y-w,0,0.04,w,2.10,mat('Portas','#B99667'))
    dg.entities.add_curve((0..24).map{|k|a=k*Math::PI/48;p3(hx+w*Math.cos(a),y+s*w*Math.sin(a),1.12)})
    metal=mat('Perfis V08','#506066')
    # Batentes fora do vão nominal. Verga e marco superior acima de 2,10 m.
    [hx-0.035,x+w/2].each{|xx|box(dg.entities,'Batente D77',tag,xx,y-0.06,0,0.035,0.12,2.10,metal)}
    box(dg.entities,'Marco superior D77',tag,hx-0.035,y-0.06,2.10,w+0.07,0.12,0.035,metal)
  end
  item=data['equipamentos_geometria'].find{|e|e['codigo']=='C14-QN'}
  q=groups.find{|g|g.valid? && g.get_attribute('Equipamento','codigo')=='C14-QN'}
  orig=local_box(q);x,y,w,h=orig;cx=x+w/2.0;cy=y+h/2.0
  q.transform!(Geom::Transformation.rotation(api.p3(cx,cy,0),Z_AXIS,90.degrees))
  q.transform!(Geom::Transformation.translation([(item['x']+item['w']/2-cx).m,(item['y']+item['h']/2-cy).m,0]))
  item.each{|k,v|q.set_attribute('Equipamento',k,v)}
  report[:QN_v07]=orig
  legacy.first.erase!
  pnew=pts.find{|p|p['id']=='PT-U14-M-O2'}
  api.instance_eval do
    g=group(root.entities,pnew['id']+' | oxigênio na cabeceira','V06_Gases')
    pnew.each{|k,v|g.set_attribute('PontoV06',k,v)}
    box(g.entities,'Placa de posto O2 U14','V06_Gases',1.13,8.74,1.23,0.14,0.06,0.14,mat('Posto O2 V08','#166350'))
    gas<<g
  end
  details={}
  # Identificadores impressos em escala local em quatro cenas de detalhe.
  gas.each{|g|g.entities.grep(Sketchup::Text).each{|t|t.erase!}}
  [['G01','C10','Anestesia',30.30,23.8],['G02','C11-M1','RPA 1',17.4,18.28],['G03','C11-M2','RPA 2',19.6,18.28],['G04','U14','Curativos',1.2,8.76]].each do |code,match,title,cx,cy|
    tag='V08 '+code
    g=api.group(root.entities,'Postos | '+title,tag)
    select=pts.select{|p|p['tipo']=='gas' && p['id'].include?(match)}.sort_by{|p|p['x']}
    select.each_with_index do |p,i|
      x,y=p.values_at('x','y');sig=p['circuito'].split('-').last.delete('?')
      mat=FluxosUBSV07.material(m,'Gás '+sig,{'O2'=>'#166350','AM'=>'#905016','VAC'=>'#3C4685'}.fetch(sig))
      z=3.61
      if sig=='O2';FluxosUBSV07.disk(g.entities,[x,y],0.045,z,mat)
      elsif sig=='AM';FluxosUBSV07.face(g.entities,[[x-0.05,y-0.035],[x+0.05,y-0.035],[x,y+0.055]],z,mat)
      else;FluxosUBSV07.face(g.entities,[[x-0.04,y-0.04],[x+0.04,y-0.04],[x+0.04,y+0.04],[x-0.04,y+0.04]],z,mat);end
      # Líderes em leque não coincidentes. Cada marca se refere ao terminal diretamente abaixo.
      lx=cx-0.72;ly=cy+0.34+(select.size-i-1)*0.21
      api.line(g.entities,[x,y,z],[x,ly,z],mat)
      api.line(g.entities,[x,ly,z],[lx+0.22,ly,z],mat)
      api.instance_variable_set(:@ink,mat)
      api.text(g.entities,'ID '+p['id'],p['id'],lx-0.29,ly,z+0.01,0.068,tag)
    end
    details[code]=[tag,title,cx,cy]
  end
  routes.select{|r|['F04','F04D','F13'].include?(r['codigo'])}.each do |r|
    id=r['codigo'];original=root.entities.grep(Sketchup::Group).find{|g|g.get_attribute('FluxoV07','codigo')==id}
    tagname='V07 Fluxo '+id
    tag=m.layers[tagname]||m.layers.add(tagname)
    original.erase! if original
    g=api.group(root.entities,id+' | '+r['nome'],tagname)
    walk=walks.find{|t|t['codigo']==id}
    {'codigo'=>id,'sequencia'=>JSON.generate(walk['sequencia']),'portas'=>JSON.generate(walk['portas']),'pontos_m'=>JSON.generate(r['pontos']),'controle'=>r['controle']}.each{|k,v|g.set_attribute('FluxoV07',k,v)}
    FluxosUBSV07.draw(g.entities,r,FluxosUBSV07.material(m,'V08 '+id,r['cor']),FluxosUBSV07.material(m,'V08 contorno','#FFFFFF'))
    # Usar a cena da esquerda como base para os estilos, as paredes em corte e a projeção ortográfica.
    source=m.pages.find{|pg|pg.name.start_with?('F04 ')}
    m.pages.selected_page=source
    pg=m.pages.find{|a|a.name.start_with?(id+' ')}
    m.layers.each{|l|l.visible=(l.name==tagname) if l.name.start_with?('V07 Fluxo ')}
    xs,ys=r['pontos'].transpose
    api.top((xs.max+xs.min)/2.0,(ys.max+ys.min)/2.0,[ys.max-ys.min+5,(xs.max-xs.min+6)*0.84,10].max)
    pg||=m.pages.add(id+' '+r['nome'])
    pg.name=id+' '+r['nome'];pg.description=r['controle'];pg.update
  end
  gaspage=m.pages.find{|pg|pg.name.start_with?('12 Terminais')}
  m.pages.selected_page=gaspage;api.top(16,18,39);gaspage.update
  details.each do |code,vals|
    tag,title,x,y=vals;m.pages.selected_page=gaspage
    api.top(x-0.2,y+0.33,2.8)
    pg=m.pages.add(code+' Gases | '+title);pg.update
  end
  m.pages.to_a.each do |pg|
    tag=m.layers['V07 Fluxo F04D'];pg.set_visibility(tag,pg.name.start_with?('F04D '))
    details.each{|code,v|pg.set_visibility(m.layers[v[0]],pg.name.start_with?(code+' '))}
  end
  groups_under(root.entities).each do |g|
    code=g.get_attribute('Ambiente','codigo');next unless code
    r=data['ambientes'].find{|a|a['codigo']==code}
    %w[fluxos adjacencias acessos utilidades].each{|k|g.set_attribute('Ambiente',k,r[k].to_s)}
  end
  m.description='V08. Acessos da equipe e conferência dos gases medicinais.';root.set_attribute('Programa','versao','V08')
  m.pages.selected_page=m.pages.find{|pg|pg.name.start_with?('F04D ')}
  m.commit_operation
  target=File.join(out,'UBS_CC_V08_2017.skp')
  raise 'Erro ao salvar' unless m.save(target,Sketchup::Model::VERSION_2017)
  raise 'Erro ao reabrir' unless Sketchup.open_file(target)
  m=Sketchup.active_model
  root=m.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
  all=groups_under(root.entities)
  report[:portas]=all.count{|g|g.attribute_dictionary('Porta',false)}
  raise 'Número de portas' unless report[:portas]==62
  report[:QN_v08]=local_box(all.find{|g|g.get_attribute('Equipamento','codigo')=='C14-QN'})
  report[:IT_v08]=local_box(all.find{|g|g.get_attribute('Equipamento','codigo')=='C14-IT'})
  raise 'Posição QN' unless report[:QN_v08]==[32.78,21.8,0.5,1.5]
  report[:gases_v08]=all.select{|g|g.get_attribute('PontoV06','tipo')=='gas'}.map{|g|
    p=pts.find{|v|v['id']==g.get_attribute('PontoV06','id')};raise 'Terminal desconhecido' unless p
    %w[ambiente x y z].each{|k|raise 'Cadastro divergente' unless p[k]==g.get_attribute('PontoV06',k)}
    b=g.bounds;near=Geom::Point3d.new([[api.p3(p['x'],p['y'],p['z']).x,b.min.x].max,b.max.x].min,[[api.p3(p['x'],p['y'],p['z']).y,b.min.y].max,b.max.y].min,[[p['z'].m,b.min.z].max,b.max.z].min)
    raise 'Símbolo físico distante' if near.distance(api.p3(p['x'],p['y'],p['z'])).to_m>0.15
    p.values_at('id','ambiente','x','y','z')
  }
  raise 'Inventário gases incompleto' unless report[:gases_v08].size==12
  # Interseção com faces do mesh efetivamente salvo (local na orientação global).
  wall=root.entities.grep(Sketchup::Group).find{|g|g.name=='Alvenaria total'}
  faces=wall.entities.grep(Sketchup::Face)
  hits=lambda{|x,z|a=api.p3(x,20.0,z);b=api.p3(x,20.6,z);faces.count{|f|
    p=Geom.intersect_line_plane([a,b],f.plane)
    p && p.y>=a.y && p.y<=b.y && [Sketchup::Face::PointInside,Sketchup::Face::PointOnEdge,Sketchup::Face::PointOnVertex].include?(f.classify_point(p))}}
  report[:sondas_alvenaria]=[[33.12,0.50],[33.60,1.0],[34.09,1.95],[33.6,2.3],[32.9,1.0],[34.28,1.0]].map{|x,z|[x,z,hits.call(x,z)]}
  raise 'Sondagem do vão ou da verga divergente' unless report[:sondas_alvenaria].map{|p|p.last>0}==[false,false,false,true,true,true]
  FileUtils.mkdir_p(File.join(out,'vistas'))
  report[:cenas]=m.pages.map{|pg|pg.name}
  report[:rotas]={}
  m.pages.to_a.each do |pg|
    id=pg.name.split(' ').first
    m.pages.selected_page=pg;m.active_view.refresh
    tags=m.layers.select{|l|l.visible? && l.name.start_with?('V07 Fluxo ')}.map{|l|l.name.split.last}
    r=routes.find{|t|t['codigo']==id}
    raise 'Visibilidade divergente '+id unless tags==(r ? [id] : [])
    next unless ['F04','F04D','F13','G01','G02','G03','G04','12','06'].include?(id)
    if r
      g=all.find{|obj|obj.get_attribute('FluxoV07','codigo')==id}
      raise 'Eixo diferente do grafo' unless JSON.parse(g.get_attribute('FluxoV07','pontos_m'))==r['pontos']
      report[:rotas][id]=JSON.parse(g.get_attribute('FluxoV07','portas'))
    end
    raise 'Exportação falhou' unless m.active_view.write_image(:filename=>File.join(out,'vistas',id+'.png'),:width=>1500,:height=>1040,:antialias=>true)
  end
  report[:sketchup]=Sketchup.version;report[:bytes]=File.size(target)
  File.write(File.join(out,'REABERTURA_V08.json'),JSON.pretty_generate(report))
rescue Exception=>e
  File.write(File.join(out,'erro_sketchup.txt'),([e.message]+e.backtrace).join("\n"))
ensure
  Sketchup.quit
end
