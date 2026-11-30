"""Eixos de percurso V08. Coordenadas locais em metros."""
import csv
import json
from itertools import combinations
from math import dist
from pathlib import Path

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

from ensaio_maca import testar_maca

OUT = Path(__file__).resolve().parent
BASE = OUT.parent / 'V07'
PALETA = {
    'APS': '#14647C', 'CIR': '#3154AE', 'EQP': '#865114',
    'LIM': '#216844', 'SUJ': '#9A3B36', 'APO': '#645579',
}
PUBLICO = '1 — Paciente externo'
MACA = '2 — Paciente interno / transporte assistido'
ACOMP = '3 — Acompanhantes e visitantes'
EQUIPE = '4 — Corpo clínico e funcionários'
LIMPO = '5 — Suprimentos e materiais limpos'
SUJO = '6 — Resíduos e materiais contaminados'
OBITO = '7 — Remoção eventual após óbito'

APS = [(6.9, -3), (6.9, 3.6), (5.02, 3.6), (6.9, 3.6)]
CC = [(19.7, -2), (19.7, 1.8), (21.4, 1.8), (19.7, 1.8),
      (19.7, 3), (20, 3), (20, 6.2), (25.2, 6.2)]
VAC = APS + [(6.9, 6.95), (9.7, 6.95), (9.7, 7.72)]
RPA_LESTE = [(21.4, 16), (25.2, 16), (25.2, 6.2), (36.8, 6.2)]
CURATIVO = [(6.9, 7.23), (5.66, 7.23), (5.31, 7.34), (4.96, 7.78), (4.18, 7.78)]
UTIL_APS = [(4.18, 7.78), *CURATIVO[-2::-1], (6.9, 14), (4.25, 14)]
# Os retornos APS usam o mesmo acesso público, sem nova parada no balcão.
SAIDA_APS = [(6.9, 3.6), (6.9, -3)]

def rota(codigo, nome, perfil, categoria, origem, destino, controle, pontos, ordem, portais, **extra):
    return dict(codigo=codigo, nome=nome, perfil=perfil, categoria_aula=categoria,
                origem=origem, destino=destino, controle=controle, cor=PALETA[perfil],
                pontos=pontos, ordem_ambientes=ordem.split(), portais=portais.split(),
                comprimento_eixo_m=round(sum(dist(a, b) for a, b in zip(pontos, pontos[1:])), 2),
                **extra)


