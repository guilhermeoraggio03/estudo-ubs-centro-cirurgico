"""Audita o grafo de circulação e reconstrói os itinerários dos eixos em planta.

Uso: python V08/grafo.py [--dados arquivo] [--fluxos arquivo] [--saida pasta]
Requer Shapely. Medidas em metros nas coordenadas locais do modelo.
"""

import argparse
from collections import defaultdict, deque
import csv
from hashlib import sha256
import json
from pathlib import Path

from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union


TOL = 1e-6
P = 'publico_aps'
A = 'acompanhante'
C = 'paciente_cirurgico'
E = 'equipe_cirurgica'
ED = 'equipe_cirurgica_previamente_trocada'
S = 'limpo_cc'
I = 'instrumental_usado_cc'
R = 'residuos_cc'
M = 'remocao'
O = 'obito'
B = 'processo_cme'
J = 'instrumental_usado_aps'
L = 'limpo_aps'
T = 'manutencao'
W = 'residuos_aps'
U = 'equipe_aps'
K = 'equipe_cme'
N = 'insumos_aps'
G = 'gases'

PERFIS_POR_FLUXO = dict(zip(
    (f'F{i:02}' for i in range(1, 25)),
    [P, C, C, E, S, I, R, M, B, J, L, A, T, W, C, P, P, P, O, P, P, P, C, K],
))
PERFIS_POR_FLUXO.update(F03A=C, F03B=C, F04D=ED)

# Hipótese operacional da V08. A coluna de controle registra a função do
# portal no estudo e admite verificação independente da permissão geométrica.
POLITICAS = {
    'D01': (P, U, N), 'D02': (P, U, N), 'D03': (P, U), 'D04': (P, U),
    'D05': (P, U, N), 'D06': (P, U, N),
    'D10': (P, U, J, W), 'D11': (P, U), 'D12': (U, J, W), 'D13': (P, U),
    'D14': (P, U), 'D15': (P, U), 'D17': (U,), 'D20': (P, U),
    'D21': (P, U), 'D22': (P, U), 'D23': (P, U), 'D24': (U,),
    'D25': (U,), 'D26': (U,), 'D28': (U, J, W, N), 'D29': (U,),
    'D-ALM': (L, U, N), 'D30': (A, C), 'D31': (C,), 'D32': (C,),
    'D33': (C,), 'D34': (E,), 'D35': (C, M, O),
    'D40': (C, E), 'D41': (C, E), 'D43': (E,), 'D44': (E,),
    'D45': (C, E, M, O), 'D46': (E,), 'D48': (C, E, S),
    'D50': (C, E, M, O), 'D54': (R,), 'D55': (R,), 'D56': (S, K),
    'D58': (I, J, K), 'D59': (R,), 'D61': (E,),
    'D-T01': (T,), 'D-T02': (R, W), 'D-T03': (G, T), 'D-U17S': (U,),
    'D49N': (C, E, S), 'D60N': (E,), 'D63': (E,), 'D64': (E,),
    'D65': (L, K), 'D66': (L, K), 'D67': (K,), 'D70': (E, ED),
    'D71': (E, ED), 'D72': (E, ED), 'D73': (E,), 'D74': (T, ED),
    'D75': (I,), 'D76': (I,), 'D77': (ED,),
}

CONTROLES = {
    'D01': 'acesso público APS', 'D28': 'serviço APS com material acondicionado e agenda',
    'D-ALM': 'recebimento no almoxarifado', 'D30': 'acesso público cirúrgico',
    'D31': 'admissão supervisionada', 'D35': 'embarque assistido com reserva do percurso',
    'D40': 'preparo do paciente com assistência', 'D41': 'transferência após preparo',
    'D45': 'limite entre admissão e circulação restrita',
    'D48': 'transferência assistida e abastecimento com controle',
    'D49N': 'acesso cirúrgico por antecâmara',
    'D54': 'coleta no expurgo', 'D56': 'entrega de material estéril',
    'D58': 'recepção CME suja com acesso externo',
    'D59': 'saída de coleta pelo serviço sul', 'D61': 'entrada de equipe pelo vestiário',
    'D63': 'saída do vestiário de barreira', 'D66': 'expedição limpa externa',
    'D67': 'acesso de pessoal autorizado à CME limpa',
    'D70': 'paramentação para escovação', 'D71': 'entrada cirúrgica após escovação',
    'D74': 'manutenção ou equipe previamente trocada com controle de barreira anterior à entrada',
    'D77': 'acesso condicionado de C14 ao CL, fechado durante manutenção',
    'D75': 'interface interna da transferência de instrumental usado',
    'D76': 'coleta externa com controle de abertura e higienização entre ciclos',
    'D-T02': 'interface do abrigo de resíduos', 'D-T03': 'acesso à reserva conceitual de gases',
}

