import json, math
from pathlib import Path
from shapely.geometry import box, Point, LineString, Polygon
from shapely.ops import unary_union

root=Path(__file__).resolve().parents[2]
out=root/'SAIDA_REVISAO_AULAS_8_A_10'
p=json.loads((root/'SAIDA_3D_FINAL_2026-11-16/programa_geometria_v02.json').read_text(encoding='utf8'))
rooms={a['codigo']:a for a in p['ambientes']}
legacy=[(e,box(e['x'],e['y'],e['x']+e['w'],e['y']+e['h'])) for e in p['equipamentos_geometria']]
# Door exclusion is deliberately more conservative than a leaf sector: circular envelope on both sides.
doors=unary_union([Point(d['x'],d['y']).buffer(d['vao_livre']+0.10) for d in p['portas']])
routes=unary_union([LineString(f['pontos']).buffer(0.60, cap_style=2, join_style=2) for f in p['fluxos_geometria']])
spec={
 'U11':[('Cadeira para atividade coletiva','chair',.48,.48,.85,4)],
 'U16':[('Cadeira de trabalho administrativo','chair',.48,.48,.85,2),('Armário administrativo','cabinet',.8,.4,1.8,1)],
 'U18':[('Cadeira de copa','chair',.45,.45,.85,2)],
 'U19':[('Estante complementar de dispensação','shelf',.8,.35,1.8,1)],
 'U21':[('Estante de almoxarifado','shelf',.8,.4,1.8,2)],
 'C04':[('Cadeira de trabalho para registros','chair',.48,.48,.85,1),('Armário de registros','cabinet',.7,.4,1.8,1)],
 'C05':[('Armário para pertences do paciente','cabinet',.6,.4,1.5,1)],
 'C11':[('Monitor RPA em suporte móvel','monitor',.35,.35,1.5,2)],
 'U05':[('Armário de apoio clínico','cabinet',.7,.4,1.5,1)],
 'U06':[('Armário de apoio clínico','cabinet',.7,.4,1.5,1)],
 'U09':[('Armário de apoio clínico','cabinet',.7,.4,1.5,1)],
 'U12':[('Armário de apoio clínico','cabinet',.7,.4,1.5,1)],
 'U14':[('Armário de apoio clínico','cabinet',.7,.4,1.5,1)],
}
objects=[]; omitted=[]
for code,items in spec.items():
 a=rooms[code]; poly=Polygon(a['poligono']).buffer(-.05)
 for name,kind,w,h,height,count in items:
  for n in range(count):
   candidates=[]
   # Search near walls; chairs also allowed in interior. Clearance from every legacy footprint.
   for ix in range(int(a['w']/.25)+1):
    for iy in range(int(a['h']/.25)+1):
     x=round(a['x']+.05+ix*.25,3); y=round(a['y']+.05+iy*.25,3)
     b=box(x,y,x+w,y+h)
     if not poly.covers(b) or b.intersects(doors) or b.intersects(routes): continue
     if any(b.buffer(.10).intersects(q) for _,q in legacy): continue
     if any(b.buffer(.10).intersects(q['_shape']) for q in objects): continue
     # Exclude all overlapping rooms, notably C07 inside C06.
     if any(other['codigo']!=code and Polygon(other['poligono']).intersection(b).area>.001 for other in p['ambientes']): continue
     wall=min(abs(x-a['x']),abs(y-a['y']),abs(a['x']+a['w']-x-w),abs(a['y']+a['h']-y-h))
     if kind in ('cabinet','shelf') and wall>.22: continue
     if kind=='monitor':
      beds=[e for e in p['equipamentos_geometria'] if e['ambiente']==code and e['codigo'].startswith('C11-M')]
      target=beds[min(n,len(beds)-1)]; score=Point(x+w/2,y+h/2).distance(Point(target['x']+target['w']/2,target['y']+target['h']/2))
      if score>1.7: continue
     elif kind=='chair':
      tables=[e for e in p['equipamentos_geometria'] if e['ambiente']==code and (e['tipo']=='table' or any(s in e['nome'].lower() for s in ('mesa','balcão','posto')))]
      score=min([b.distance(q) for e,q in legacy if e in tables] or [wall])
      if tables and score>1.0: continue
     else: score=wall
     candidates.append((score,x,y,b))
   if not candidates:
    omitted.append({'ambiente':code,'item':name,'instancia':n+1,'motivo':'Nenhuma posição atende simultaneamente envelope de portas, rotas, área e afastamento dos móveis existentes.'}); continue
   _,x,y,b=min(candidates,key=lambda t:(t[0],t[1],t[2]))
   objects.append(dict(id='%s-M%02d'%(code,1+sum(o['ambiente']==code for o in objects)),ambiente=code,nome=name,tipo=kind,x=x,y=y,w=w,h=h,altura=height,fonte='Hipótese funcional de estudo; validar com equipe clínica, ergonomia e projeto executivo.',_shape=b))
