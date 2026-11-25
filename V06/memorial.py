"""Memorial ilustrado com imagens exportadas do arquivo reaberto."""
import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph

root = Path(__file__).resolve().parent
def read(name):
    return json.loads((root / name).read_text(encoding='utf-8-sig'))

points = read('pontos.json')
model = read('REABERTURA.json')
routes = read('ENSAIO_MACA.json')['resultados']
boards = read('VERIFICACAO_GEOMETRICA_PRANCHAS.json')
assert len(points) == model['contagens']['Pontos eletricos e gases'] == boards['identificadores_de_pontos_conferidos_no_pdf']
pdfmetrics.registerFont(TTFont('Texto', 'C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('Titulo', 'C:/Windows/Fonts/arialbd.ttf'))
w,h = landscape(A4)
c = Canvas(str(root/'MEMORIAL_E_VISTAS_3D_V06.pdf'), pagesize=(w,h))
c.setTitle('Atenção primária e cirurgia ambulatorial | Memorial ilustrado V06')
c.setAuthor('Estudo acadêmico de instalações hospitalares')
ink = '#17363A'
green = '#316C63'

def line(x,y,s,size=11,bold=False,color=ink):
    c.setFont('Titulo' if bold else 'Texto',size)
    c.setFillColor(HexColor(color))
    c.drawString(x,y,s)

def head(section,title):
    line(32,h-31,section.upper(),10,True,green)
    line(32,h-66,title,25,True)
    c.setStrokeColor(HexColor('#CCDAD6'))
    c.line(32,h-84,w-32,h-84)

def page():
    c.setStrokeColor(HexColor('#CCDAD6'))
    c.line(32,35,w-32,35)
    line(32,20,'UBS + bloco cirúrgico complementar   /   Estudo preliminar   /   V06',9)
    line(w-65,20,f'{c.getPageNumber():02d}',9,True)
    c.showPage()

def text(x,top,width,body,size=12):
    style=ParagraphStyle('body',fontName='Texto',fontSize=size,leading=size*1.40,textColor=HexColor(ink))
    p=Paragraph(escape(body),style)
    _,height=p.wrap(width,700)
    p.drawOn(c,x,top-height)
    return top-height

def note(x,top,width,title,body):
    line(x,top,title,13,True,green)
    return text(x,top-9,width,body,11)-28

def view(i,x,y,ww,hh):
    im=ImageReader(str(root/f'Vista_{i}.png'))
    c.drawImage(im,x,y,ww,hh,preserveAspectRatio=True,anchor='c')

head('Arquitetura • 25 novembro 2026','Atenção primária e cirurgia ambulatorial')
view(5,30,95,490,385)
y=note(540,478,266,'Programa adotado','Duas alas térreas, uma sala cirúrgica e duas posições de recuperação pós-anestésica. A atenção primária mantém recepção e percursos próprios. O cenário pressupõe atendimento cirúrgico programado e rede de referência para transferência.')
y=note(540,y,266,'Áreas do estudo','Pavilhões com 644,94 m² úteis de ambientes, 200,40 m² de circulação e 107,98 m² de paredes. Os apoios externos acrescentam 24,32 m² brutos. A área edificada sem marquises soma 977,64 m².')
note(540,y,266,'Implantação','Terreno hipotético de 2.025 m². Orientação, acesso viário, topografia e enquadramento sanitário dependem do local e do programa clínico.')
line(35,73,'Axonometria do modelo editável · cena 06, com as coberturas ocultas.',10)
page()

head('Centro cirúrgico • interpretação dos dois croquis','Duas entradas para a mesma sala')
view(12,30,88,490,392)
y=note(534,476,272,'Paciente · faixa oeste','O preparo C05 e a antecâmara C09 conduzem à mesa em C10. As portas D41 e D49N têm vão livre proposto de 1,60 m. Na saída, a maca retorna à antecâmara, vira em D48 e segue para a recuperação C11.')
y=note(534,y,272,'Equipe · faixa leste','A equipe chega pelo vestiário de barreira e entra na paramentação CE5 pela porta lateral D72. Segue por D70 até CE9, onde duas cubas permitem a escovação, e entra na cirurgia por D71.')
note(534,y,272,'Material usado · face norte','A parede leste de C10 fecha a porta marcada com X. A transferência de material acondicionado passa por CT, com retirada pelo pátio norte e entrega à área suja da CME.')
line(35,73,'Cena 13 · detalhe com as divisórias em corte. Consulte a última folha do caderno para os códigos.',10)
page()

head('Fluxos • uso da unidade','Percursos de atendimento e transferência')
yy=469
for name,body in [
  ('Vacinação','Entrada e recepção APS → sala de vacinação U13 → retorno à recepção e saída. A consulta segue pela escuta e daí ao consultório. O diagrama e os itinerários das pranchas 08–10 separam as duas visitas.'),
  ('Cirurgia programada','Entrada do bloco → registro → troca e preparo C05 → antecâmara C09 → C10 → C09 → recuperação C11. Após liberação, o paciente passa pela troca antes da saída pública. O acompanhante permanece na espera.'),
  ('Intercorrência','O percurso F08 parte de C11, segue pela circulação e termina no embarque assistido leste. A disponibilidade de ambulância, o destino de referência, o manejo de portas e o acompanhamento da maca exigem plano assistencial.'),
  ('Controles entre ciclos','A entrega de estéril por C09 exige uma janela distinta da transferência do paciente. A retirada de usados no pátio norte deve ocorrer em horário separado da chegada da equipe. Prever controle das portas de CT e higienização entre ciclos.')]:
    yy=note(38,yy,370,name,body)
line(449,469,'Ensaio de passagem da maca',15,True,green)
text(449,449,345,'Maca retangular de 0,70 × 2,00 m com margem de 0,07 m em cada lado. O ensaio amostrou translações de até 0,04 m e rotações de 5° com as folhas em posição aberta.')
for i,(r,caption) in enumerate(zip(routes,['Preparo → lateral da mesa','Mesa → recuperação','Recuperação → embarque'])):
    y0=330-i*45
    line(449,y0,r['fluxo']+'   '+caption,12,True)
    line(449,y0-17,str(r['centros'])+' posições de centro verificadas · percurso contínuo',10)
text(449,184,345,'O teste verifica o contorno da maca em planta. Manobras simultâneas com profissionais, cabos, abertura real de portas e transferência lateral do paciente precisam de ensaio em escala ou simulação clínica.')
page()

head('Eletricidade • cadastro de pontos','Do circuito ao equipamento')
line(37,474,'Circuito proposto',11,True,green)
line(155,474,'Ponto',11,True,green)
line(310,474,'Uso previsto',11,True,green)
examples=['PT-C10-AN','PT-C10-MON','PT-C10-BIS','PT-C10-FOCO','PT-C11-M01','PT-C11-M02','PT-M02-AUT','PT-U13-F']
for i,ident in enumerate(examples):
    p=next(p for p in points if p['id']==ident)
    y=448-i*31
    line(38,y,p['circuito'],12,True)
    line(155,y,p['id'],11)
    line(310,y,p['equipamento'].split('|')[-1].strip(),11)
yy=note(575,475,230,'Leitura em planta','Localize o número do símbolo nas folhas 11. A linha da legenda informa ambiente, ponto, circuito e uso. Na planilha, as abas Pontos e Circuitos permitem filtrar e consultar a origem proposta.')
note(575,yy,230,'Classificação clínica','Em C10 e C11, definir os grupos médicos, avaliar IT médico, equipotencialização e continuidade da alimentação. Cada carga depende do procedimento e do fabricante.')
text(38,166,490,'Há 120 identificadores de coordenação para uso geral, iluminação e equipamentos. O agrupamento executivo pode mudar. Definir quadro de origem, fonte normal ou de segurança, proteção, seção de condutores e autonomia com inventário de cargas, demanda e cálculo.',11)
page()

head('Gases medicinais • origens e terminais','Posto de anestesia e cabeceiras da recuperação')
for i,(title,body) in enumerate([
    ('C10 · pendente de anestesia','Duas reservas de O₂, duas de ar medicinal e uma de vácuo. A tomada PT-C10-AN fica na outra face do suporte. As posições são simbólicas.'),
    ('C11 · régua atrás de cada cabeceira','Cada uma das duas posições de recuperação recebe uma reserva de O₂, uma de ar medicinal e uma de vácuo. Os monitores RPA 1 e 2 correspondem a C-116 e C-117.'),
    ('Central e distribuição','T03 reserva espaço técnico externo. Definir produção ou suprimento por serviço, redundância, zonas de seccionamento, alarmes e distribuição aos postos. O vácuo requer sistema próprio.'),
    ('Decisões do programa','A planilha do grupo indica um ponto de N₂O e um de CO₂ por sala cirúrgica. Ambos estão registrados como pendências até confirmação de técnicas, anestesia e equipamentos.')]):
    xx=36+(i%2)*390
    yy=460-(i//2)*164
    note(xx,yy,350,title,body)
text(36,127,745,'Base de conferência: TABELA DE INSTALAÇÕES ELETRICAS.xlsx, aba GASES MEDICINAIS, B3:F3. A folha 12 localiza cada terminal. Vazão, pressão, simultaneidade, autonomia, exaustão, interligações e afastamentos precisam de projeto especializado.',11)
page()

head('Verificação • aulas e documentos','Critérios adotados e limites de validação')
x1,x2=35,433
yy=note(x1,472,355,'Programa e percursos','Aula 3, pp. 13–16 e 26–27, e Aula 4, pp. 14–27. O programa retoma a atenção primária da UBS de referência e acrescenta o bloco complementar. Conferimos os 53 polígonos, as áreas e os 18 eixos de fluxo.')
yy=note(x1,yy,355,'Barreiras da CME','O único eixo que cruza paredes baixas na auditoria é F09. Os dois segmentos coincidem com a lavadora e a autoclave passantes. A travessia representa processamento de instrumental. O pessoal acessa cada lado pelas respectivas portas.')
note(x1,yy,355,'Reabertura e vistoria','SketchUp '+model['sketchup']+' reabriu o arquivo. Foram conferidos 53 ambientes, 182 equipamentos ou peças de mobiliário, 61 portas, 19 janelas e '+str(len(points))+' identificadores de elétrica e gases. A planilha de vistoria registra as interferências por recinto.')
yy=note(x2,472,369,'Instalações elétricas','Aula 8, pp. 8–25, Aula 9, pp. 5–7, 17–19 e 29–31, e Aula 10, pp. 3–9 e 32–41. As fontes do grupo mantêm pendentes os dados de potência e a classificação clínica. As planilhas da revisão conservam a origem de cada reserva.')
yy=note(x2,yy,369,'Centro cirúrgico e aprovação','Referências consultadas: RDC 50/2002, Parte II, unidade funcional 4.6, alterações da RDC 307/2002, incluindo a escovação 4.6.3, e RDC 51/2011 sobre avaliação de projetos físicos. As aulas orientam o estudo acadêmico. A aprovação cabe às instâncias competentes.')
note(x2,yy,369,'Próxima etapa técnica','Validar programa e demanda, fluxos com equipe, acessibilidade integral, controle de infecção, climatização e diferenciais de pressão, gases, instalações elétricas, incêndio e exigências locais. Projetos especializados e responsabilidade técnica precedem a execução.')
page()
c.save()