def rotas():
    return [
        rota('F01', 'Vacinação APS pela recepção', 'APS', PUBLICO, 'Acesso público APS', 'U13 · lado livre do posto de vacinação',
             'Identificação e chamada em U01. Vacinação sob orientação de equipe.', VAC,
             'U02 U01 UC U13', 'D01 D05 D02 D20'),
        rota('F02', 'Admissão cirúrgica, troca e entrada em cirurgia', 'CIR', MACA, 'Acesso de pacientes CC', 'C10 · posição de transferência lateral',
             'Caso programado com avaliação em C02 já realizada (ver F23). Identificação no C01. Troca e guarda de pertences em C05, seguida de manobra pela antecâmara C09.',
             CC + [(25.2, 18.1), (28.12, 18.1), (28.12, 23.7), (28.38, 23.7), (28.38, 25.4)],
             'C01 CP CR C05 C09 C10', 'D30 D31 D45 D40 D41 D49N', inicio_maca=[28.12, 18.1]),
        rota('F03', 'Retorno assistido da cirurgia à RPA', 'CIR', MACA, 'C10 · posição de transferência lateral', 'C11 · baia de transferência RPA',
             'Maca com equipe acompanhante e prioridade de passagem no trecho técnico.',
             [(28.38, 25.4), (28.12, 25.4), (28.12, 21.45), (25.2, 21.45), (25.2, 16), (21.4, 16)],
             'C10 C09 CR C11', 'D49N D48 D50', inicio_maca=[28.38,25.4]),
        rota('F03A', 'Posicionamento da maca junto à cabeceira RPA 1', 'CIR', MACA, 'C11 · baia de transferência', 'C11 · lateral da maca RPA 1',
             'Manobra complementar de F03. Transferência assistida e verificação das folgas clínicas.',
             [(21.4, 16), (21.2, 15.8), (20.92, 15.8), (20.84, 15.72), (20.48, 15.72), (20.32, 15.56), (19, 15.56), (18.84, 15.72), (18.8, 15.84), (18.72, 16), (18.72, 16.28), (18.56, 17.04)],
             'C11', '', inicio_maca=[21.4, 16], angulo_final_maca=0),
        rota('F03B', 'Posicionamento da maca junto à cabeceira RPA 2', 'CIR', MACA, 'C11 · baia de transferência', 'C11 · lateral externa da maca RPA 2',
             'Manobra complementar de F03. Coordenação com o posto e com as conexões clínicas.',
             [(21.4, 16), (21.12, 16.45), (21.12, 17.05)],
             'C11', '', inicio_maca=[21.4, 16], angulo_final_maca=0),
        rota('F04', 'Equipe pela esquerda: barreira, preparo e escovação', 'EQP', EQUIPE, 'Pátio norte · acesso D61', 'C10 · entrada da equipe',
             'Troca no CB, preparo no CE5 e escovação no CE9. Liberar a interseção externa com CT antes da passagem.',
             [(25.2, 31.35), (25.2, 27.2), (24.92, 27.2), (25.2, 27.2), (25.2, 15), (33.55, 15), (33.55, 17.9),
              (31.35, 17.9), (31.35, 20.965), (31.46, 20.965), (31.35, 20.965), (31.35, 24.02)],
             'CB CR CE CL CE5 CE9 C10', 'D61 D63 D60N D73 D72 D70 D71'),
        rota('F04D', 'Equipe pela direita: acesso técnico condicionado', 'EQP', EQUIPE, 'Pátio norte · acesso D74', 'C10 · entrada da equipe',
             'Acesso exclusivo à equipe previamente trocada, com controle antes de D74. Bloquear durante manutenção em C14. Seguir por CE5 e CE9.',
             [(36.8, 30.22), (33.6, 30.22), (33.6, 17.9), (31.35, 17.9),
              (31.35, 20.965), (31.46, 20.965), (31.35, 20.965), (31.35, 24.02)],
             'C14 CL CE5 CE9 C10', 'D74 D77 D72 D70 D71'),
        rota('F05', 'Estéril da CME à sala cirúrgica', 'LIM', LIMPO, 'M01 · frente das estantes', 'C10 · recebimento na entrada do paciente',
             'Carro fechado entregue por equipe autorizada. Reservar a antecâmara e a entrada em janela sem transporte de pacientes.',
             [(22.15, 22.12), (23.1, 21.8), (25.2, 21.8), (25.2, 21.45), (28.12, 21.45), (28.12, 23.75)],
             'M01 CR C09 C10', 'D56 D48 D49N'),
        rota('F06', 'Instrumental usado via transferência norte', 'SUJ', SUJO, 'C10 · lado livre da mesa cirúrgica', 'M03 · recepção do instrumental',
             'Acondicionar e lacrar na origem. Usar D75/D76, manter a passagem do CB livre e entregar diretamente em M03.',
             [(28.38, 27), (28.12, 27), (28.12, 30), (19, 30), (19, 27.5)],
             'C10 CT M03', 'D75 D76 D58'),
        rota('F07', 'Resíduos do expurgo ao abrigo', 'SUJ', SUJO, 'C12 · ponto de coleta junto ao carro', 'T02 · abrigo de resíduos',
             'Segregação na origem e carro fechado. Usar faixa de serviço e programar recebimento no abrigo.',
             [(31.25, 9.8), (31.25, 9.3), (33.6, 9.3), (33.6, 10), (35.3, 10), (35.3, 31.15),
              (32, 31.15), (32, 33)], 'C12 CS T02', 'D54 D59 D-T02'),
        rota('F08', 'Remoção assistida da RPA ao embarque leste', 'CIR', MACA, 'C11 · RPA', 'Embarque leste · ambulância',
             'Evento clínico assistido prioritário. Bloquear temporariamente o cruzamento entre D31 e D35.',
             RPA_LESTE, 'C11 CR CP', 'D50 D45 D35', inicio_maca=[21.4,16]),
        rota('F09', 'Processamento unidirecional por barreiras da CME', 'LIM', LIMPO, 'M03 · carga contaminada', 'M01 · descarga esterilizada',
             'Representa o transporte da carga nas barreiras LAV e AUT. Higienização, preparo/embalagem e esterilização antes da guarda.',
             [(20.2, 27.5), (20.2, 24.8), (20.2, 21.8)], 'M03 M02 M01', '',
             trajetoria='material_barreira', equipamentos_barreira=['M03-LAV', 'M02-AUT']),
        rota('F10', 'Instrumental APS contaminado à CME', 'SUJ', SUJO, 'U14 · curativos, via U08', 'M03 · recepção do instrumental',
             'Lacrar em U14. U08 é apoio de utilidades; saída norte em janela sem tráfego público e entrega pelo D58.',
             UTIL_APS + [(6.9, 14), (6.9, 30.53), (19, 30.53), (19, 27.5)],
             'U14 UC U08 UC M03', 'D10 D12 D12 D28 D58'),
        rota('F11', 'Distribuição estéril para APS pelo norte', 'LIM', LIMPO, 'M01 · armazenamento estéril', 'U21 · entrega a almoxarifado APS',
             'Transporte fechado pela galeria ML e pátio. Coordenar conflitos com coleta suja, inclusive no pátio norte.',
             [(17.3, 22.1), (16.9, 22.1), (16.9, 30.95), (1.6, 30.95), (1.6, 27.5)],
             'M01 ML U21', 'D65 D66 D-ALM'),
        rota('F12', 'Acompanhante da entrada à espera cirúrgica', 'APO', ACOMP, 'Acesso de pacientes CC', 'C01 · assentos de espera',
             'Orientação em recepção. Acompanhante permanece na espera, fora de CP e CR.',
             CC[:4] + [(18.3, 1.8), (18.3, 3.7)], 'C01', 'D30'),
        rota('F13', 'Manutenção do apoio técnico pelo norte', 'APO', EQUIPE, 'Pátio técnico leste/norte', 'C14 · frentes de inspeção de IT e QN',
             'Acesso externo controlado. Coordenar manutenção com a coleta. Validar folgas de serviço e fabricante dos quadros.',
             [(36.8, 30.22), (33.6, 30.22), (33.6, 28.6), (33.92, 28.6), (33.92, 27.65), (33.92, 22.55)],
             'C14', 'D74'),
        rota('F14', 'Resíduos APS via utilidades e pátio norte', 'SUJ', SUJO, 'U14 · curativos, via U08', 'T02 · abrigo de resíduos',
             'Segregar na origem e acondicionar antes do transporte. Janela reservada na UC e no acesso comum ao abrigo.',
             UTIL_APS + [(6.9, 14), (6.9, 35.85), (35.6, 35.85), (35.6, 31.15), (32, 31.15), (32, 33)],
             'U14 UC U08 UC T02', 'D10 D12 D12 D28 D-T02'),
        rota('F15', 'Alta assistida pela troca e recepção', 'CIR', MACA, 'C11 · RPA', 'Saída de pacientes CC',
             'Alta após liberação clínica. Recuperar pertences em C05 e orientar saída pelo C01. Traçado ambulante assistido.',
             [(21.4, 16), (25.2, 16), (25.2, 18.1), (28.12, 18.1), (25.2, 18.1)] + CC[::-1],
             'C11 CR C05 CR CP C01', 'D50 D40 D40 D45 D31 D30'),
        rota('F16', 'Consulta APS pela escuta e consultório', 'APS', PUBLICO, 'Acesso público APS', 'U05 · área de atendimento',
             'Identificação em U01, escuta em U12 e chamada até o consultório U05.',
             APS + [(6.9, 10.73), (8.31, 10.73), (8.51, 10.87), (8.79, 11.03), (9.3, 11.08),
                    (8.79, 11.03), (8.51, 10.87), (8.31, 10.73), (6.9, 10.73), (6.9, 15), (9.3, 15)],
             'U02 U01 UC U12 UC U05', 'D01 D05 D02 D21 D21 D22'),
        rota('F17', 'Saída da consulta APS pela recepção', 'APS', PUBLICO, 'U05 · área de atendimento', 'Acesso público APS',
             'Orientar retorno e saída por U01.', [(9.3, 15), (6.9, 15), *SAIDA_APS],
             'U05 UC U01 U02', 'D22 D02 D05 D01'),
        rota('F18', 'Saída da vacinação pela recepção', 'APS', PUBLICO, 'U13 · posto de vacinação', 'Acesso público APS',
             'Liberação após orientação; retorno por U01.', [*VAC[-1:3:-1], *SAIDA_APS],
             'U13 UC U01 U02', 'D20 D02 D05 D01'),
        rota('F19', 'Remoção eventual após óbito', 'APO', OBITO, 'C11 · RPA', 'D35 · embarque leste reservado',
             'Cenário eventual condicionado à validação institucional. Transferência coberta e acompanhada, com CP e embarque exclusivos, fechamento de visadas e bloqueio de público. Sem necrotério no programa.',
             RPA_LESTE, 'C11 CR CP', 'D50 D45 D35', contingencia=True),
        rota('F20', 'Dispensação na farmácia APS', 'APS', PUBLICO, 'Acesso público APS', 'U19 · frente livre da bancada',
             'Chamada em U01. Dispensação orientada sem acessar corredor técnico.',
             APS + [(6.9, 4.1), (9.85, 4.1), (9.85, 1.62)], 'U02 U01 U19', 'D01 D05 D06'),
        rota('F21', 'Curativos e procedimentos APS', 'APS', PUBLICO, 'Acesso público APS', 'U14 · aproximação da maca',
             'Chamada em U01. Acesso a U14 sob orientação.',
             APS + CURATIVO + [(1.98, 7.78)], 'U02 U01 UC U14', 'D01 D05 D02 D10'),
        rota('F22', 'Medicação e coleta APS', 'APS', PUBLICO, 'Acesso público APS', 'U15 · área de atendimento',
             'Chamada em U01. Entrada orientada e atendimento em U15.',
             APS + [(6.9, 10.5), (4.65, 10.5), (2.95, 10.5)], 'U02 U01 UC U15', 'D01 D05 D02 D11'),
        rota('F23', 'Avaliação pré-anestésica ambulatorial', 'CIR', PUBLICO, 'Acesso de pacientes CC', 'C02 · área de avaliação ambulatorial',
             'Atendimento programado e orientado em C02. Alta ambulatorial retorna por C01. Acesso D45 reservado a pacientes liberados.',
             CC[:-1] + [(26.5, 6.2), (26.5, 2.35), (25.95, 2.35)],
             'C01 CP C02', 'D30 D31 D32'),
        rota('F24', 'Equipe CME à recepção e limpeza', 'EQP', EQUIPE, 'Pátio técnico norte', 'M03 · posto de recepção e limpeza',
             'D58 atende equipe dedicada e carga usada em momentos distintos. Entrada após paramentação aprovada. Sem passagem de pessoas pelas barreiras.',
             [(20.7, 31.4), (19, 31.4), (19, 27.5), (20.5, 27.5)],
             'M03', 'D58'),
    ]


