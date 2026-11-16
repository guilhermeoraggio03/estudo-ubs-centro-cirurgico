from pathlib import Path
import json,csv,math
OUT=Path(__file__).resolve().parents[1]
rooms=[]
def add(code,name,sector,x,y,w,h,capacity,equipment,infra,source,minref='Referencial de projeto; confirmar programa sanitário',kind='ambiente',poly=None):
 p=poly or [[x,y],[x+w,y],[x+w,y+h],[x,y+h]]
 area=abs(sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))/2)
 rooms.append(dict(codigo=code,nome=name,setor=sector,funcao=name,quantidade=1,capacidade=capacity,referencia_area=minref,area_proposta=round(area,4),dimensoes_livres=f'{w:.2f} x {h:.2f} m'+('; polígono em L' if poly else ''),x=x,y=y,w=w,h=h,poligono=p,equipamentos=equipment,utilidades=infra,fonte=source,tipo=kind,privacidade='restrito' if sector in ['CC','CME','Servico'] else 'assistencial controlado' if code not in ['U01','U02','U03','U04'] else 'publico',criticidade='avaliar equipe clínica/engenharia; não classificada definitivamente',acessos='',adjacencias='',fluxos=''))
UBS='Relatório UBS pp.19-21; referência funcional, geometria original H-A1'
CC='RDC50 tabela4.6 pp.49-51; hipótese H-A1; inventário elétrico C13:D21 reduzido a 1 sala'
CME='RDC15/2012 arts.47-49; hipótese CME II local; dimensionar produção/equipamentos'
EL='E-N reserva alimentação normal; E-E avaliação alimentação segurança; PE equipotencialização a avaliar'
W='AF/ES lavatório e efluente, detalhes pendentes; elétrica normal'
add('U01','Espera e recepção APS','UBS',.2,3,7.9,2.2,'8 assentos + reserva cadeira rodas','balcão acessível; bancos e assentos; chamada','elétrica normal; dados; ventilação/climatização a definir',UBS)
add('U02','Vestíbulo de acesso APS','UBS',5.7,.2,2.4,2.6,'passagem livre','sem balcão ou depósito; acesso à recepção','elétrica normal; dados; chamada',UBS)
add('U03','Sanitário público acessível 1','UBS',.2,.2,2.55,2.6,'1 usuário com acompanhante','bacia, lavatório, barras e giro reservado Ø1,50m',W,UBS+'; NBR9050 itens7.5/7.7 a conferir')
add('U04','Sanitário público acessível 2','UBS',2.95,.2,2.55,2.6,'1 usuário com acompanhante','bacia, lavatório, barras e giro reservado Ø1,50m',W,UBS+'; NBR9050 itens7.5/7.7 a conferir')
add('U05','Consultório indiferenciado','UBS',.2,5.4,5.3,3.4,'1 consulta','mesa, 3 cadeiras, maca 0,80x2,00; lavatório',W+'; dados',UBS)
add('U06','Consultório ginecológico','UBS',.2,9,5.3,3.6,'1 consulta','mesa; maca ginecológica; biombo; lavatório',W+'; privacidade; dados',UBS)
add('U07','Sanitário ginecologia','UBS',.2,12.8,2.4,2.4,'1 usuário','bacia; lavatório; barras; giro reservado',W,UBS)
add('U08','Utilidades APS','Servico',2.8,12.8,2.7,2.4,'1 trabalhador','bancada suja, pia de despejo; carro fechado','AF/ES; exaustão a avaliar; elétrica normal',UBS+'; não é CME')
add('U09','Consultório multiprofissional Lilás','UBS',.2,15.4,5.3,3.4,'1 atendimento protegido','mesa; cadeiras; maca; lavatório; proteção visual',W+'; dados',UBS)
add('U10','Consultório odontológico','UBS',.2,19,5.3,4,'1 equipo','cadeira odontológica; bancada; lavatório; armário','AF/ES; ar odontológico/vácuo específicos; E-N; equipotencialização avaliar',UBS)
add('U11','Atividades coletivas','UBS',.2,23.2,5.3,3,'8 pessoas','mesa coletiva; cadeiras móveis; tela','E-N; dados; renovação de ar',UBS)
add('U12','Acolhimento e escuta','UBS',8.3,5.4,5.3,3.4,'1 atendimento','mesa; maca; cadeira; balança; lavatório',W+'; dados',UBS)
add('U13','Vacinação e rede de frio','UBS',8.3,9,5.3,3.2,'1 vacinação','câmara de conservação; bancada; mesa; lavatório','AF/ES; E-N/E-E avaliar frio; dados/alarme; fabricante pendente',UBS+'; adota área acima dos 10m² referidos, não 9m² divergentes')
add('U14','Curativos e procedimentos APS','UBS',8.3,12.4,5.3,3.4,'1 paciente','maca; carro de curativo; bancada; lavatório',W+'; E-E avaliar conforme procedimento',UBS)
add('U15','Medicação e coleta','UBS',8.3,16,5.3,3.6,'2 poltronas','2 poltronas; bancada; lavatório; armário','AF/ES; E-N/E-E avaliar; descarte perfurocortantes',UBS+'; supera 13m² indicados, não transcreve 9,90m²')
add('U16','Administração e equipe','UBS',8.3,19.8,5.3,3.4,'3 postos','3 mesas; armários; computadores','E-N; dados; privacidade',UBS)
add('U17','Vestiário e sanitário equipe APS','UBS',8.3,23.4,5.3,2.6,'2 trabalhadores','lockers; banco; compartimento sanitário; giro reservado',W+'; ventilação',UBS+'; reuniões na sala coletiva em horário reservado')
add('U18','Copa de funcionários','UBS',8.3,26.2,5.3,2.6,'4 pessoas','pia; mesa; geladeira; armário','AF/ES; E-N; exaustão/ventilação; sem ligação direta CC/CME',UBS)
add('U19','Farmácia e dispensação','UBS',8.3,.2,5.3,5,'2 trabalhadores; dispensação protegida','estantes; balcão acessível; mesa; geladeira se validada','E-N/E-E avaliar frio; dados; temperatura/ventilação a definir',UBS)
add('U20','DML APS','Servico',3.1,26.4,2.4,2.4,'1 trabalhador','tanque; armários; carro limpeza','AF/ES; E-N; ventilação',UBS)
add('U21','Almoxarifado APS','UBS',.2,26.4,2.7,2.4,'1 trabalhador','estantes; recebimento controlado','E-N; ventilação; entrega externa segregada',UBS)
add('UC','Circulação APS','Circulacao',5.7,5.4,2.4,23.4,'rota livre','sem mobiliário de espera','iluminação normal/segurança; chamada; rota acessível',UBS,'largura proposta 2,40m; conferir RDC50 item4.3',kind='circulacao')
add('C01','Recepção e espera cirúrgica','CC_publico',16.2,.2,7.6,4.6,'8 assentos + 2 espaços CR','balcão; assentos; prontuário seguro','E-N; dados; chamada; ventilação',CC)
add('C02','Avaliação pré-anestésica','CC_publico',24,.2,5,4.6,'1 paciente','mesa; maca; lavatório; biombo',W+'; E-E avaliar',CC)
add('C03','Sanitário acessível pacientes','CC_publico',29.2,.2,2.6,4.6,'1 paciente/acompanhante','bacia; lavatório; barras; troca reservada',W,CC+'; acessibilidade detalhar')
add('C04','Registros e coordenação','CC_publico',32,.2,2.6,4.6,'1 trabalhador','mesa; armário; computador','E-N; dados',CC)
add('CP','Circulação de admissão','Circulacao',16.2,5,18.4,2.4,'controle de acesso','sem espera ou depósito','E-N; segurança; sinalização',CC,'2,40m propostos; RDC50 item4.3',kind='circulacao')
add('C05','Troca e preparo do paciente','CC',16.2,7.6,3.8,4,'1 maca + acompanhante autorizado','maca; armário; lavatório; giro reservado',W+'; comunicação; privacidade',CC)
poly=[[20.2,7.6],[23.8,7.6],[23.8,11.6],[22.6,11.6],[22.6,9.2],[20.2,9.2]]
add('C06','Vestiário barreira equipe','CC',20.2,7.6,3.6,4,'2 funcionários por vez','banco; lockers; troca controlada','E-N; ventilação; separação de roupa',CC,poly=poly)
add('C07','Sanitário equipe barreira','CC',20.2,9.4,2.2,2.2,'1 trabalhador','bacia; lavatório; barras; giro reservado',W,CC)
add('CX','Transversal restrita','Circulacao',16.2,11.8,7.6,2,'rota paciente/equipe','faixa livre','E-N/E-E; sinalização',CC,'2,00m; RDC50 item4.3',kind='circulacao')
add('CR','Circulação restrita','Circulacao',24,7.6,2.4,21.2,'rota maca/equipe/limpo','sem depósitos','E-N/E-E; comunicação; equipotencialização avaliar',CC,'2,40m propostos; RDC50 item4.3',kind='circulacao')
add('C08','Apoio anestesia e equipamentos','CC',26.6,7.6,5.8,3.8,'1 preparação por vez','bancada; armário seguro; carro anestesia reserva','AF/ES; E-N/E-E; ventilação; armazenamento a validar',CC,'guarda/preparo anestésicos4m² referência RDC50; compartimento ampliado com guarda')
add('C09','Escovação e antessala','CC',26.6,11.6,5.8,2.2,'2 torneiras','lavatório cirúrgico 2 posições; abertura controlada','AF/ES; torneiras sem acionamento manual; HVAC a definir',CC,'2x1,10m² e dimensão1,00m; RDC50 tabela4.6')
add('C10','Sala cirúrgica 01','CC',26.6,14,5.8,6,'1 mesa; especialidade pendente','mesa; foco; anestesia; monitor; bisturi; bombas; aspiração; mesa instrumental','AF conforme equipe; E-N/E-E separados em reserva; IT médico/PE avaliar; O2/AM/VAC reserva; HVAC dedicado; gases adicionais pendentes',CC,'sala média25m² e menor dimensão4,65m; PD mínimo2,70m; RDC50 tabela4.6')
add('C11','RPA e posto de enfermagem','CC',16.2,14,7.6,6.2,'2 posições + posto','2 macas0,90x2,10; monitores; carro emergência; posto; lavatório','AF/ES; E-N/E-E; O2/AM/VAC reserva; HVAC; classe clínica/PE avaliar',CC,'RDC50 tabela4.6: regra geral salas+1, mínimo2; distâncias0,80 e0,60m; exceção CCA a confirmar')
add('C12','Utilidades e expurgo CC','Servico',26.6,20.2,5.8,3.6,'1 trabalhador','pia de despejo; bancada; carro fechado','AF/ES; exaustão; E-N; sem armazenar estéril',CC)
add('C13','DML bloco cirúrgico','Servico',26.6,24,5.8,2,'1 trabalhador','tanque; armários; carro limpeza','AF/ES; E-N; ventilação',CC)
add('C14','Sala técnica e reservas','Tecnico',26.6,26.2,5.8,2.6,'manutenção','reservas quadros normal/emergência/IT a avaliar; HVAC; shafts','acesso externo independente; separações internas e equipamentos pendentes',CC,'hipótese espacial; não contém dimensionamento executivo')
add('CS','Circulação contaminados contidos','Circulacao',32.6,7.6,2,21.2,'carro fechado; equipe dedicada','sem resíduos soltos; carrinhos somente em movimento','E-N; ventilação; acesso controlado norte',CC,'2,00m livres hipótese de segregação; corredor duplo não é exigência universal',kind='circulacao')
add('M01','CME armazenamento e distribuição','CME',16.2,20.4,7.6,2.8,'produção pendente','estantes; bancada; saída de autoclave de barreira proposta','E-N; controle ambiental; portas controladas',CME)
add('M02','CME preparo e esterilização','CME',16.2,23.4,7.6,2.6,'produção pendente','bancada; seladora; autoclave de barreira proposta','AF/ES/tratamento água e energia conforme fabricante; HVAC; drenos a validar',CME)
add('M03','CME recepção e limpeza','CME',16.2,26.2,7.6,2.6,'produção pendente','pia; bancada; lavadora de barreira proposta; carro fechado','AF/ES; E-N; exaustão/pressão diferencial a calcular; EPI',CME)
add('T01','Compressor e vácuo odontológico','Tecnico',-2.6,19,2.2,3.2,'manutenção','compressor e sucção em base antivibratória','E-N; ventilação; acústica; filtro e drenos fabricante',UBS,'hipótese; separado do ar medicinal')
add('T02','Abrigo resíduos segregados','Tecnico',30,32,4,3,'coleta a dimensionar','compartimentos por grupo RDC222; acesso exterior','AF/ES; exaustão; lavagem; contenção a detalhar','Hipótese; RDC222/2018 a compatibilizar')
add('T03','Reserva central gases medicinais','Tecnico',37,26,2.5,4,'a dimensionar','central/armazenamento somente reserva volumétrica','O2/AM/VAC; logística; segurança/incêndio/distâncias pendentes',CC+'; NBR12188 edição vigente pendente')
for r in rooms:
 r['fluxos']='Público e equipe' if r['setor'] in ['UBS','CC_publico'] else 'Equipe/limpo ou sujo conforme rota; ver mapa e portas'
 r['acessos']='Consultar portas vinculadas ao código no JSON; vãos livres nominais de estudo'
 r['adjacencias']='Consultar adjacencias_propostas.csv; ligação/setor e justificativa'
