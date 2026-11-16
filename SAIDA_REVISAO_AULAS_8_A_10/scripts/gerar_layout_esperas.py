import json
from pathlib import Path
from shapely.geometry import box, Point, LineString, Polygon
from shapely.ops import unary_union
root=Path(__file__).resolve().parents[2]; out=root/'SAIDA_REVISAO_AULAS_8_A_10'
p=json.loads((root/'SAIDA_3D_FINAL_2026-11-16/programa_geometria_v02.json').read_text(encoding='utf8'))
base={e['codigo']:e for e in p['equipamentos_geometria']}
spec={}
for i,y in enumerate((3.20,3.82,4.44),1): spec['U01-A%d'%i]=(0.30,y,90,'+X')
for i,y in enumerate((0.35,0.91,1.47,2.03,2.59),1): spec['C01-A%d'%i]=(16.30,y,90,'+X')
for i,x in enumerate((16.90,17.48,18.06),6): spec['C01-A%d'%i]=(x,4.22,0,'-Y')
items=[]
for room in ('U01','C01'):
 for i in range(1,9):
  code='%s-A%d'%(room,i); old=base[code]; pos=spec.get(code)
  items.append({'codigo':code,'ambiente':room,'ativo':bool(pos),'original':{'x':old['x'],'y':old['y']},'x':pos[0] if pos else None,'y':pos[1] if pos else None,'w':.48,'h':.48,'angulo_graus':pos[2] if pos else None,'olhar':pos[3] if pos else None,'decisao':'Posicionado junto à parede para orientar a espera' if pos else 'Ocultado para preservar acesso e circulação; mantido no modelo e inventário'})
for a in items:
 if not a['ativo']: continue
 b=box(a['x'],a['y'],a['x']+.48,a['y']+.48)
 r=next(r for r in p['ambientes'] if r['codigo']==a['ambiente'])
 assert Polygon(r['poligono']).covers(b),a
 assert not b.intersects(box(*([base[a['ambiente']+'-BAL']['x'],base[a['ambiente']+'-BAL']['y'],base[a['ambiente']+'-BAL']['x']+base[a['ambiente']+'-BAL']['w'],base[a['ambiente']+'-BAL']['y']+base[a['ambiente']+'-BAL']['h']]))),a
 for z in items:
  if z['ativo'] and z['codigo']<a['codigo']: assert not b.intersects(box(z['x'],z['y'],z['x']+.48,z['y']+.48)),(a,z)
 for f in p['fluxos_geometria']:
  assert not b.intersects(LineString(f['pontos']).buffer(.60,cap_style=2,join_style=2)),(a,f['codigo'])
 # Doors: opening and conservative approach rectangle 0.60 m into room; swing D31 additionally full circular envelope.
 for d in p['portas']:
  if a['ambiente'] not in (d['de'],d['para']): continue
  if d['eixo']=='h': clearance=box(d['x']-d['vao_livre']/2,d['y']-.6,d['x']+d['vao_livre']/2,d['y']+.6)
  else: clearance=box(d['x']-.6,d['y']-d['vao_livre']/2,d['x']+.6,d['y']+d['vao_livre']/2)
  assert not b.intersects(clearance),(a,d['codigo'])
  if d['codigo']=='D31': assert not b.intersects(Point(d['x'],d['y']).buffer(d['vao_livre'])),(a,d['codigo'])
balcao=box(4.7,4.2,5.35,5.0); cadeira=box(5.5,4.3,5.98,4.78)
assert not balcao.intersects(cadeira)
assert not balcao.intersects(box(.2,3,8.1,4.2).buffer(-.001))
for f in p['fluxos_geometria']:
 assert not balcao.intersects(LineString(f['pontos']).buffer(.60,cap_style=2,join_style=2))
 assert not cadeira.intersects(LineString(f['pontos']).buffer(.60,cap_style=2,join_style=2))