def abrir_d77(paredes, porta):
    """Recorta o vão até a altura da verga nas duas camadas da parede."""
    x, y = porta['x'], porta['y']
    esquerda, direita = x - porta['vao_livre'] / 2, x + porta['vao_livre'] / 2
    verga = porta['altura']
    resultado = []
    cortadas = 0
    for parede in paredes:
        x0, y0, z0 = (parede[k] for k in ('x', 'y', 'z'))
        x1, z1 = x0 + parede['w'], z0 + parede['altura']
        if not (x0 < esquerda < direita < x1 and abs(y0 - (y - .1)) < 1e-6
                and abs(parede['h'] - .2) < 1e-6 and z0 < verga):
            resultado.append(parede)
            continue
        cortadas += 1
        resultado.extend([dict(parede, w=esquerda - x0),
                          dict(parede, x=direita, w=x1 - direita)])
        if z1 > verga:
            resultado.append(dict(parede, x=esquerda, w=direita-esquerda,
                                  z=verga, altura=z1-verga))
    if cortadas != 2:
        raise ValueError(f'D77 precisa recortar duas camadas da parede C14–CL, encontradas {cortadas}.')
    return resultado


def dados_v08():
    """Abrir D77, liberar o acesso técnico e retirar o marcador avulso de VAC."""
    dados = json.loads((BASE / 'dados.json').read_text(encoding='utf8'))
    dados['versao'] = 'V08 · UBS + Centro Cirúrgico'
    porta = dict(codigo='D77', de='C14', para='CL', eixo='h', x=33.6, y=20.3,
                 vao_livre=1.2, altura=2.1, lado=-1, tipo='swing',
                 fechamento='Acesso controlado da equipe previamente trocada, fechado durante manutenção.')
    dados['portas'].append(porta)
    dados['paredes_blocos'] = abrir_d77(dados['paredes_blocos'], porta)
    for ambiente in dados['ambientes']:
        if ambiente['codigo'] in (porta['de'], porta['para']):
            ambiente['acessos'] += ', D77'
        if ambiente['codigo'] == 'U14':
            ambiente['utilidades'] += '; reserva proposta de O₂ na maca de curativos (RDC 50, parte III, 7.4)'
    equipamentos = {e['codigo']: e for e in dados['equipamentos_geometria']}
    equipamentos['C14-QN'].update(x=32.78, y=21.80, w=.50, h=1.50, angulo_graus=90, olhar='+X')
    dados['infra_pontos'] = [p for p in dados['infra_pontos']
                            if (p['ambiente'], p['simbolo']) != ('C10', 'VAC')]
    dados['infra_pontos'].append(dict(
        ambiente='U14', simbolo='O2', x=1.2, y=8.76,
        descricao='Reserva proposta de ponto de oxigênio na cabeceira da maca de curativos',
        fonte='RDC 50/2002, parte III, item 7.4; proposta em estudo'))
    return dados