data={'versao':'H-A1 revisável','escopo':'APS baseada em UBS Porte I + cirurgia ambulatorial complementar; não UBS padrão aprovado','hipoteses':['1 sala cirúrgica média; 2 RPA','CME II local de baixo volume; equipamentos de barreira apenas hipótese','terreno45x45m, plano e norte +Y: hipóteses, não levantamento','implantação transladada5m emX e7m emY; piso0.00; paredes3.00m; PD livre2.80m proposto; reserva forro1m a validar'],'terreno':[45,45],'implantacao':[5,7],'envelopes':[[0,0,13.8,29],[16,0,18.8,29]],'ambientes':rooms}
(OUT/'programa_geometria.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
cols=['codigo','nome','setor','funcao','quantidade','capacidade','referencia_area','area_proposta','dimensoes_livres','equipamentos','acessos','privacidade','criticidade','adjacencias','fluxos','utilidades','fonte','tipo']
with (OUT/'PROGRAMA_MESTRE.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore');w.writeheader();w.writerows(rooms)
by={}
for r in rooms:by[r['setor']]=round(by.get(r['setor'],0)+r['area_proposta'],4)
print(json.dumps({'ambientes':len(rooms),'area_poligonos':sum(r['area_proposta'] for r in rooms),'por_setor':by,'area_pavilhoes_bruta':13.8*29+18.8*29},ensure_ascii=False))
