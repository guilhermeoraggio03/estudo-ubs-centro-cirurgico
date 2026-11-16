# encoding: UTF-8
# Reservas graficas de estudo; sem abrir/salvar ou iniciar operacao.
module EletricaV04
  def self.adicionar(model)
    tag=model.layers.add('V04_Eletrica_reservas_conceituais')
    root=model.entities.add_group
    root.name='V04 | Reservas eletricas e supervisao | conceitual'
    root.layer=tag
    root.set_attribute('ReservaV04','natureza','reserva conceitual; nao e equipamento, circuito nem instalacao executiva')
    root.set_attribute('ReservaV04','coordenadas','JSON local transladado +5 m X e +7 m Y')
    p=lambda{|x,y,z| Geom::Point3d.new((x+5).m,(y+7).m,z.m)}
    cores={ 'NORMAL'=>[64,110,154], 'SEGURANCA'=>[224,150,57], 'IT?'=>[101,159,120], 'ALARME'=>[214,169,43], 'PE'=>[67,150,111] }
    mats={}
    cores.each{|k,c| m=model.materials.add('V04_'+k); m.color=Sketchup::Color.new(*c); mats[k]=m}
    # Paineis volumetricos na face sul da sala C14; faixa central e acesso D60 livres.
    [['NORMAL',26.85],['SEGURANCA',28.65],['IT?',30.45]].each do |nome,x|
      g=root.entities.add_group; g.name='C14 | reserva '+nome+' | dimensao grafica'
      g.set_attribute('ReservaV04','tipo','reserva '+nome+'; posicao e dimensoes a validar')
      f=g.entities.add_face([p.call(x,26.32,0.55),p.call(x+1.20,26.32,0.55),p.call(x+1.20,26.32,2.05),p.call(x,26.32,2.05)])
      raise 'Falha no painel' unless f
      f.material=mats[nome];f.back_material=mats[nome];f.pushpull(-0.16.m)
      root.entities.add_text('C14 | '+nome+' | RESERVA',p.call(x+0.15,26.42,2.18))
    end
    # Marcadores na face interna e acima do piso, simbolizando alarme optico/acustico.
    [['C10',26.75,19.82],['C11',23.58,19.65]].each do |cod,x,y|
      g=root.entities.add_group;g.name=cod+' | simbolo anunciador de isolamento'
      g.set_attribute('ReservaV04','tipo','simbolo de annunciador visual e sonoro; alcance e posicao verificar')
      f=g.entities.add_face([p.call(x,y,1.65),p.call(x+0.16,y,1.65),p.call(x+0.16,y,1.85),p.call(x,y,1.85)])
      f.material=mats['ALARME']; f.back_material=mats['ALARME'];f.pushpull(0.04.m)
      root.entities.add_text(cod+' | ALARME IT? visual + sonoro',p.call(x,y,2.00))
    end
    # Vínculo simbólico curto dentro de cada ambiente; não representa condutor ou trajeto.
    [['C10',31.65,19.70],['C11',22.80,19.90]].each do |cod,x,y|
      g=root.entities.add_group;g.name=cod+' | equipotencializacao esquematica'
      g.set_attribute('ReservaV04','tipo','vinculo equipotencial esquematico; conexoes e ensaios pendentes')
      g.entities.add_line(p.call(x,y,1.15),p.call(x+0.35,y,1.15))
      g.entities.add_line(p.call(x+0.175,y,1.15),p.call(x+0.175,y,1.35))
      g.entities.add_text(cod+' | PE/equipotencializacao: esquema',p.call(x,y,1.45))
    end
    root.entities.add_text('C14 | acesso e area de manutencao a dimensionar; compatibilizar HVAC',p.call(28.0,27.20,2.45))
    root
  end
end
