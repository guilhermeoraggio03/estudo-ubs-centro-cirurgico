# encoding: UTF-8
# SketchUp 2017 / Ruby 2.2. Geometria original e revisável.
require 'json'
require 'fileutils'
load File.join(File.dirname(__FILE__),'biblioteca_sketchup.rb')
module EstudoUBSCC
  FINAL3D=File.dirname(File.dirname(__FILE__))
  def progresso(msg)
    File.open(File.join(FINAL3D,'PROGRESSO_3D.txt'),'a'){|f|f.puts(Time.now.to_s+' '+msg)}
    puts msg
  end
  def importar_paredes(nome,tag,meshdata,material,hide_all=false)
    g=group(@root.entities,nome,tag)
    mesh=Geom::PolygonMesh.new(meshdata['vertices'].length,meshdata['faces'].length)
    meshdata['vertices'].each{|p|mesh.add_point(p3(*p))}
    meshdata['faces'].each{|ids|mesh.add_polygon(ids.map{|i|i+1})}
    g.entities.add_faces_from_mesh(mesh,0,material,material)
    g.entities.grep(Sketchup::Edge).each do |e|
      fs=e.faces
      e.hidden=true if hide_all || (fs.length==2 && fs[0].normal.dot(fs[1].normal)>0.99999)
    end
    g.set_attribute('Construcao','espessura_referencia_m',0.2)
    g.set_attribute('Construcao','altura_paredes_m',3.8)
    g.set_attribute('Construcao','fonte','programa_geometria_v02.json; vãos revisados, sem traçado de referência')
    g
  end
  def moldura(parent,n,axis,x,y,z,w,h,tag,mm)
    t=0.045;depth=0.12
    if axis=='h'
      [[x-w/2.0-t,y-depth/2.0,z,t,depth,h],[x+w/2.0,y-depth/2.0,z,t,depth,h],[x-w/2.0,y-depth/2.0,z,w,depth,t],[x-w/2.0,y-depth/2.0,z+h-t,w,depth,t]].each_with_index{|a,i|box(parent,n+' perfil '+i.to_s,tag,*a,mm) unless z==0 && i==2}
    else
      [[x-depth/2.0,y-w/2.0-t,z,depth,t,h],[x-depth/2.0,y+w/2.0,z,depth,t,h],[x-depth/2.0,y-w/2.0,z,depth,w,t],[x-depth/2.0,y-w/2.0,z+h-t,depth,w,t]].each_with_index{|a,i|box(parent,n+' perfil '+i.to_s,tag,*a,mm) unless z==0 && i==2}
    end
  end
  def sinal_frente(parent,txt,x,y,z,size)
    g=group(parent,'Letreiro '+txt,'3D_Fachadas')
    g.entities.add_3d_text(txt,TextAlignLeft,'Arial',true,false,size.m,0,0,true,0.006.m)
    g.entities.grep(Sketchup::Face).each{|f|f.material=@white;f.back_material=@white}
    bb=g.bounds
    g.transform!(Geom::Transformation.translation(Geom::Vector3d.new(-bb.center.x,-bb.min.y,-bb.min.z)))
    g.transform!(Geom::Transformation.rotation(ORIGIN,X_AXIS,90.degrees))
    g.transform!(Geom::Transformation.translation(p3(x,y,z)-ORIGIN))
    g
  end
  def coberturas_finais
    rg=group(@root.entities,'Coberturas completas | lajes, platibandas, arremates e marquises','3D_Coberturas')
    envelopes=[[0,0,13.8,29],[16,0,18.8,29],[-2.8,18.8,2.6,3.6],[29.8,31.8,4.4,3.4]]
    envelopes.each_with_index do |a,i|
      x,y,w,h=a;tag='3D_Coberturas'
      g=group(rg.entities,'Cobertura pavilhao/apoio '+(i+1).to_s,tag)
      box(g.entities,'Fechamento superior +3.80',tag,x,y,3.8,w,h,0.12,@white)
      [[x,y,w,0.18],[x,y+h-0.18,w,0.18],[x,y,0.18,h],[x+w-0.18,y,0.18,h]].each_with_index do |q,k|
        box(g.entities,'Platibanda '+k.to_s,tag,q[0],q[1],3.92,q[2],q[3],0.43,@white)
        box(g.entities,'Rufo indicativo '+k.to_s,tag,q[0],q[1],4.35,q[2],q[3],0.035,@metal)
      end
      # Plano de cobertura dentro da platibanda; sem cálculo estrutural/hidráulico.
      box(g.entities,'Plano interno de cobertura - drenagem a projetar',tag,x+0.25,y+0.25,3.94,w-0.5,h-0.5,0.045,@roof)
      # Frisos indicativos do revestimento superior, não telhas de fabricante.
      (1...(w/0.75).floor).each{|k|line(g.entities,[x+0.25+k*0.73,y+0.25,3.987],[x+0.25+k*0.73,y+h-0.25,3.987],@roofline)}
      g.set_attribute('Cobertura','projecao_m2',w*h)
      g.set_attribute('Cobertura','status','Hipótese arquitetônica; estrutura, impermeabilização e drenagem pendentes')
    end
    [[13.8,0,2.2,29],[16,29,18.8,2.2],[13.1,-7,3.6,7]].each_with_index do |a,i|
      x,y,w,h=a;tag='3D_Coberturas'
      g=group(rg.entities,'Marquise contabilizada '+i.to_s,tag)
      box(g.entities,'Cobertura leve',tag,x,y,3.42,w,h,0.14,@white)
      # Faixa de borda permanece integralmente dentro da projeção contabilizada.
      box(g.entities,'Testeira teal',tag,x,y,3.42,w,0.12,0.23,@teal)
      if i==0
        [2,8,14,20,26].each{|cy|box(g.entities,'Mao francesa conceitual fora da faixa livre',tag,13.8,cy,3.12,2.2,0.06,0.18,@metal)}
      elsif i==1
        [17,23,29,34].each{|cx|box(g.entities,'Apoio marquise fora dos vaos',tag,cx,31.05,0.01,0.10,0.10,3.41,@metal)}
      else
        [[13.12,-6.8],[16.55,-6.8]].each{|cx,cy|box(g.entities,'Pilar periferico baia - validar manobra',tag,cx,cy,0.01,0.10,0.10,3.41,@metal)}
      end
      g.set_attribute('Cobertura','projecao_m2',w*h)
    end
  end
  def esquadrias_finais
    dg=@root.entities.grep(Sketchup::Group).find{|g|g.name.start_with?('Portas -')}
    # Substituição das janelas antigas pelo conjunto de vidro e caixilho compatibilizado.
    dg.entities.grep(Sketchup::Group).select{|g|g.name.start_with?('J-')}.each{|g|g.erase!}
    @data['janelas'].each do |j|
      x,y,w,z,z1=j.values_at('x','y','largura','peitoril','verga');h=z1-z
      g=group(dg.entities,j['codigo']+' | caixilho e vidro','Portas_Janelas')
      j.each{|k,v|g.set_attribute('Janela',k,v)}
      moldura(g.entities,j['codigo'],j['eixo'],x,y,z,w,h,'Portas_Janelas',@metal)
      if j['eixo']=='h'
        box(g.entities,'Vidro', 'Portas_Janelas',x-w/2.0,y-0.014,z,w,0.028,h,@glass)
        box(g.entities,'Montante central','Portas_Janelas',x-0.023,y-0.06,z,0.046,0.12,h,@metal)
        box(g.entities,'Peitoril externo','Portas_Janelas',x-w/2.0-0.04,y-0.16,z-0.04,w+0.08,0.32,0.04,@stone)
      else
        box(g.entities,'Vidro','Portas_Janelas',x-0.014,y-w/2.0,z,0.028,w,h,@glass)
        box(g.entities,'Montante central','Portas_Janelas',x-0.06,y-0.023,z,0.12,0.046,h,@metal)
        pd=(x>13 && x<17) ? 0.20 : 0.32
        box(g.entities,'Peitoril externo','Portas_Janelas',x-pd/2.0,y-w/2.0-0.04,z-0.04,pd,w+0.08,0.04,@stone)
      end
    end
    # Batentes não reduzem o vão livre nominal: ficam para fora do vão.
    @data['portas'].each do |p|
      next if ['open','passbox'].include?(p['tipo'])
      g=dg.entities.grep(Sketchup::Group).find{|q|q.get_attribute('Porta','codigo')==p['codigo']}
      next unless g
      x,y,w=p.values_at('x','y','vao_livre')
      moldura(g.entities,p['codigo'],p['eixo'],x,y,0,w,2.15,'Portas_Janelas',@metal)
    end
  end
  def fachadas_finais
    fg=group(@root.entities,'Fachadas | porticos, frisos, sinalizacao e protecao solar','3D_Fachadas')
    # Faixas frontais sobre a alvenaria existente; não criam área fechada nem novos vãos.
    [[0,13.8],[16,18.8]].each do |x,w|
      box(fg.entities,'Faixa de identificacao frontal','3D_Fachadas',x+0.1,-0.035,2.58,w-0.2,0.055,0.76,@teal)
      box(fg.entities,'Friso superior frontal','3D_Fachadas',x,-0.018,3.58,w,0.035,0.06,@stone)
    end
    sinal_frente(fg.entities,'ATENCAO PRIMARIA',6.9,-0.070,2.82,0.30)
    sinal_frente(fg.entities,'CIRURGIA AMBULATORIAL',25.4,-0.070,2.82,0.31)
    [[5.9,0.18],[7.9,0.18],[18.7,0.18],[20.5,0.18]].each_with_index do |a,i|
      # Faixas verticais sobre a fachada, sem invadir o acesso.
      box(fg.entities,'Marco de entrada '+i.to_s,'3D_Fachadas',a[0],-0.045,0.01,a[1],0.065,2.56,@stone)
    end
    # Brises afastados dos vidros na lateral oeste, com vãos abertos para manutenção.
    @data['janelas'].select{|j|j['eixo']=='v' && j['x']<1}.each do |j|
      w=j['largura'];y=j['y'];z=j['verga']+0.12
      3.times{|i|box(fg.entities,'Lamina horizontal '+j['codigo']+' '+i.to_s,'3D_Fachadas',-0.38,y-w/2.0-0.12,z+i*0.12,0.38,w+0.24,0.035,@wood3)}
    end
  end
  def esfera(parent,name,x,y,z,r,material)
    g=group(parent,name,'3D_Paisagismo')
    rings=8;seg=12
    (0...rings).each do |a|
      lat1=-Math::PI/2+a*Math::PI/rings;lat2=-Math::PI/2+(a+1)*Math::PI/rings
      (0...seg).each do |b|
        t1=b*2*Math::PI/seg;t2=(b+1)*2*Math::PI/seg
        points=[[lat1,t1],[lat1,t2],[lat2,t2],[lat2,t1]].map{|lat,t|p3(x+r*Math.cos(lat)*Math.cos(t),y+r*Math.cos(lat)*Math.sin(t),z+r*Math.sin(lat))}.uniq{|p|p.to_a.map{|v|v.round(5)}}
        f=g.entities.add_face(points) if points.length>=3
        if f;f.material=material;f.back_material=material;end
      end
    end
    g.entities.grep(Sketchup::Edge).each{|e|e.soft=true;e.smooth=true;e.hidden=true}
    g
  end
  def paisagismo_final
    pg=group(@root.entities,'Implantacao acabada | caminhos livres e vegetacao conceitual','3D_Paisagismo')
    # Canteiros apenas em faixas sem portas ou rotas previstas, sem ocupar expansão.
    [[-4.8,-6.8,3.4,18],[-4.8,24,3.4,13.8],[0,-6.8,4.6,2.5],[8.5,-6.8,3.7,2.5],[35.8,-4.6,3.7,25.4],[15,35.6,24.5,2.1]].each_with_index{|a,i|box(pg.entities,'Canteiro '+i.to_s,'3D_Paisagismo',a[0],a[1],-0.001,a[2],a[3],0.018,@grass)}
    [[-3.1,-3.7,1.0],[-3.1,6.0,1.1],[-3.1,26,1.0],[-3.1,34,1.0],[37.7,1.5,1.1],[37.7,13,1.0],[21,36.7,0.8],[30,36.7,0.8]].each_with_index do |a,i|
      x,y,r=a
      g=group(pg.entities,'Arvore conceitual '+i.to_s,'3D_Paisagismo')
      f=g.entities.add_face(g.entities.add_circle(p3(x,y,0.02),[0,0,1],0.09.m,10));f.pushpull(1.8.m);g.entities.grep(Sketchup::Face).each{|q|q.material=@bark;q.back_material=@bark}
      esfera(g.entities,'Copa',x,y,2.45,r,@leaf)
    end
    # Juntas superficiais do passeio frontal e lateral; sem desnível na rota.
    (0..17).each{|i|line(pg.entities,[i*2,-4.1,0.002],[i*2,-0.18,0.002],@joint) unless (13..17).include?(i*2)}
  end
  def modo_3d(roof=true,site=true)
    ['Paredes_planta','Paredes_altas','Coberturas_reserva','Nomes_areas','Cotas','Fluxos','Infra_reservas'].each{|n|layer(n,false)}
    layer('3D_Paredes',true);layer('3D_Fachadas',true);layer('3D_Coberturas',roof);layer('3D_Paisagismo',site);layer('Implantacao',site)
  end
  def camera3d(eye,target,height,name,roof=true,site=true)
    modo_3d(roof,site)
    cam=Sketchup::Camera.new(p3(*eye),p3(*target),[0,0,1],false);cam.height=height.m
    @model.active_view.camera=cam
    pg=@model.pages.add(name);pg.use_camera=true;pg.use_hidden_layers=true;pg.use_rendering_options=false;pg.update
  end
  def run_final3d
    original=File.join(File.dirname(FINAL3D),'SAIDA_ESTUDO_UBS_CC','modelo','UBS_CC_HA1_SketchUp2017.skp')
    raise 'Falha ao abrir original' unless Sketchup.open_file(original)
    @model=Sketchup.active_model;@data=JSON.parse(File.read(File.join(FINAL3D,'programa_geometria_v02.json'),:encoding=>'UTF-8'))
    @root=@model.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
    @model.start_operation('Concluir 3D arquitetonico V02',true)
    progresso('Modelo original aberto; inicio V02')
    @white=mat('3D | pintura mineral clara','#F3F0E8');@metal=mat('3D | aluminio grafite','#485A5E');@teal=mat('3D | faixa verde petroleo','#245F64');@stone=mat('3D | pedra cinza clara','#B9BCB3');@wood3=mat('3D | laminas amadeiradas','#B29570');@roof=mat('3D | cobertura clara','#CDD1D0');@roofline=mat('3D | juntas cobertura','#B9C2C0')
    @grass=mat('3D | forracao','#B3C29C');@leaf=mat('3D | copa vegetal','#829B72');@bark=mat('3D | tronco','#93806B');@joint=mat('3D | juntas passeio','#C8C9C3')
    @glass=@model.materials['Vidro azul'];@glass.color=Sketchup::Color.new(147,191,198);@glass.alpha=0.40
    @ink=@model.materials['Tinta desenho']
    @model.materials['Paredes cinza'].color=@white.color
    @model.materials['Pavimento externo'].color=Sketchup::Color.new(224,222,212)
    @root.entities.grep(Sketchup::Group).select{|g|g.name.start_with?('Paredes ') || g.name.start_with?('Paredes -')}.each{|g|g.erase!}
    mm=JSON.parse(File.read(File.join(FINAL3D,'malha_paredes.json'),:encoding=>'UTF-8'))
    importar_paredes('Paredes continuas completas | v02','3D_Paredes',mm['completa'],@white,true)
    importar_paredes('Paredes planta 1.10m | v02','Paredes_planta',mm['planta_ate_1_10m'],@white,false)
    progresso('Paredes unificadas e janela J-C01 corrigida')
    esquadrias_finais
    progresso('Caixilhos, vidros e batentes completos')
    load File.join(FINAL3D,'scripts','mobiliario_3d.rb')
    mobiliario_final
    progresso('118 equipamentos/reservas mantidos com mobiliario 3D')
    coberturas_finais;fachadas_finais;paisagismo_final
    progresso('Coberturas fachadas e implantacao completas')
    @root.set_attribute('Revisao','versao_3d','V02 2026-11-16')
    @root.set_attribute('Revisao','alteracao_J_C01','x22.10 largura2.00; porta D30 preservada')
    @root.set_attribute('Revisao','altura_parede',3.8)
    @root.set_attribute('Revisao','cobertura_projecao_m2',1100.08)
    @model.description='Estudo preliminar original H-A1 V02 3D finalizado. APS + 1 cirurgia + 2 RPA + CME local. Terreno45x45m e norte hipotéticos. Paredes3.80m, forro2.80m. Coberturas/fachadas/mobiliário conceituais; revisar e assinar antes de licenciamento/obra. Ver memorial e auditoria.'
    @model.commit_operation
    ro=@model.rendering_options
    {'RenderMode'=>2,'FaceColorMode'=>1,'DrawGround'=>false,'DrawHorizon'=>false,'DisplaySketchAxes'=>false,'DrawSilhouettes'=>false,'EdgeColorMode'=>0,'BackgroundColor'=>Sketchup::Color.new(247,247,244)}.each{|k,v|ro[k]=v}
    @model.shadow_info['UseSunForAllShading']=false;@model.shadow_info['Light']=70;@model.shadow_info['Dark']=30
    @model.options['PageOptions']['ShowTransition']=false;@model.options['PageOptions']['TransitionTime']=0.0
    @model.styles.update_selected_style
    # Compatibilizar cenas anteriores com a nova alvenaria e separar apresentação externa.
    @model.pages.each do |p|
      @model.pages.selected_page=p
      ['3D_Paredes','3D_Coberturas','3D_Fachadas','3D_Paisagismo'].each{|n|layer(n,false)}
      layer('Paredes_planta',true);layer('Paredes_altas',false);layer('Coberturas_reserva',false)
      if p.name.start_with?('06_');modo_3d(false,true);end
      p.use_rendering_options=false;p.update
    end
    camera3d([61,-52,48],[17,13,1.5],51,'08_3D_EXTERIOR_GERAL')
    camera3d([-34,-43,25],[16,10,1.8],43,'09_3D_FACHADAS_ACESSOS')
    camera3d([56,65,48],[17,17,1.5],50,'10_3D_SERVICO_CME_TECNICAS')
    camera3d([51,-35,54],[17.4,14.5,0.9],46,'11_3D_INTERIOR_SEM_COBERTURA',false,true)
    camera3d([40,7,30],[25,18.5,0.8],23,'12_3D_CIRURGIA_RPA_CME',false,false)
    camera3d([34,10,6.7],[29.5,17,1],10,'13_3D_SALA_CIRURGICA',false,false)
    @model.pages.selected_page=@model.pages.find{|p|p.name=='08_3D_EXTERIOR_GERAL'}
    FileUtils.mkdir_p(File.join(FINAL3D,'modelo'))
    final=File.join(FINAL3D,'modelo','UNIDADE_SAUDE_HA1_3D_FINAL_2017.skp')
    raise 'Falha ao salvar2017' unless @model.save(final,Sketchup::Model::VERSION_2017)
    progresso('SKP V02 salvo '+File.size(final).to_s+' bytes')
    raise 'Falha ao reabrir3D' unless Sketchup.open_file(final)
    @model=Sketchup.active_model;@root=@model.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
    rooms=@root.entities.grep(Sketchup::Group).select{|g|g.get_attribute('Ambiente','codigo')}
    areas=rooms.map do |g|
      code=g.get_attribute('Ambiente','codigo');r=@data['ambientes'].find{|a|a['codigo']==code}
      area=g.entities.grep(Sketchup::Face).select{|f|f.normal.z.abs>0.99 && f.vertices.all?{|v|v.position.z.abs<0.001}}.inject(0.0){|s,f|s+f.area}/1.m.to_f**2
      {'codigo'=>code,'area_json'=>r['area_proposta'],'area_skp'=>area,'delta'=>area-r['area_proposta']}
    end
    counts=Hash.new(0);zeros=[]
    visit=lambda do |ents|
      ents.each do |e|
        if e.is_a?(Sketchup::Group)
          ['Ambiente','Equipamento','Porta','Janela','Infraestrutura'].each{|k|counts[k]+=1 if e.attribute_dictionary(k,false)}
          visit.call(e.entities)
        elsif e.is_a?(Sketchup::Edge)
          zeros<<e.entityID if e.length<1e-7
        end
      end
    end
    visit.call(@root.entities)
    raise 'Ambientes ou areas divergentes' unless rooms.length==46 && areas.all?{|a|a['delta'].abs<0.01}
    raise 'Equipamentos/portas divergentes' unless counts['Equipamento']==118 && counts['Porta']==56
    raise 'Arestas nulas' unless zeros.empty?
    report={'reabertura_real'=>true,'versao'=>Sketchup.version,'caminho'=>@model.path,'bytes'=>File.size(final),'contagens'=>counts,'cenas'=>@model.pages.map{|p|p.name},'areas_medidas'=>areas,'soma_poligonos_m2'=>areas.inject(0.0){|s,a|s+a['area_skp']},'arestas_nulas'=>zeros,'paredes_altura_m'=>3.8,'projecao_coberturas_m2'=>1100.08,'correcao'=>'J-C01 deslocada22.10m e largura2.00m; sem sobreposicao D30','limites'=>'Sem cálculo estrutural, drenagem, clínica, incêndio ou instalações; estudo preliminar'}
    File.write(File.join(FINAL3D,'VALIDACAO_3D_REABERTO.json'),JSON.pretty_generate(report))
    progresso('REABERTO E VALIDADO:46ambientes 118equipamentos 56portas')
    SKETCHUP_CONSOLE.hide
    true
  rescue Exception=>e
    @model.abort_operation rescue nil
    File.write(File.join(FINAL3D,'ERRO_3D.txt'),e.message+"\n"+e.backtrace.join("\n"))
    puts e.message;puts e.backtrace;false
  end
end
EstudoUBSCC.run_final3d