DIRECOES = {
    'D48': {C: ('C09', 'CR'), S: ('CR', 'C09')},
    'D74': {ED: ('EXT-D74', 'C14')},
    'D75': {I: ('C10', 'CT')},
    'D76': {I: ('CT', 'EXT-D76')},
    'D77': {ED: ('C14', 'CL')},
}

BARREIRAS = [
    ('M03-LAV', 'M03', 'M02', 26.1),
    ('M02-AUT', 'M02', 'M01', 23.3),
]

RELACOES_FUNCIONAIS = [
    ('C10', 'C11', 3, 'Transferência e vigilância pós-anestésica', 'C10 → D49N → C09 → D48 → CR → D50 → C11'),
    ('CE9', 'C10', 3, 'Entrada da equipe após escovação', 'D71, ligação física direta'),
    ('C14', 'CL', 2, 'Acesso lateral condicionado da equipe', 'D77, com controle antes de D74 e bloqueio durante manutenção'),
    ('M01', 'C10', 3, 'Abastecimento estéril', 'D56, D48 e D49N, corredor e antecâmara compartilhados'),
    ('M03', 'M02', 3, 'Transferência do instrumental após limpeza', 'Lavadora barreira M03-LAV; transferência material'),
    ('M02', 'M01', 3, 'Transferência após esterilização', 'Autoclave M02-AUT; D67 para pessoal autorizado'),
    ('U01', 'U05', 2, 'Atendimento ambulatorial com chamada', 'D02 e D22 pelo corredor APS'),
    ('U01', 'U13', 2, 'Vacinação com chamada', 'D02 e D20 pelo corredor APS'),
    ('T01', 'C01', 1, 'Sem vínculo exigido entre esses usos', 'Apoio APS e espera cirúrgica com acessos distintos'),
    ('C01', 'C10', 0, 'Incompatível para público desacompanhado', 'D31 e D45 com controle; paciente segue sob assistência'),
    ('C01', 'M03', 0, 'Separação da espera e instrumental usado', 'D30 e D58 independentes; tratamento da logística externa'),
    ('U18', 'U08', 0, 'Separação de copa e utilidades', 'D26 e D12; corredor compartilhado exige acondicionamento e agenda'),
]