def obstaculos(dados):
    """Retornar caixas de parede/equipamento e projeções das folhas abertas."""
    paredes = [('Parede', box(b['x'], b['y'], b['x']+b['w'], b['y']+b['h']))
               for b in dados['paredes_blocos'] if b['z'] < 1.0 and b['z']+b['altura'] > .10]
    mobiliario = [(e['codigo'], box(e['x'],e['y'],e['x']+e['w'],e['y']+e['h']))
                  for e in dados['equipamentos_geometria']
                  if e['tipo'] not in ('turn', 'subspace', 'focus') and e.get('cota_base', 0) < 1.10]
    folhas = []
    for p in dados['portas']:
        if p['tipo'] not in ('swing', 'double'):
            continue
        n = 2 if p['tipo'] == 'double' else 1
        w, x, y = (p[k] for k in ('vao_livre', 'x', 'y'))
        for j in range(n):
            off = -w/2+j*w
            lado = p['lado']*w/n
            linha = [(x+off,y),(x+off,y+lado)] if p['eixo'] == 'h' else [(x,y+off),(x+lado,y+off)]
            folhas.append((p['codigo'], LineString(linha).buffer(.022)))
    canteiros = [('Canteiro oeste sul', box(-4.8,-6.8,-1.4,11.2)),
                 ('Canteiro oeste norte', box(-4.8,24,-1.4,37.8)),
                 ('Canteiro frontal oeste', box(0,-6.8,4.6,-4.3)),
                 ('Canteiro frontal APS', box(8.5,-6.8,12.2,-4.3)),
                 ('Canteiro leste V06', box(35.8,10,39.5,20)),
                 ('Canteiro norte V06', box(15,36.94,39.5,37.7)),
                 ('Canteiro interno V06', box(14.05,1,15.75,27))]
    troncos = [('Tronco conceitual', Point(x,y).buffer(.09)) for x,y in
               [(-3.1,-3.7),(-3.1,6),(-3.1,26),(-3.1,34),(37.7,1.5),(37.7,13),(21,37.24),(30,37.24)]]
    return paredes, mobiliario, folhas, canteiros+troncos