for o in objects: del o['_shape']
doc={'coordenadas':'metros no JSON base; translação +5 m X e +7 m Y no SketchUp','objetos':objects,'nao_posicionados':omitted,'validacao':'Shapely: polígonos de ambientes, afastamento 0,10 m dos objetos, envelope circular das portas = vão + 0,10 m, faixa 1,20 m centrada nos fluxos desenhados; não substitui análise normativa de manobra e operação.'}
(out/'novos_objetos.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf8')
data=json.dumps(objects,ensure_ascii=False)
ruby='''# encoding: UTF-8
# Objetos hipotéticos, individuais e rastreáveis; Ruby 2.2 / SketchUp 2017.
require 'json'
module MobiliarioV04
  DATA_JSON = %q|'''+data+'''|
  def self.adicionar(model)
    tag = model.layers['Mobiliario_V04'] || model.layers.add('Mobiliario_V04')
    mats = {}
    {'estrutura'=>'#AAB9BF','tampo'=>'#DED9CC','estofado'=>'#729EAE','tela'=>'#183B4C'}.each do |n,c|
      mats[n] = model.materials['V04 '+n] || model.materials.add('V04 '+n)
      mats[n].color = c
    end
    JSON.parse(DATA_JSON).each do |o|
      g=model.entities.add_group; g.name=o['id']+' '+o['nome']; g.layer=tag
      o.each { |k,v| g.set_attribute('MobiliarioV04',k,v) }
      x=o['x']+5.0; y=o['y']+7.0; w=o['w']; d=o['h']; h=o['altura']
      make=lambda do |name,xx,yy,zz,ww,dd,hh,mat|
        part=g.entities.add_group; part.name=name; part.layer=tag
        pts=[[xx,yy,zz],[xx+ww,yy,zz],[xx+ww,yy+dd,zz],[xx,yy+dd,zz]].map{|p| Geom::Point3d.new(p[0].m,p[1].m,p[2].m)}
        face=part.entities.add_face(pts); if face; face.reverse! if face.normal.z<0; face.material=mats[mat]; face.back_material=mats[mat]; face.pushpull(hh.m); end
        part.material=mats[mat]
      end
      if o['tipo']=='chair'
        [x+0.04,x+w-0.08].each{|xx| [y+0.04,y+d-0.08].each{|yy| make.call('pé',xx,yy,0.03,0.04,0.04,0.38,'estrutura')}}
        make.call('assento',x,y,0.41,w,d,0.06,'estofado'); make.call('encosto',x,y+d-0.05,0.47,w,0.05,0.38,'estofado')
      elsif o['tipo']=='monitor'
        make.call('base',x,y,0.03,w,d,0.05,'estrutura'); make.call('haste',x+w/2-0.02,y+d/2-0.02,0.08,0.04,0.04,h-0.38,'estrutura')
        make.call('visor',x+0.03,y+d/2-0.05,h-0.30,w-0.06,0.10,0.25,'tela')
      elsif o['tipo']=='shelf'
        make.call('lateral',x,y,0.03,0.025,d,h-0.03,'estrutura'); make.call('lateral',x+w-0.025,y,0.03,0.025,d,h-0.03,'estrutura')
        5.times{|i| make.call('prateleira',x,y,0.1+i*(h-0.15)/4.0,w,d,0.025,'tampo')}
      else
        make.call('corpo',x,y,0.04,w,d,h-0.04,'tampo'); make.call('puxador',x+w*0.8,y-0.01,h*0.45,0.025,0.025,0.15,'estrutura')
      end
    end
    objects=JSON.parse(DATA_JSON); objects.length
  end
end
'''
(out/'scripts/mobiliario_v04.rb').write_text(ruby,encoding='utf8')
report='''# Mobiliário complementar V04

O levantamento considerou os 46 ambientes, os 118 objetos existentes, 56 portas e os 15 eixos de fluxo registrados no JSON V02. A proposta mantém os mobiliários e equipamentos existentes; inclui somente objetos funcionais posicionados com geometria demonstrável. Os itens são hipóteses para validação pela equipe e não são especificações de compra.

As projeções foram verificadas com Shapely dentro dos polígonos dos ambientes, com 10 cm de afastamento das projeções existentes e novas, exclusão circular conservadora ao redor das portas (raio igual ao vão mais 10 cm), e faixa de 1,20 m centrada nos fluxos desenhados. Não houve exceções de colisão nem sobreposição vertical. A verificação não demonstra conformidade das áreas de trabalho, transferência, giro ou manutenção; eixos registrados não representam todas as possíveis rotas. Portas deslizantes também foram submetidas ao envelope circular conservador.

O centro cirúrgico já possui foco e carros, e não recebeu duplicatas. Bancadas e lavatórios existentes foram preservados. T03, circulações e sanitários não receberam objetos. Não foi incluída infraestrutura de UTI, internação ou gases. Quando não houve espaço que satisfizesse os critérios, o item foi omitido, sem forçar sua inclusão. As cadeiras são aproximadas das mesas quando possível, mas sem invadir os volumes existentes.

**Resultado:** %d objetos adicionados; %d posições propostas não foram encontradas. Detalhes, coordenadas de origem, dimensões, justificativa e itens omitidos constam em `novos_objetos.json`. A execução aplica a translação de +5 m em X e +7 m em Y, cria a tag `Mobiliario_V04` e grupos individuais com dicionário `MobiliarioV04`, sem salvar ou abrir o modelo.

## Contagem por ambiente
'''%(len(objects),len(omitted))
for code in spec:
 report+='- %s — %s: %d adicionados; %d omitidos.\n'%(code,rooms[code]['nome'],sum(o['ambiente']==code for o in objects),sum(o['ambiente']==code for o in omitted))
(out/'RELATORIO_MOBILIARIO_V04.md').write_text(report,encoding='utf8')
print(len(objects),len(omitted))