def ler(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def gravar_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def gravar_csv(path, campos, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream, delimiter=';')
        writer.writerow(campos)
        writer.writerows(rows)


def caixa(e):
    return box(e['x'], e['y'], e['x'] + e['w'], e['y'] + e['h'])


def portal(e, espessura):
    x, y = e['x'], e['y']
    meio = e['vao_livre'] / 2
    dx, dy = (meio, espessura) if e['eixo'] == 'h' else (espessura, meio)
    return box(x - dx, y - dy, x + dx, y + dy)


def sondagem(e, lado):
    """Linha paralela ao vão, 1 cm para além da face do piso dos ambientes."""
    x, y = e['x'], e['y']
    meio = e['vao_livre'] / 2 - 0.001
    delta = lado * 0.11
    if e['eixo'] == 'h':
        return LineString([(x - meio, y + delta), (x + meio, y + delta)])
    return LineString([(x + delta, y - meio), (x + delta, y + meio)])


def auditar_folha_d77(e, dados, salas, parede):
    largura = e['vao_livre']
    x, y = e['x'] - largura / 2, e['y']
    faixa = box(x, y - largura, x + largura, y)
    varredura = Point(x, y).buffer(largura, quad_segs=128).intersection(faixa)
    interior = varredura.difference(portal(e, .1))
    equipamentos = {
        p['codigo']: caixa(p) for p in dados['equipamentos_geometria']
        if p['ambiente'] in ('C14', 'CL') and p['tipo'] not in ('turn', 'focus', 'subspace')
    }
    choques = [k for k, mobiliario in equipamentos.items() if varredura.intersection(mobiliario).area > TOL]
    choques_parede = varredura.intersection(parede).area
    cabe_em_cl = salas['CL'].buffer(TOL).covers(interior)
    return dict(dobradica_xy=[x, y], abre_para='CL', lado=e['lado'],
                alcance_xy=[x, round(y - largura, 3)], mobiliarios_em_conflito=choques,
                intersecao_parede_m2=round(choques_parede, 6), varredura_dentro_de_cl=cabe_em_cl,
                valida=e['lado'] == -1 and e['eixo'] == 'h' and cabe_em_cl
                and not choques and choques_parede < TOL)


def examinar_modelo(dados):
    ambientes = {e['codigo']: e for e in dados['ambientes']}
    salas = {cod: Polygon(e['poligono']) for cod, e in ambientes.items()}
    # A divisória D-U17S faz parte do ambiente programático U17 e separa
    # fisicamente a antecâmara do compartimento sanitário.
    divisoria = next(e for e in dados['particoes_internas'] if e['codigo'] == 'PI-U17-V')
    parede_u17 = box(*divisoria['rect'])
    partes_u17 = sorted(salas['U17'].difference(parede_u17).geoms, key=lambda p: p.bounds[0])
    salas['U17'], salas['U17-S'] = partes_u17

    apoio_gases = salas['T03']
    limite = unary_union([box(x, y, x + w, y + h)
                          for x, y, w, h in dados['envelopes_com_apoios']] + [apoio_gases])
    paredes = [caixa(e) for e in dados['paredes_blocos'] if e['z'] <= 0.1 < e['z'] + e['altura']]
    abertura_u17 = next(e for e in dados['portas'] if e['codigo'] == 'D-U17S')
    paredes.append(parede_u17.difference(portal(abertura_u17, 0.11)))
    parede = unary_union(paredes)

    arestas = {}
    geometrias = {}
    for e in dados['portas']:
        cod = e['codigo']
        lados = []
        coberturas = []
        for sentido in (-1, 1):
            linha = sondagem(e, sentido)
            partes = {sala: geom.intersection(linha).length / linha.length
                      for sala, geom in salas.items() if geom.intersects(linha)}
            lados.append(next((sala for sala, fracao in partes.items() if fracao > 1 - TOL),
                               f'EXT-{cod}' if not partes and not limite.intersects(linha) else 'INDETERMINADO'))
            coberturas.append({sala: round(fracao, 4) for sala, fracao in partes.items()})

        declarado = [f'EXT-{cod}' if lado == 'EXTERIOR' else lado
                     for lado in (e['de'], e['para'])]
        comparavel = ['U17' if lado == 'U17-S' else lado for lado in lados]
        obstrucao = parede.intersection(portal(e, 0.099)).area
        valido = 'INDETERMINADO' not in lados and lados[0] != lados[1] and obstrucao <= TOL
        arestas[cod] = dict(codigo=cod, tipo='porta', lados=lados, de_para=declarado,
                            confere_de_para=sorted(declarado) == sorted(comparavel),
                            cobertura_sondagem=coberturas, obstrucao_parede_m2=round(obstrucao, 6),
                            geometria_valida=valido, xy=[e['x'], e['y']], vao_m=e['vao_livre'],
                            perfis=list(POLITICAS.get(cod, ())), direcoes=DIRECOES.get(cod, {}),
                            controle=CONTROLES.get(cod, 'acesso conforme perfil e função do ambiente'))
        if cod == 'D77':
            folha = auditar_folha_d77(e, dados, salas, parede)
            arestas[cod]['folha'] = folha
            arestas[cod]['geometria_valida'] &= folha['valida']
        geometrias[cod] = portal(e, 0.1)

    equipamentos = {e['codigo']: e for e in dados['equipamentos_geometria']}
    for cod, origem, destino, y in BARREIRAS:
        equipamento = caixa(equipamentos[cod])
        x0, _, x1, _ = equipamento.bounds
        geometria = box(x0, y - 0.1, x1, y + 0.1)
        cobertura = {sala: equipamento.intersection(salas[sala]).area for sala in (origem, destino)}
        piso_bloqueado = parede.intersection(geometria).area
        valido = (equipamento.buffer(TOL).covers(geometria)
                  and all(a > TOL for a in cobertura.values())
                  and geometria.area - piso_bloqueado < TOL)
        arestas[cod] = dict(codigo=cod, tipo='equipamento_barreira', lados=[origem, destino],
                            cobertura_equipamento_m2=cobertura, geometria_valida=valido,
                            piso_bloqueado_m2=round(piso_bloqueado, 6),
                            xy=[(x0 + x1) / 2, y], vao_m=None, perfis=[B],
                            direcoes={B: (origem, destino)},
                            controle='transferência de material por ciclo; especificação do equipamento a validar')
        geometrias[cod] = geometria

    return ambientes, salas, arestas, geometrias, limite, parede


def linhas(geom):
    if geom.geom_type == 'LineString' and geom.length > TOL:
        yield geom
    elif hasattr(geom, 'geoms'):
        for parte in geom.geoms:
            yield from linhas(parte)


def estados_do_eixo(pontos, espacos, limite):
    """Particiona cada segmento em intervalos exatos e conserva as repetições."""
    eventos = []
    total = 0.0
    for a, b in zip(pontos, pontos[1:]):
        trecho = LineString([a, b])
        if trecho.length <= TOL:
            continue
        cortes = [0., trecho.length]
        ativos = []
        for cod, forma in espacos.items():
            if not forma.intersects(trecho):
                continue
            ativos.append((cod, forma))
            for inter in linhas(trecho.intersection(forma)):
                cortes.extend(trecho.project(Point(p)) for p in (inter.coords[0], inter.coords[-1]))
        for inter in linhas(trecho.intersection(limite)):
            cortes.extend(trecho.project(Point(p)) for p in (inter.coords[0], inter.coords[-1]))
        cortes.sort()
        for inicio, fim in zip(cortes, cortes[1:]):
            if fim - inicio <= TOL:
                continue
            meio = trecho.interpolate((inicio + fim) / 2)
            presentes = [cod for cod, forma in ativos if forma.contains(meio)]
            cod = presentes[0] if len(presentes) == 1 else 'AMBÍGUO' if presentes else (
                'SEM_PASSAGEM' if limite.contains(meio) else 'EXTERIOR')
            if eventos and eventos[-1]['codigo'] == cod:
                eventos[-1]['fim_m'] = total + fim
            else:
                eventos.append(dict(codigo=cod, inicio_m=total + inicio, fim_m=total + fim))
        total += trecho.length
    return eventos


def validar_rota(rota, salas, arestas, geometrias, limite, parede, terreno):
    cod = rota['codigo']
    perfil = rota.get('perfil_grafo', PERFIS_POR_FLUXO.get(cod))
    pontos = rota['pontos']
    eixo = LineString(pontos)
    eventos = estados_do_eixo(pontos, salas | geometrias, limite)
    etapas = []
    passagens = []
    erros = []
    verificacao_exterior = []
    exterior = {}
    excecoes_cm = []

    if not terreno.buffer(TOL).covers(eixo):
        erros.append('O eixo ultrapassa o limite geométrico do terreno')
    for anterior, seguinte in zip(eventos, eventos[1:]):
        a, b = anterior['codigo'], seguinte['codigo']
        if a not in arestas and b not in arestas:
            erros.append(f'Transição sem portal identificado: {a} → {b}')

    for i, estado in enumerate(eventos):
        chave = estado['codigo']
        if chave in ('SEM_PASSAGEM', 'AMBÍGUO'):
            erros.append(f"{chave} entre {estado['inicio_m']:.3f} e {estado['fim_m']:.3f} m")
        if chave not in arestas:
            continue
        aresta = arestas[chave]
        antes = eventos[i - 1]['codigo'] if i else 'PONTA_NO_PORTAL'
        depois = eventos[i + 1]['codigo'] if i + 1 < len(eventos) else 'PONTA_NO_PORTAL'
        origem = f'EXT-{chave}' if antes == 'EXTERIOR' else antes
        destino = f'EXT-{chave}' if depois == 'EXTERIOR' else depois
        if not aresta['geometria_valida'] or sorted((origem, destino)) != sorted(aresta['lados']):
            erros.append(f'{chave}: vizinhança esperada {aresta["lados"]}, obtida {[origem, destino]}')
            continue
        direcao = aresta['direcoes'].get(perfil)
        if perfil not in aresta['perfis'] or (direcao and (origem, destino) != direcao):
            erros.append(f'{chave}: passagem {origem} → {destino} fora do controle para {perfil}')
        if aresta['tipo'] == 'equipamento_barreira' and perfil == B:
            excecoes_cm.append(geometrias[chave])
        if antes == 'EXTERIOR':
            exterior.setdefault(i - 1, []).append(origem)
        if depois == 'EXTERIOR':
            exterior.setdefault(i + 1, []).append(destino)
        mediana = (estado['inicio_m'] + estado['fim_m']) / 2
        p = eixo.interpolate(mediana)
        passagens.append(dict(codigo=chave, de=origem, para=destino,
                              xy=[round(p.x, 4), round(p.y, 4)], distancia_m=round(mediana, 3),
                              tipo=aresta['tipo']))

    for i, estado in enumerate(eventos):
        chave = estado['codigo']
        if chave in salas:
            etapas.append(chave)
        if chave == 'EXTERIOR':
            vinculos = exterior.get(i, [])
            if not vinculos:
                erros.append('Trecho exterior sem vínculo físico por porta')
            etapas.extend(vinculos)
            inicio, fim = (estado[k] for k in ('inicio_m', 'fim_m'))
            verificacao_exterior.append(dict(nos=vinculos, extensao_m=round(fim - inicio, 3),
                                              inicio_xy=list(eixo.interpolate(inicio).coords[0]),
                                              fim_xy=list(eixo.interpolate(fim).coords[0])))

    parede_eixo = parede.difference(unary_union(excecoes_cm)) if excecoes_cm else parede
    colisao_parede = eixo.intersection(parede_eixo).length
    if colisao_parede > TOL:
        erros.append(f'Interseção com parede em {colisao_parede:.3f} m')

    salas_percorridas = [s for s in etapas if s in salas]
    portais_percorridos = [e['codigo'] for e in passagens]
    esperado_salas = rota.get('ordem_ambientes')
    esperado_portas = rota.get('portais_esperados', rota.get('portais'))
    if esperado_salas and esperado_salas != salas_percorridas:
        erros.append(f'A ordem em planta diverge dos ambientes esperados {esperado_salas}')
    if esperado_portas and esperado_portas != portais_percorridos:
        erros.append(f'A ordem em planta diverge dos portais esperados {esperado_portas}')
    if perfil is None:
        erros.append('Perfil de acesso não atribuído')

    entradas = [v['codigo'] for v in passagens if v['de'].startswith('EXT-')]
    saidas = [v['codigo'] for v in passagens if v['para'].startswith('EXT-')]
    return dict(codigo=cod, nome=rota['nome'], perfil_grafo=perfil, sequencia=etapas,
                portas=portais_percorridos, travessias=passagens, fora=verificacao_exterior,
                entradas_reais=entradas, saidas_reais=saidas,
                inicio_xy=pontos[0], fim_xy=pontos[-1], comprimento_eixo_m=round(eixo.length, 3),
                parede_m=round(colisao_parede, 5), valido=not erros, discrepancias=erros)


def grafo(arestas, perfil=None):
    arcos = defaultdict(set)
    for a in arestas.values():
        if not a['geometria_valida'] or (perfil and perfil not in a['perfis']):
            continue
        if perfil is None and a['tipo'] != 'porta':
            continue
        direcao = a['direcoes'].get(perfil)
        origem, destino = direcao or a['lados']
        arcos[origem].add(destino)
        if not direcao:
            arcos[destino].add(origem)
    return arcos


def arcos_por_perfil(arestas):
    perfis = sorted({perfil for a in arestas.values() for perfil in a['perfis']})
    return {perfil: {n: sorted(vizinhos) for n, vizinhos in sorted(grafo(arestas, perfil).items())}
            for perfil in perfis}


def alcancaveis(arcos, origem):
    encontrados = {origem}
    fila = deque([origem])
    while fila:
        atual = fila.popleft()
        for vizinho in arcos.get(atual, set()) - encontrados:
            encontrados.add(vizinho)
            fila.append(vizinho)
    return encontrados


def verificar_controles(arestas):
    casos = [
        (P, 'EXT-D01', 'U13', True), (P, 'EXT-D01', 'U08', False),
        (A, 'EXT-D30', 'C01', True), (A, 'EXT-D30', 'C10', False),
        (C, 'EXT-D30', 'C10', True), (C, 'EXT-D30', 'CE9', False),
        (E, 'EXT-D61', 'CE9', True), (E, 'CE9', 'C10', True),
        (I, 'C10', 'EXT-D76', True), (I, 'EXT-D76', 'M03', False),
        (I, 'EXT-D58', 'M03', True), (I, 'M03', 'M02', False),
        (B, 'M03', 'M01', True), (B, 'M01', 'M03', False),
        (K, 'EXT-D66', 'M02', True), (K, 'EXT-D66', 'M03', False),
        (J, 'U08', 'EXT-D28', True), (J, 'EXT-D28', 'EXT-D58', False),
        (R, 'C12', 'EXT-D59', True), (R, 'C12', 'C01', False),
        (R, 'EXT-D59', 'T02', False), (T, 'EXT-D74', 'C14', True),
        (T, 'C14', 'C10', False), (O, 'C11', 'EXT-D35', True),
        (O, 'C11', 'C01', False),
        (E, 'EXT-D74', 'C10', False), (ED, 'EXT-D74', 'C10', True),
        (ED, 'CL', 'C14', False), (T, 'C14', 'CL', False), (P, 'EXT-D74', 'C14', False),
    ]
    resultado = []
    for perfil, origem, destino, esperado in casos:
        observado = destino in alcancaveis(grafo(arestas, perfil), origem)
        resultado.append(dict(perfil=perfil, origem=origem, destino=destino,
                              esperado=esperado, observado=observado, passou=esperado == observado))
    return resultado


def main():
    raiz = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    geometria = raiz / 'dados.json'
    parser.add_argument('--dados', type=Path,
                        default=geometria if geometria.exists() else raiz.parent / 'V06' / 'dados.json')
    parser.add_argument('--fluxos', type=Path, default=raiz / 'fluxos.json')
    parser.add_argument('--saida', type=Path, default=raiz)
    args = parser.parse_args()
    dados = ler(args.dados)
    fluxos = ler(args.fluxos) if args.fluxos.exists() else dados['fluxos_geometria']
    args.saida.mkdir(parents=True, exist_ok=True)
    ambientes, salas, arestas, geometrias, limite, parede = examinar_modelo(dados)
    dx, dy = dados['implantacao']
    largura, altura = dados['terreno']
    terreno = box(-dx, -dy, largura - dx, altura - dy)
    itinerarios = [validar_rota(r, salas, arestas, geometrias, limite, parede, terreno) for r in fluxos]
    conexoes = grafo(arestas)
    nos = sorted(set(salas) | {v for e in arestas.values() for v in e['lados'] if v.startswith('EXT-')})
    programa = []
    for cod, sala in ambientes.items():
        subnos = [cod] + (['U17-S'] if cod == 'U17' else [])
        portas = sorted(e['codigo'] for e in arestas.values() if e['tipo'] == 'porta'
                        and e['geometria_valida'] and set(e['lados']).intersection(subnos))
        declarados = sorted(s.strip() for s in sala['acessos'].split(',') if s.strip())
        area_poligono = Polygon(sala['poligono']).area
        area_nos = sum(salas[n].area for n in subnos)
        programa.append(dict(codigo=cod, nome=sala['nome'], setor=sala['setor'],
                             area_poligono_m2=round(area_poligono, 3),
                             area_nos_circulaveis_m2=round(area_nos, 3),
                             area_divisoria_m2=round(area_poligono - area_nos, 3), subnos=subnos,
                             portas=portas, portas_declaradas=declarados,
                             confere_lista_acessos=portas == declarados, acesso_fisico=bool(portas)))
    testes = verificar_controles(arestas)
    sobreposicoes = [(a, b) for i, a in enumerate(salas) for b in list(salas)[i + 1:]
                    if salas[a].intersection(salas[b]).area > TOL]
    gravar_json(args.saida / 'itinerarios.json', itinerarios)
    gravar_json(args.saida / 'GRAFO_AUDITORIA.json', dict(
        fonte_geometria=f'{args.dados.parent.name}/{args.dados.name}',
        sha256_geometria=sha256(args.dados.read_bytes()).hexdigest(),
        fonte_fluxos=args.fluxos.name if args.fluxos.exists() else 'campo fluxos_geometria da fonte',
        sha256_fluxos=sha256((args.fluxos if args.fluxos.exists() else args.dados).read_bytes()).hexdigest(),
        ambientes_programaticos=len(ambientes), nos_internos=len(salas),
        portas=len(dados['portas']), nos_externos=sum(n.startswith('EXT-') for n in nos),
        interfaces_equipamento=len(BARREIRAS), sobreposicoes=sobreposicoes,
        folha_D77=arestas['D77']['folha'] if 'D77' in arestas else None,
        ambiente_sem_porta=[e['codigo'] for e in programa if not e['acesso_fisico']],
        divergencias_cadastro_ambientes=[e for e in programa if not e['confere_lista_acessos']],
        divergencias_portais=[e for e in arestas.values() if not e['geometria_valida'] or
                              not e.get('confere_de_para', True)],
        rotas_total=len(itinerarios), rotas_validas=sum(r['valido'] for r in itinerarios),
        rotas_com_discrepancias=[r for r in itinerarios if not r['valido']],
        testes_de_alcance=testes,
        criterio='Eixo 2D, sondagem integral do vão, paredes ao piso e política operacional de estudo.',
        verificacao_exterior='Um nó EXT- é criado somente no lado de fora de um vão específico. '
                             'Os nós EXT- têm grau 1 no grafo físico de portas e a matriz registra '
                             'cada um exclusivamente com o seu acesso. Para cada rota, os segmentos '
                             'são partidos pela interseção exata com os perímetros no plano. '
                             'Cada intervalo entre uma saída e uma entrada deve ser exterior aos '
                             'envelopes edificados e internos ao terreno, com a passagem pelo vão '
                             'correto em ambas as pontas. A continuidade decorre dos segmentos do '
                             'eixo, e as coordenadas e extensões ficam registradas em "fora".',
        limite_verificacao='Manobras, operação, controle de abertura e procedimentos requerem validação.',
    ))
    gravar_json(args.saida / 'GRAFO_ARESTAS.json', list(arestas.values()))
    gravar_json(args.saida / 'GRAFO_PERFIS.json', arcos_por_perfil(arestas))
    gravar_csv(args.saida / 'GRAFO_ARESTAS.csv',
              ['codigo', 'tipo', 'lado_menos_ou_origem', 'lado_mais_ou_destino', 'sentido_operacional',
               'valido', 'confere_de_para', 'x_m', 'y_m', 'vao_m', 'perfis_permitidos', 'controle'],
              [[a['codigo'], a['tipo'], *a['lados'],
                ' | '.join(f'{p} = {origem} → {destino}' for p, (origem, destino) in a['direcoes'].items()),
                a['geometria_valida'], a.get('confere_de_para', ''), *a['xy'], a['vao_m'],
                ', '.join(a['perfis']), a['controle']] for a in arestas.values()])
    gravar_csv(args.saida / 'GRAFO_AMBIENTES.csv',
              ['codigo', 'nome', 'setor', 'area_poligono_m2', 'area_nos_circulaveis_m2',
               'area_divisoria_m2', 'subnos', 'portas_fisicas', 'portas_declaradas',
               'confere_lista_acessos', 'acesso_fisico'],
              [[e['codigo'], e['nome'], e['setor'], e['area_poligono_m2'], e['area_nos_circulaveis_m2'],
                e['area_divisoria_m2'], ', '.join(e['subnos']),
                ', '.join(e['portas']), ', '.join(e['portas_declaradas']), e['confere_lista_acessos'],
                e['acesso_fisico']] for e in programa])
    gravar_csv(args.saida / 'GRAFO_MATRIZ_ADJACENCIA.csv', ['ambiente/porta exterior', *nos],
               [[a, *(int(b in conexoes[a]) for b in nos)] for a in nos])
    gravar_csv(args.saida / 'GRAFO_RELACOES_FUNCIONAIS.csv',
               ['ambiente_a', 'ambiente_b', 'peso_aula_4', 'motivo', 'evidencia_v07'], RELACOES_FUNCIONAIS)
    gravar_csv(args.saida / 'GRAFO_CONTROLES.csv', list(testes[0]), [list(t.values()) for t in testes])
    print(f'{len(programa)} ambientes, {len(dados["portas"])} portas, '
          f'{sum(r["valido"] for r in itinerarios)}/{len(itinerarios)} eixos válidos.')
    return int(bool(sobreposicoes)
               or not all(a['geometria_valida'] and a.get('confere_de_para', True) for a in arestas.values())
               or not all(e['acesso_fisico'] and e['confere_lista_acessos'] for e in programa)
               or not all(r['valido'] for r in itinerarios)
               or not all(t['passou'] for t in testes))


if __name__ == '__main__':
    raise SystemExit(main())
