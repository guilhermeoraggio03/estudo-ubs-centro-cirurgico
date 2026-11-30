"""Planta dos trechos com coordenação operacional, baseada nos eixos V08."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Rectangle

OUT = Path(__file__).resolve().parent
FAIXAS = [
    ('A', 'Circulação APS', '#9A3B36', [(6.9, 7.02), (6.9, 14)], (9.45, 10.1),
     'UC e saída de U14. Instrumental e RSS em carro fechado, em janela com passagem pública suspensa.'),
    ('B', 'Circuitos no pátio norte', '#9A3B36', [(6.9, 30.95), (16.9, 30.53)], (10.8, 32.2),
     'F11 estéril cruza F10/F14. Estabelecer janelas próprias para entrega limpa e coleta.'),
    ('C', 'D58 e D61', '#9A3B36', [(19, 29.4), (25.2, 30)], (22.5, 33.35),
     'Equipe CME e carga usada compartilham D58. F06 cruza a entrada da equipe CC no pátio.'),
    ('D', 'C09 e entrada em C10', '#216844', [(25.2, 21.45), (28.12, 21.45), (28.12, 23.8)], (27.75, 20.05),
     'Entrega estéril F05 em janela reservada, com prioridade para transporte assistido.'),
    ('E', 'Circulação do CC e D35', '#645579', [(25.2, 16), (25.2, 6.2), (36.8, 6.2)], (27.37, 8.65),
     'Maca assistida F08 tem prioridade. Remoção eventual F19 exige uso exclusivo e bloqueio de visadas.'),
    ('F', 'Recepção cirúrgica', '#865114', [(19.7, .1), (19.7, 1.8), (21.4, 1.8)], (17.35, 4.35),
     'C01 é recepção compartilhada. Acompanhante fica na espera; D31 tem controle de acesso.'),
    ('G', 'Abrigo e faixa de serviço', '#9A3B36', [(32, 32.8), (32, 31.15), (35.3, 31.15), (35.3, 29.9)], (36.85, 32.7),
     'Coordenar F07/F14 no abrigo e cruzamento F07/F13 de carro de resíduos com manutenção.'),
    ('H', 'C14, D74 e D77', '#865114', [(33.6, 28.9), (33.6, 20.3)], (37.1, 23.5),
     'F04D exige equipe previamente trocada e controle antes de D74. Bloquear a passagem durante a manutenção F13.'),
]


def plotar():
    dados = json.loads((OUT/'dados.json').read_text(encoding='utf8'))
    elementos = [Rectangle((b['x'],b['y']),b['w'],b['h']) for b in dados['paredes_blocos']
                 if b['z'] < .81 < b['z']+b['altura']]
    fig = plt.figure(figsize=(13.8, 8.3), facecolor='white')
    ax = fig.add_axes([.055,.1,.57,.76], aspect='equal', xlim=(-2,39.6), ylim=(-3.1,37))
    ax.add_collection(PatchCollection(elementos, facecolor='#384955', edgecolor='none'))
    for f in dados['fluxos_geometria']:
        x, y = zip(*f['pontos'])
        ax.plot(x,y,c=f['cor'],alpha=.2,lw=.9,zorder=2)
    for codigo, _, cor, pontos, (tx,ty), _ in FAIXAS:
        x,y = zip(*pontos)
        if codigo in ('B','C'):
            ax.scatter(x,y,color=cor,s=30,zorder=4,edgecolors='white',linewidth=.6)
        else:
            ax.plot(x,y,c=cor,lw=3,alpha=.8,zorder=3,solid_capstyle='round')
        ax.annotate(codigo,pontos[0],(tx,ty),ha='center',va='center',weight='bold',color='white',fontsize=8,
                    bbox=dict(boxstyle='circle,pad=.38',fc=cor,ec='white',lw=.8),zorder=5,
                    arrowprops=dict(arrowstyle='-',color=cor,lw=1))
    ax.set_xlabel('x local (m)')
    ax.set_ylabel('y local (m)')
    ax.set_xticks(range(0,40,5))
    ax.set_yticks(range(0,40,5))
    ax.grid(color='#D9E1E4',linewidth=.35)
    ax.set_axisbelow(True)
    ax.annotate('N', (.96,.98),(.96,.91),xycoords='axes fraction',ha='center',va='center',
                arrowprops=dict(arrowstyle='-|>',color='#384955'),color='#384955',weight='bold')
    fig.text(.07,.938,'Cruzamentos e trechos compartilhados',fontsize=23,weight='bold',color='#1E2C36')
    fig.text(.07,.902,'UBS e centro cirúrgico · V08',fontsize=13,color='#384955')
    y = .84
    from textwrap import fill
    for codigo,titulo,cor,_,_,descricao in FAIXAS:
        fig.text(.65,y,f'{codigo}  {titulo}',color=cor,fontsize=11,weight='bold')
        fig.text(.65,y-.022,fill(descricao,width=59),va='top',color='#1E2C36',fontsize=9,linespacing=1.3)
        y -= .100
    fig.text(.07,.042,'Eixos de circulação em segundo plano. Matriz completa em CONFLITOS_FLUXOS_V08.csv.',fontsize=8,color='#384955')
    fig.savefig(OUT/'MAPA_CONFLITOS_V08.pdf')
    plt.close(fig)


if __name__ == '__main__':
    plotar()
