"""Percursos ambulantes de acolhimento, consulta e saída. Coordenadas locais em metros."""
from math import dist

def aplicar(d):
    routes = [
        ('F16','Consulta APS pela escuta e pelo consultório U05','#147578',
         [(6.9,-3),(6.9,10.5),(8.65,10.5),(6.9,10.5),(6.9,15),(9,15)]),
        ('F17','Saída da consulta APS pela recepção','#785490',
         [(9,15),(6.9,15),(6.9,-3)]),
        ('F18','Saída da vacinação pela recepção','#BC6A18',
         [(9,6.95),(6.9,6.95),(6.9,-3)])]
    existing={f['codigo'] for f in d['fluxos_geometria']}
    for cod,nome,cor,p in routes:
        assert cod not in existing,cod
        d['fluxos_geometria'].append(dict(codigo=cod,nome=nome,cor=cor,pontos=[list(v) for v in p],comprimento_eixo_m=round(sum(dist(a,b) for a,b in zip(p,p[1:])),2)))
    return d