def medir(fluxos, grupos):
    """Diâmetro livre centrado no eixo e ponto da menor folga em projeção XY."""
    from shapely.ops import nearest_points

    resultados = []
    for fluxo in fluxos:
        eixo = LineString(fluxo['pontos'])
        linha = dict(fluxo=fluxo['codigo'], eixo_m=fluxo['comprimento_eixo_m'])
        if fluxo.get('trajetoria') == 'material_barreira':
            linha['situacao'] = 'Processo de carga: atravessamentos pelo equipamento de barreira'
            resultados.append(linha)
            continue
        classes = ('parede', 'mobiliario', 'folha_aberta', 'paisagismo')
        menores = []
        for grupo, classe in zip(grupos, classes):
            distancia, _, nome, obstaculo = min((eixo.distance(g), i, nome, g) for i, (nome, g) in enumerate(grupo))
            linha[f'folga_{classe}_m'] = round(distancia, 3)
            menores.append((distancia, nome, obstaculo))
        distancia, nome, obstaculo = min(menores, key=lambda item: item[0])
        x, y = nearest_points(eixo, obstaculo)[0].coords[0]
        linha.update(folga_total_m=round(distancia, 3), diametro_centrado_m=round(2*distancia, 3),
                     limite=nome, x_m=round(x, 3), y_m=round(y, 3))
        linha['situacao'] = 'Abaixo do envelope didático centrado de 0,60 m' if distancia < .30-1e-6 else 'Envelope didático centrado de 0,60 m livre'
        resultados.append(linha)
    return resultados


