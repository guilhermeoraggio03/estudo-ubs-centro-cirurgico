# encoding: UTF-8
require 'fileutils'
require 'json'
module RevisaoArquiteturaV03
  extend self
  BASE = File.expand_path('../..', File.dirname(__FILE__))
  SOURCE = File.join(BASE, 'SAIDA_3D_FINAL_2026-11-16', 'modelo', 'UNIDADE_SAUDE_HA1_3D_FINAL_2017.skp')
  OUTPUT = File.join(BASE, 'SAIDA_REVISAO_AULAS_3_A_7', 'modelo', 'UNIDADE_SAUDE_HA1_REVISAO_V03_2017.skp')
  def point(x,y,z)
    Geom::Point3d.new((x+5).m,(y+7).m,z.m)
  end
  def face(group, coords, mat)
    f=group.entities.add_face(coords.map{|a|point(*a)})
    raise 'Falha criando painel' unless f
    f.material=mat; f.back_material=mat
    f
  end
  def contar(entities, counts)
    entities.grep(Sketchup::Group).each do |g|
      counts.keys.each{|k| counts[k]+=1 if g.attribute_dictionary(k,false)}
      contar(g.entities,counts)
    end
    counts
  end
  def run
    raise 'Fonte nao encontrada' unless File.file?(SOURCE)
    unless File.basename(Sketchup.active_model.path)==File.basename(SOURCE)
      raise 'Falha ao abrir fonte' unless Sketchup.open_file(SOURCE)
    end
    model=Sketchup.active_model
    expected={'Ambiente'=>46,'Equipamento'=>118,'Porta'=>56,'Janela'=>19,'Infraestrutura'=>84}
    actual=contar(model.entities,Hash[expected.keys.map{|k| [k,0]}])
    raise 'Contagens fonte divergentes: '+actual.inspect unless actual==expected
    original=model.entities.grep(Sketchup::Group).find{|g|g.name=='ESTUDO_H_A1_ORIGINAL'}
    raise 'Grupo original ausente' unless original
    areas_before=original.attribute_dictionary('QuadroAreas',false).to_a
    model.start_operation('Revisao arquitetura aulas 3 e 4', true)
    layer=model.layers.add('V03_Arquitetura_privacidade_sinalizacao')
    curtain=model.materials.add('V03_Cortina_privacidade'); curtain.color=Sketchup::Color.new(205,226,224); curtain.alpha=0.82
    sign=model.materials.add('V03_Sinalizacao_azul'); sign.color=Sketchup::Color.new(28,87,106)
    root=model.entities.add_group; root.name='V03 | Privacidade RPA e orientacao de acessos'; root.layer=layer
    root.set_attribute('Revisao_V03','natureza','estudo preliminar; dimensoes e operacao a validar')
    g=root.entities.add_group;g.name='RPA | cortina de privacidade entre duas posicoes | retratil'
    face(g,[[18.55,16.0,0.30],[18.55,18.1,0.30],[18.55,18.1,2.20],[18.55,16.0,2.20]],curtain)
    g.set_attribute('Revisao_V03','observacao','Cortina retratil representada fechada; validar acesso lateral, observacao, higienizacao e trilho')
    [['ACESSO APS',8.13,0.22,1.50],['ACESSO CIRURGICO',23.40,0.22,1.50],['ACESSO CONTROLADO PACIENTE',16.25,7.57,1.50],['ACESSO CONTROLADO EQUIPE',23.40,7.57,1.50]].each do |name,x,y,z|
      sg=root.entities.add_group;sg.name='Sinalizacao | '+name
      face(sg,[[x,y,z],[x+0.35,y,z],[x+0.35,y,z+0.18],[x,y,z+0.18]],sign)
      sg.set_attribute('Revisao_V03','texto',name)
      tg=sg.entities.add_group;tg.name='Texto da placa'
      tg.entities.add_3d_text(name.split(' ').join("\n"),TextAlignLeft,'Arial',false,false,0.025.m,0,0,true,0)
      tg.entities.grep(Sketchup::Face).each{|f|f.material='white';f.back_material='white'}
      tg.transform!(Geom::Transformation.rotation(ORIGIN,X_AXIS,90.degrees))
      tg.transform!(Geom::Transformation.translation(point(x+0.015,y-0.002,z+0.16)-ORIGIN))
    end
    infra_script=File.join(File.dirname(__FILE__),'infra_v03.rb')
    raise 'Script de infraestrutura V03 ausente' unless File.file?(infra_script)
    load infra_script
    InfraV03.adicionar(model)
    actual=contar(model.entities,Hash[expected.keys.map{|k| [k,0]}])
    raise 'Contagens V03 divergentes: '+actual.inspect unless actual==expected
    raise 'Quadro de areas alterado' unless original.attribute_dictionary('QuadroAreas',false).to_a==areas_before
    model.commit_operation
    model.pages.each do |p|
      model.pages.selected_page=p
      model.layers['V03_Infra_conceitual'].visible=false
      p.update
    end
    model.pages.selected_page=model.pages.find{|p|p.name=='14_3D_RPA_CORTE_110'}
    view=model.active_view
    pg=model.pages.add('V03_ARQUITETURA_PRIVACIDADE_RPA')
    pg.use_camera=true
    view.camera=Sketchup::Camera.new(point(22,10,15),point(20,17,0.8),[0,0,1],false)
    view.camera.height=12.m
    pg.update
    model.layers['V03_Infra_conceitual'].visible=true
    tech=model.pages.add('V03_INFRA_CONCEITUAL_FORRO')
    cam=Sketchup::Camera.new(point(17.4,14.5,80),point(17.4,14.5,0),[0,1,0],false);cam.height=42.m;view.camera=cam
    tech.update
    model.pages.selected_page=pg
    FileUtils.mkdir_p(File.dirname(OUTPUT))
    raise 'Falha ao salvar copia 2017' unless model.save(OUTPUT,Sketchup::Model::VERSION_2017)
    raise 'Falha ao reabrir V03' unless Sketchup.open_file(OUTPUT)
    model=Sketchup.active_model
    after=contar(model.entities,Hash[expected.keys.map{|k| [k,0]}])
    raise 'Contagens reabertas divergentes' unless after==expected
    File.write(File.join(BASE,'SAIDA_REVISAO_AULAS_3_A_7','VALIDACAO_REABERTURA_V03.json'),JSON.pretty_generate({:reaberto=>true,:versao=>Sketchup.version,:caminho=>model.path,:bytes=>File.size(OUTPUT),:contagens=>after,:cenas=>model.pages.map{|p|p.name},:areas_inalteradas=>true}))
    SKETCHUP_CONSOLE.hide
    puts 'V03 arquitetura salva: '+OUTPUT
  rescue Exception=>e
    model.abort_operation if model
    puts 'ERRO V03: '+e.message+"\n"+e.backtrace.join("\n")
    raise
  end
end
RevisaoArquiteturaV03.run
