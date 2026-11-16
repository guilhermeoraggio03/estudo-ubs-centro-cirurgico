# encoding: UTF-8
# Reservas gráficas conceituais, não equipamentos ou instalações executivas.
module InfraV03
  def self.adicionar(model)
    group = model.active_entities.add_group
    group.layer=model.layers.add('V03_Infra_conceitual')
    group.name = 'INFRA_V03_RESERVAS_CONCEITUAIS_NAO_EQUIPAMENTOS'
    e = group.entities
    # Coordenadas locais JSON + (5,7)m; cotas acima do piso, sem ocupação do chão.
    pt = lambda { |x,y,z| Geom::Point3d.new((x+5).m,(y+7).m,z.m) }
    # Traçados aéreos esquemáticos, não dutos nem trajetos validados.
    [[6.9,5.6,6.9,27.5],[25.2,8.0,25.2,27.2],[25.2,27.2,29.0,27.2]].each do |a|
      e.add_line(pt.call(a[0],a[1],3.05),pt.call(a[2],a[3],3.05))
    end
    [ ['Rota técnica APS - hipótese no forro',6.9,16.0,3.15],
      ['Rota técnica CC - hipótese no forro',25.2,17.0,3.15],
      ['C14: reserva quadros normal / segurança / IT? - posição pendente',28.0,27.0,3.25],
      ['C14: área de manutenção a dimensionar; acesso e conflito HVAC pendentes',28.0,27.5,3.35],
      ['Legenda: N normal; E segurança a validar; IT? hipótese; sem dimensionamento',18.0,29.5,3.4] ].each do |s|
      e.add_text(s[0],pt.call(s[1],s[2],s[3]))
    end
    group.set_attribute('InfraV03','natureza','reservas conceituais; não contabilizar como equipamento')
    group.set_attribute('InfraV03','origem','programa_geometria_v02.json: coordenadas locais +5m X +7m Y')
    group
  rescue Exception
    model.abort_operation
    raise
  end
end
