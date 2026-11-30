"""Verificação cinemática de transporte com batedura em planta."""
from math import ceil, dist

import numpy as np
import shapely
from shapely.affinity import rotate
from shapely.geometry import box


def testar_maca(fluxos, obstaculos):
    """Procurar sequência de orientações contíguas livres ao longo de cada eixo."""
    passo = .04
    delta = 5
    margem = .07
    # A margem cobre a rotação entre amostras (4,7 cm) e meia translação (2 cm).
    retangulo = box(-.35, -1, .35, 1).buffer(margem, join_style=2)
    angulos = range(0, 180, delta)
    formas = np.array([np.asarray(rotate(retangulo, a, origin=(0, 0)).exterior.coords) for a in angulos])
    linhas = []
    resultados = []
    for fluxo in fluxos:
        if 'inicio_maca' not in fluxo:
            continue
        inicio = tuple(fluxo['inicio_maca'])
        eixo = fluxo['pontos'][fluxo['pontos'].index(inicio):]
        centros = [np.asarray(eixo[0])]
        for a, b in zip(eixo, eixo[1:]):
            n = max(1, ceil(dist(a, b) / passo))
            centros.extend(np.linspace(a, b, n + 1)[1:])
        livres = [~shapely.intersects(obstaculos, shapely.polygons(formas + pt)) for pt in centros]

        # Primeiro centro com qualquer orientação; permite manobra contígua em cada centro.
        custos = np.where(livres[0], 0., np.inf)
        if 'angulo_inicial_maca' in fluxo:
            inicial = fluxo['angulo_inicial_maca']//delta
            custos[np.arange(len(angulos)) != inicial] = np.inf
        pais = []
        bloqueio = None
        for i, mascara in enumerate(livres):
            novos = np.where(mascara, custos, np.inf)
            anteriores = np.where(np.isfinite(novos), np.arange(len(angulos)), -1)
            for _ in angulos:
                alterou = False
                for direcao in (-1, 1):
                    candidatos = np.roll(novos, direcao) + 1
                    melhora = mascara & (candidatos < novos)
                    if melhora.any():
                        anteriores[melhora] = np.roll(anteriores, direcao)[melhora]
                        novos[melhora] = candidatos[melhora]
                        alterou = True
                if not alterou:
                    break
            if not np.isfinite(novos).any():
                bloqueio = centros[i].tolist()
                break
            custos = novos
            pais.append(anteriores)

        if bloqueio is None:
            angulo = fluxo['angulo_final_maca']//delta if 'angulo_final_maca' in fluxo else int(np.argmin(custos))
            if not np.isfinite(custos[angulo]):
                bloqueio = centros[-1].tolist()
        if bloqueio is None:
            reverso = []
            for i in reversed(range(len(centros))):
                anterior = int(pais[i][angulo])
                reverso.append([fluxo['codigo'], i, *centros[i].round(3), anterior * delta, angulo * delta])
                angulo = anterior
            linhas.extend(reversed(reverso))
        resultados.append(dict(fluxo=fluxo['codigo'], passou=bloqueio is None, centros=len(centros),
                                inicio=eixo[0], fim=eixo[-1], primeiro_bloqueio=bloqueio))
    ensaio = dict(maca_m=[.70, 2.00], margem_m=margem, translacao_max_m=passo,
                  rotacao_graus=delta, resultados=resultados)
    return ensaio, linhas