def regra_conflito(a, b):
    """Distinguir compartilhamentos entre pares que exigem coordenação."""
    codigos = {a['codigo'], b['codigo']}
    perfis = {a['perfil'], b['perfil']}
    categorias = {a['categoria_aula'], b['categoria_aula']}
    if codigos == {'F04D', 'F13'}:
        return 'acesso técnico condicionado', 'Bloquear D74/D77 para equipe cirúrgica durante a manutenção. Restabelecer o controle de barreira antes de reabrir.'
    if 'F19' in codigos:
        return 'privacidade', 'Isolar CP/CR e embarque, usar cobertura opaca e bloquear público; liberar o itinerário somente após a remoção.'
    if 'SUJ' in perfis and len(perfis) > 1:
        return 'biossegurança', 'Lacrar a carga na origem, usar carro fechado e reservar o trecho em horário sem público ou material limpo.'
    if 'F08' in codigos:
        return 'prioridade clínica', 'Bloquear o trecho compartilhado para a maca assistida até a saída pelo embarque leste.'
    if 'LIM' in perfis and ('CIR' in perfis or 'EQP' in perfis):
        return 'circulação técnica', 'Priorizar o paciente/atividade clínica e programar a entrega de material estéril fechado.'
    if ACOMP in categorias and a['categoria_aula'] != b['categoria_aula']:
        return 'controle de acesso', 'Acompanhante permanece em C01; transição a CP liberada apenas pela equipe.'
    if categorias == {SUJO}:
        return 'logística suja', 'Acondicionar cargas separadamente e coordenar uso do abrigo e portais de recebimento.'
    if 'CIR' in perfis:
        return 'circulação clínica', 'Operação assistida e acesso autorizado. Priorizar a maca e manter os portais desobstruídos.'
    return 'circulação compatível', 'Organizar chamadas e sentidos de passagem conforme lotação e operação.'


def conflitos(fluxos):
    """Interseções dos eixos e de envelopes didáticos de 0,60 m no plano."""
    caminhos = [(f, LineString(f['pontos'])) for f in fluxos if f.get('trajetoria') != 'material_barreira']
    for (a, eixo_a), (b, eixo_b) in combinations(caminhos, 2):
        intersecao = eixo_a.intersection(eixo_b)
        proximidade = eixo_a.buffer(.30, cap_style=2).intersection(eixo_b.buffer(.30, cap_style=2))
        if intersecao.is_empty and proximidade.area < 1e-6:
            continue
        categoria, controle = regra_conflito(a, b)
        pontos = set()

        def coletar(geom):
            if geom.geom_type == 'Point' and not geom.is_empty:
                pontos.add((round(geom.x, 3), round(geom.y, 3)))
            elif hasattr(geom, 'geoms'):
                for parte in geom.geoms:
                    coletar(parte)

        coletar(intersecao)
        ponto = (intersecao if not intersecao.is_empty else proximidade).representative_point()
        yield dict(fluxo_a=a['codigo'], fluxo_b=b['codigo'],
                   tipo='Coincidência de eixo' if intersecao.length > 1e-6 else
                        ('Cruzamento/toque de eixo' if not intersecao.is_empty else 'Proximidade de envelopes'),
                   eixo_comum_m=round(intersecao.length, 3), area_envelope_comum_m2=round(proximidade.area, 3),
                   pontos_cruzamento_xy=sorted(pontos), x_m=round(ponto.x, 3), y_m=round(ponto.y, 3),
                   risco=categoria, controle=controle, geometria=intersecao.__geo_interface__
                   if not intersecao.is_empty else proximidade.__geo_interface__)


def escrever_csv(nome, linhas, campos=None):
    with (OUT/nome).open('w', encoding='utf-8-sig', newline='') as arquivo:
        if campos is None:
            campos = list(dict.fromkeys(k for linha in linhas for k in linha))
        w = csv.DictWriter(arquivo, campos, delimiter=';', extrasaction='ignore')
        w.writeheader()
        w.writerows(linhas)


