# encoding: UTF-8
require 'json'
module EstudoUBSCC
  def walk(ents,&blk)
    ents.each{|e|blk.call(e);walk(e.entities,&blk) if e.is_a?(Sketchup::Group)}
  end
  def validar_exportar
    @model=Sketchup.active_model
    @data=JSON.parse(File.read(File.join(BASE,'dados.json'),:encoding=>'UTF-8'))
    @root=@model.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
    raise 'Raiz ausente' unless @root
    @model.start_operation('Revisao materiais e metadados',true)
    @ink=@model.materials['Tinta desenho'];@wood=@model.materials['Portas'];@equip=@model.materials['Equipamentos']
    fg=@root.entities.grep(Sketchup::Group).find{|g|g.name.start_with?('Mobiliario e equipamentos')}
    unless fg.entities.grep(Sketchup::Group).any?{|g|g.get_attribute('Equipamento','codigo')=='C10-FOCO'}
      e=@data['equipamentos_geometria'].find{|q|q['codigo']=='C10-FOCO'}
      g=group(fg.entities,e['codigo']+' '+e['nome'],'Mobiliario')
      g.entities.add_circle(p3(e['x']+e['w']/2.0,e['y']+e['h']/2.0,2.7),[0,0,1],(e['w']/2.0).m,32)
      e.each{|k,v|g.set_attribute('Equipamento',k,v)}
    end
    # Regenerar folhas com divisão real: largura 1m também usa meia largura 0,50m.
    dg=@root.entities.grep(Sketchup::Group).find{|g|g.name.start_with?('Portas -')}
    dg.entities.grep(Sketchup::Group).select{|g|g.get_attribute('Porta','codigo')}.each{|g|g.erase!}
    @data['portas'].each do |p|
      g=group(dg.entities,p['codigo']+' '+p['de']+' > '+p['para']+' '+p['tipo'],'Portas_Janelas')
      p.each{|k,v|g.set_attribute('Porta',k,v)}
      x,y,w,s=p.values_at('x','y','vao_livre','lado');w=w.to_f;t=p['tipo']
      if t=='open'
        if p['eixo']=='h';line(g.entities,[x-w/2.0,y,0.02],[x+w/2.0,y,0.02])
        else;line(g.entities,[x,y-w/2.0,0.02],[x,y+w/2.0,0.02]);end
      elsif t=='passbox'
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
        n=t=='double' ? 2 : 1;l=w/n.to_f
        n.times do |k|
          sign=k==1 ? -1 : 1
          if p['eixo']=='h'
            hx=x-w/2.0+k*w;hy=y
            box(g.entities,p['codigo']+' folha '+k.to_s,'Portas_Janelas',hx-0.02,hy+[s*l,0].min,0,0.04,l,2.1,@wood)
            pts=(0..16).map{|i|a=i*Math::PI/32.0;p3(hx+sign*l*Math.cos(a),hy+s*l*Math.sin(a),1.15)}
          else
            hx=x;hy=y-w/2.0+k*w
            box(g.entities,p['codigo']+' folha '+k.to_s,'Portas_Janelas',hx+[s*l,0].min,hy-0.02,0,l,0.04,2.1,@wood)
            pts=(0..16).map{|i|a=i*Math::PI/32.0;p3(hx+s*l*Math.sin(a),hy+sign*l*Math.cos(a),1.15)}
          end
          g.entities.add_curve(pts)
        end
      end
    end
    @root.entities.grep(Sketchup::Group).each do |g|
      c=g.get_attribute('Ambiente','codigo')
      next unless c
      sec=g.get_attribute('Ambiente','setor')
      r=@data['ambientes'].find{|q|q['codigo']==c}
      r.each{|k,v|g.set_attribute('Ambiente',k,v.is_a?(Array)||v.is_a?(Hash) ? JSON.generate(v) : v) unless v.nil?} if r
      m=@model.materials['Piso_'+sec]
      g.entities.grep(Sketchup::Face).each{|f|f.material=m;f.back_material=m}
    end
    # Texto com quebras reais; substituir identificações externas usadas pelo gerador.
    site=@root.entities.grep(Sketchup::Group).find{|g|g.name.start_with?('Terreno hipotetico')}
    site.entities.grep(Sketchup::Group).select{|g|['Norte','Reserva','Alerta'].include?(g.name)}.each{|g|g.erase!}
    @ink=@model.materials['Tinta desenho']
    text(site.entities,'Norte',"N PROJETO\nHIPOTESE",36,33,0.06,0.25,'Implantacao')
    text(site.entities,'Reserva',"EXPANSAO 48 m2\nNAO CONSTRUIDA",6,34,0.07,0.22,'Implantacao')
    text(site.entities,'Alerta',"ESTUDO PRELIMINAR ORIGINAL - H-A1\nTerreno e norte hipoteticos; validar especialidades e licenciamento",17,-5,0.08,0.28,'Implantacao')
    @model.commit_operation
    @model.rendering_options['RenderMode']=2
    @model.rendering_options['FaceColorMode']=1
    @model.rendering_options['Texture']=false
    @model.rendering_options['DrawGround']=false
    @model.rendering_options['DrawHorizon']=false
    @model.rendering_options['BackgroundColor']=Sketchup::Color.new(255,255,255)
    @model.styles.update_selected_style
    @model.pages.each{|pg|pg.use_rendering_options=false}
    @model.pages.selected_page=@model.pages[0]
    layer('Paredes_altas',false);layer('Fluxos',false);layer('Infra_reservas',false);layer('Implantacao',true);layer('Coberturas_reserva',false);layer('Cotas',true)
    top(17.4,14.5,46);@model.active_view.camera.aspect_ratio=1.14
    @model.pages[0].update
    dest=File.read(File.join(BASE,'destino.txt'),:encoding=>'UTF-8').strip
    final=File.join(dest,'UBS_CC_HA1_SketchUp2017.skp')
    raise 'Salvamento final falhou' unless @model.save(final,Sketchup::Model::VERSION_2017)
    # Reabertura real do arquivo da pasta de entrega, inclusive caminho Unicode.
    opened=Sketchup.open_file(final)
    raise 'Reabertura falhou' unless opened
    @model=Sketchup.active_model
    @root=@model.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
    raise 'Arquivo reaberto sem modelo' unless @root
    rooms=@root.entities.grep(Sketchup::Group).select{|g|g.get_attribute('Ambiente','codigo')}
    measured={};rooms.each do |g|
      faces=g.entities.grep(Sketchup::Face).select{|f|f.normal.z.abs>0.99 && f.vertices.all?{|v|v.position.z.abs<0.001}}
      measured[g.get_attribute('Ambiente','codigo')]=faces.inject(0.0){|s,f|s+f.area}/(1.m.to_f**2)
    end
    objects=[];doors=[];infra=[];zeros=[];loose=[]
    walk(@root.entities){|e|
      if e.is_a?(Sketchup::Group)
        objects<<e.get_attribute('Equipamento','codigo') if e.get_attribute('Equipamento','codigo')
        doors<<e.get_attribute('Porta','codigo') if e.get_attribute('Porta','codigo')
        infra<<e.get_attribute('Infraestrutura','ambiente') if e.get_attribute('Infraestrutura','ambiente')
      elsif e.is_a?(Sketchup::Edge)
        zeros<<e.entityID if e.length<0.0000001
      end
    }
    diffs=@data['ambientes'].map{|r|{:codigo=>r['codigo'],:programa=>r['area_proposta'],:sketchup_m2=>measured[r['codigo']],:delta=>measured[r['codigo']] ? (measured[r['codigo']]-r['area_proposta']).round(6) : nil}}
    raise 'Area nativa divergente' if diffs.any?{|v|v[:delta].nil? || v[:delta].abs>0.01}
    raise 'Contagem de ambientes incorreta' unless rooms.length==46
    File.write(File.join(BASE,'diagnostico_modelo.json'),JSON.pretty_generate({:equipamentos=>objects,:portas=>doors,:infra=>infra,:missing=>@data['equipamentos_geometria'].map{|e|e['codigo']}-objects,:extra=>objects-@data['equipamentos_geometria'].map{|e|e['codigo']},:rendering=>@model.rendering_options.to_a.map{|k,v|[k,v.respond_to?(:to_a) ? v.to_a : v]},:materiais=>@model.materials.map{|m|[m.name,m.color.to_a]}}))
    raise 'Contagem equipamentos incorreta: '+objects.length.to_s unless objects.length==118
    raise 'Aresta nula remanescente' unless zeros.empty?
    report={:reaberto=>opened,:caminho_reaberto=>@model.path,:sketchup=>Sketchup.version,:unidade=>@model.options['UnitsOptions']['LengthUnit'],:precisao=>@model.options['UnitsOptions']['LengthPrecision'],:ambientes=>rooms.length,:equipamentos_reservas=>objects.length,:portas_aberturas=>doors.length,:pontos_infra=>infra.length,:cenas=>@model.pages.map{|p|p.name},:arestas_nulas=>zeros,:areas_nativas=>diffs,:soma_areas_nativas=>measured.values.inject(0.0,:+),:bytes_skp=>File.size(final),:piso_ubs_cor=>@model.materials['Piso_UBS'].color.to_a,:render_mode=>@model.rendering_options['RenderMode']}
    File.write(File.join(dest,'VALIDACAO_REABERTURA.json'),JSON.pretty_generate(report))
    return true if @somente_validar
    # Exports nativos do modelo reaberto, independentes das pranchas vetoriais.
    outputs=[]
    [['01_Planta_geral','MODELO_PLANTA_GERAL.png',3200,2800],['03_Fluxos','MODELO_FLUXOS.png',3200,2800],['04_Bloco_cirurgico','MODELO_BLOCO_CC_CME.png',1850,2500],['06_Volumetria_sem_cobertura','MODELO_VOLUMETRIA.png',2400,1600],['07_Cirurgia_RPA_CME_ampliada','MODELO_CIRURGIA_RPA_CME_AMPLIADA.png',1900,2000]].each do |sn,fn,w,h|
      pg=@model.pages.find{|p|p.name==sn};@model.pages.selected_page=pg
      @model.active_view.refresh
      result=@model.active_view.write_image(:filename=>File.join(dest,fn),:width=>w,:height=>h,:antialias=>true,:transparent=>false)
      outputs<<{:nome=>fn,:resultado=>result,:bytes=>File.size(File.join(dest,fn))}
    end
    @model.pages.selected_page=@model.pages[0]
    @model.active_view.refresh
    File.write(File.join(dest,'EXPORTACOES_NATIVAS.json'),JSON.pretty_generate(outputs))
    puts JSON.generate({:reaberto=>true,:ambientes=>rooms.length,:equipamentos=>objects.length,:portas=>doors.length,:infra=>infra.length,:area=>measured.values.inject(0.0,:+),:exports=>outputs})
    true
  rescue Exception=>e
    File.write(File.join(BASE,'ERRO_VALIDACAO.txt'),e.message+"\n"+e.backtrace.join("\n"))
    puts e.message;puts e.backtrace;false
  end
end
EstudoUBSCC.validar_exportar