c04=box(33,1.5,33.48,1.98)
assert not c04.intersects(box(32.6,.5,34.2,1.2)) and not c04.intersects(box(32.05,2.25,32.75,2.65))
assert not c04.intersects(Point(33.3,4.9).buffer(1.0))
doc={'coordenadas':'metros no JSON base; +5 X e +7 Y no modelo','capacidade':{'U01':{'antes':8,'depois':3,'retirados':5},'C01':{'antes':8,'depois':8}},'assentos':items,'balcao_U01':{'codigo':'U01-BAL','x':4.7,'y':4.2,'w':.65,'h':.80,'antes':{'x':4.7,'y':3.4,'w':1.4,'h':.65},'hipotese':'Balcão compacto transversal; equipe a leste, público a oeste; atendimento acessível não comprovado.'},'cadeira_equipe_U01':{'codigo':'U01-M01','x':5.5,'y':4.3,'w':.48,'h':.48,'olhar':'-X','hipotese':'Cadeira de trabalho; operação e ergonomia a validar.'},'ajustes_outros':[{'codigo':'U16-M01','rotacao_graus':90,'olhar':'+X'},{'codigo':'U16-M02','rotacao_graus':90,'olhar':'+X'},{'codigo':'C04-M01','x':33.0,'y':1.5,'olhar':'-Y'}],'validacao':'Shapely: dentro do ambiente, sem interseção entre projeções, balcões e faixa de 1,20 m dos eixos de fluxo; faixa de 0,60 m junto aos vãos e disco conservador de raio 1,40 m para D31. Faixa sul U01 com 1,20 m livre em projeção do balcão; cadeira staff fora da faixa de fluxo registrada. Verificação de posição estática não comprova giro, transferência, espaço para pés ou área de cadeira de rodas.'}
(out/'layout_esperas_corrigido.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf8')
(out/'assentos_retirados.json').write_text(json.dumps({'status':'RETIRADO','tag':'V04_Assentos_retirados','codigos':[i['codigo'] for i in items if not i['ativo']],'instrucao_pranchas':'Excluir assentos com status RETIRADO da capacidade e dos quantitativos ativos; manter cadastro legado.'},ensure_ascii=False,indent=2),encoding='utf8')
data=json.dumps(items,ensure_ascii=False)
ruby='''# encoding: UTF-8
require 'json'
module CorrigirEsperas
  DATA_JSON = %q|'''+data+'''|
  def self.aplicar(model)
    entries=JSON.parse(DATA_JSON)
    found={}; novos={}
    walk=lambda do |entities|
      entities.grep(Sketchup::Group).each do |g|
        code=g.get_attribute('Equipamento','codigo')
        found[code]=g if code && entries.any?{|e|e['codigo']==code}
        found[code]=g if code=='U01-BAL'
        nid=g.get_attribute('MobiliarioV04','id')
        novos[nid]=g if nid
        walk.call(g.entities)
      end
    end
    walk.call(model.entities)
    missing=entries.map{|e|e['codigo']}.reject{|c|found[c]}
    missing << 'U01-BAL' unless found['U01-BAL']
    ['U16-M01','U16-M02','C04-M01'].each{|c| missing << c unless novos[c]}
    raise 'Assentos ausentes: '+missing.join(', ') unless missing.empty?
    model.start_operation('Corrigir esperas',true)
    begin
      retired=model.layers['V04_Assentos_retirados'] || model.layers.add('V04_Assentos_retirados')
      retired.visible=false
      entries.each do |e|
        g=found[e['codigo']]
        next if g.get_attribute('LayoutEsperaV04','aplicado')
        if e['ativo']
          ox=e['original']['x']+5.0+0.24; oy=e['original']['y']+7.0+0.24
          nx=e['x']+5.0+0.24; ny=e['y']+7.0+0.24
          rotation=Geom::Transformation.rotation(Geom::Point3d.new(ox.m,oy.m,0),Z_AXIS,e['angulo_graus'].degrees)
          move=Geom::Transformation.translation(Geom::Vector3d.new((nx-ox).m,(ny-oy).m,0))
          g.transform!(move*rotation)
          g.set_attribute('Equipamento','x',e['x']); g.set_attribute('Equipamento','y',e['y'])
          g.hidden=false
        else
          g.hidden=true; g.layer=retired
          g.set_attribute('Equipamento','status','RETIRADO')
        end
        g.set_attribute('LayoutEsperaV04','aplicado',true)
        g.set_attribute('LayoutEsperaV04','ativo',e['ativo'])
        g.set_attribute('LayoutEsperaV04','orientacao',e['olhar'].to_s)
        g.set_attribute('LayoutEsperaV04','justificativa',e['decisao'])
      end
      bal=found['U01-BAL']
      unless bal.get_attribute('LayoutEsperaV04','aplicado')
        origin=Geom::Point3d.new(9.7.m,10.4.m,0)
        scale=Geom::Transformation.scaling(origin,0.65/1.4,0.80/0.65,1.0)
        shift=Geom::Transformation.translation(Geom::Vector3d.new(0,0.8.m,0))
        bal.transform!(shift*scale)
        {'x'=>4.7,'y'=>4.2,'w'=>0.65,'h'=>0.80}.each{|k,v|bal.set_attribute('Equipamento',k,v)}
        bal.set_attribute('LayoutEsperaV04','aplicado',true)
        bal.set_attribute('LayoutEsperaV04','hipotese','Balcão compacto; acessibilidade e operação a validar')
      end
      ['U16-M01','U16-M02'].each do |id|
        g=novos[id]; next if g.get_attribute('LayoutEsperaV04','ajustado')
        x=g.get_attribute('MobiliarioV04','x').to_f+5.24; y=g.get_attribute('MobiliarioV04','y').to_f+7.24
        g.transform!(Geom::Transformation.rotation(Geom::Point3d.new(x.m,y.m,0),Z_AXIS,90.degrees))
        g.set_attribute('LayoutEsperaV04','ajustado',true); g.set_attribute('LayoutEsperaV04','orientacao','+X')
      end
      g=novos['C04-M01']
      unless g.get_attribute('LayoutEsperaV04','ajustado')
        dx=33.0-g.get_attribute('MobiliarioV04','x').to_f
        g.transform!(Geom::Transformation.translation(Geom::Vector3d.new(dx.m,0,0)))
        g.set_attribute('MobiliarioV04','x',33.0); g.set_attribute('LayoutEsperaV04','ajustado',true)
      end
      unless model.get_attribute('LayoutEsperaV04','cadeira_staff')
        tag=model.layers['Mobiliario_V04'] || model.layers.add('Mobiliario_V04')
        g=model.entities.add_group; g.name='U01-M01 Cadeira equipe recepção'; g.layer=tag
        {'id'=>'U01-M01','ambiente'=>'U01','nome'=>'Cadeira equipe recepção','tipo'=>'chair','x'=>5.5,'y'=>4.3,'w'=>0.48,'h'=>0.48,'altura'=>0.85,'fonte'=>'Hipótese funcional; operação e ergonomia a validar'}.each{|k,v|g.set_attribute('MobiliarioV04',k,v)}
        structure=model.materials['V04 estrutura']; upholstery=model.materials['V04 estofado']
        make=lambda do |xx,yy,zz,ww,dd,hh,material|
          part=g.entities.add_group; part.layer=tag
          face=part.entities.add_face([[xx,yy,zz],[xx+ww,yy,zz],[xx+ww,yy+dd,zz],[xx,yy+dd,zz]].map{|p|Geom::Point3d.new(p[0].m,p[1].m,p[2].m)})
          if face; face.reverse! if face.normal.z<0; face.pushpull(hh.m); end
          part.entities.grep(Sketchup::Face).each{|f|f.material=material;f.back_material=material}; part.material=material
        end
        x=10.5;y=11.3;w=0.48;d=0.48
        [x+0.04,x+w-0.08].each{|xx|[y+0.04,y+d-0.08].each{|yy|make.call(xx,yy,0.03,0.04,0.04,0.38,structure)}}
        make.call(x,y,0.41,w,d,0.06,upholstery);make.call(x,y+d-0.05,0.47,w,0.05,0.38,upholstery)
        g.transform!(Geom::Transformation.rotation(Geom::Point3d.new((x+0.24).m,(y+0.24).m,0),Z_AXIS,-90.degrees))
        g.set_attribute('LayoutEsperaV04','orientacao','-X')
        model.set_attribute('LayoutEsperaV04','cadeira_staff',true)
      end
      model.commit_operation
    rescue Exception => ex
      model.abort_operation
      raise ex
    end
    entries.count{|e|e['ativo']}
  end
end
'''
(out/'scripts/corrigir_esperas.rb').write_text(ruby,encoding='utf8')
print('11 ativos, 5 ocultos; verificações geométricas passaram')