def escrever_json(nome, dados):
    (OUT/nome).write_text(json.dumps(dados, ensure_ascii=False, indent=2)+'\n', encoding='utf8')


def cadeias_maca(fluxos):
    por_codigo = {f['codigo']:f for f in fluxos}
    admissao = por_codigo['F02']['pontos']
    inicio = tuple(por_codigo['F02']['inicio_maca'])
    preparo_mesa = admissao[admissao.index(inicio):]
    mesa_rpa = por_codigo['F03']['pontos']
    embarque = por_codigo['F08']['pontos']
    for sufixo, baia in [('A', 'RPA1'), ('B', 'RPA2')]:
        ramo = por_codigo[f'F03{sufixo}']['pontos']
        assert preparo_mesa[-1] == mesa_rpa[0]
        assert mesa_rpa[-1] == ramo[0] == embarque[0]
        ida = preparo_mesa + mesa_rpa[1:] + ramo[1:]
        saida = ramo[::-1] + embarque[1:]
        yield dict(codigo=f'PREPARO_MESA_{baia}', pontos=ida, inicio_maca=ida[0], angulo_final_maca=0)
        yield dict(codigo=f'{baia}_EMBARQUE', pontos=saida, inicio_maca=saida[0], angulo_inicial_maca=0)


def main():
    fluxos = rotas()
    dados = dados_v08()
    dados['fluxos_geometria'] = fluxos
    for ambiente in dados['ambientes']:
        ambiente['fluxos'] = ', '.join(f['codigo'] for f in fluxos if ambiente['codigo'] in f['ordem_ambientes'])
    escrever_json('dados.json', dados)
    escrever_json('fluxos.json', fluxos)

    grupos = obstaculos(dados)
    folgas = medir(fluxos, grupos)
    escrever_csv('FOLGAS_FLUXOS_V08.csv', folgas)
    conflitos_geo = list(conflitos(fluxos))
    escrever_csv('CONFLITOS_FLUXOS_V08.csv', conflitos_geo, [k for k in conflitos_geo[0] if k != 'geometria'])
    escrever_json('CONFLITOS_FLUXOS_V08.geojson', {
        'type': 'FeatureCollection',
        'coordenadas': 'Sistema cartesiano local em metros, norte +Y. Não é WGS84.',
        'features': [dict(type='Feature', geometry=c['geometria'],
                          properties={k:v for k,v in c.items() if k != 'geometria'}) for c in conflitos_geo]
    })
    antigos = json.loads((BASE.parent/'V06'/'dados.json').read_text(encoding='utf8'))
    originais = antigos['fluxos_geometria']
    achados_v06 = medir(originais, obstaculos(antigos))
    escrever_csv('FOLGAS_EIXOS_HERDADOS_V06.csv', achados_v06)

    obstaculo_total = unary_union([g for grupo in grupos for _, g in grupo])
    ensaio, linhas = testar_maca(fluxos, obstaculo_total)
    escrever_json('ENSAIO_MACA.json', ensaio)
    with (OUT/'ENSAIO_MACA.csv').open('w', encoding='utf-8-sig', newline='') as arquivo:
        w = csv.writer(arquivo, delimiter=';')
        w.writerow(['fluxo','passo','x_m','y_m','angulo_chegada_graus','angulo_saida_graus'])
        w.writerows(linhas)
    continuo, linhas_continuas = testar_maca(cadeias_maca(fluxos), obstaculo_total)
    escrever_json('ENSAIO_MACA_CONTINUO.json', continuo)
    with (OUT/'ENSAIO_MACA_CONTINUO.csv').open('w', encoding='utf-8-sig', newline='') as arquivo:
        w = csv.writer(arquivo, delimiter=';')
        w.writerow(['cadeia','passo','x_m','y_m','angulo_chegada_graus','angulo_saida_graus'])
        w.writerows(linhas_continuas)
    if not all(r['passou'] for r in ensaio['resultados'] + continuo['resultados']):
        raise SystemExit('Ensaio de maca com bloqueio. Consulte os relatórios ENSAIO_MACA.')
    if any(r.get('folga_total_m', 1) < .3 for r in folgas):
        raise SystemExit('Eixo V08 abaixo do envelope didático: consultar FOLGAS_FLUXOS_V08.csv')


if __name__ == '__main__':
    main()
