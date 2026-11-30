"""Orientação e verificação do espaço imediato de uso dos móveis da APS."""
from math import cos, sin, pi
from shapely.geometry import box, Polygon, Point, LineString

ANG = {'-Y':0, '+X':90, '+Y':180, '-X':270}
DIR = {'-Y':(0,-1),'+Y':(0,1),'+X':(1,0),'-X':(-1,0)}

def rect(e):
    return box(e['x'],e['y'],e['x']+e['w'],e['y']+e['h'])

def atrib(e,direcao):
    e.update(olhar=direcao,angulo_graus=ANG[direcao])

def zona(e,lado,larg=.62,prof=.70):
    x,y,w,h=[e[k] for k in ('x','y','w','h')]
    cx,cy=x+w/2,y+h/2
    if lado=='-Y':return box(cx-larg/2,y-prof,cx+larg/2,y)
    if lado=='+Y':return box(cx-larg/2,y+h,cx+larg/2,y+h+prof)
    if lado=='-X':return box(x-prof,cy-larg/2,x,cy+larg/2)
    return box(x+w,cy-larg/2,x+w+prof,cy+larg/2)

def varreduras(d):
    arcos=[]
    for a in d['portas']:
        if a['tipo'] not in ('swing','double'): continue
        x,y,w,s=[a[k] for k in ('x','y','vao_livre','lado')]
        v=a['eixo']=='v'
        n=2 if a['tipo']=='double' else 1
        for j in range(n):
            hx=x if v else x-w/2+j*w
            hy=y-w/2+j*w if v else y
            pts=[(hx,hy)]
            for i in range(33):
                t=i*pi/64
                b=(1-2*j)*w/n*cos(t)
                c=s*w/n*sin(t)
                pts.append((hx+(c if v else b),hy+(b if v else c)))
            arcos.append(Polygon(pts))
    return arcos

def aplicar(d):
    salas={r['codigo']:r for r in d['ambientes']}
    for i,x in enumerate((30.30,31.65,33.0),1):
        codigo='T02-R'+str(i)
        if not any(e['codigo']==codigo for e in d['equipamentos_geometria']):
            d['equipamentos_geometria'].append(dict(codigo=codigo, ambiente='T02',
                nome='Contêiner com tampa '+str(i)+' | reserva de segregação',tipo='box',
                x=x,y=34.12,w=.67,h=.72,altura=1.0,fonte='Hipótese V05. Frações e volumes sujeitos ao PGRSS.'))
    objs={e['codigo']:e for e in d['equipamentos_geometria'] if e['ambiente'][0] in 'UT'}
    def move(c,x,y):objs[c].update(x=x,y=y)
    def setdir(c,f):atrib(objs[c],f)
    for i in range(1,4):setdir('U01-A'+str(i),'+X')
    setdir('U01-M01','-X')
    setdir('U01-BAL','-X')
    for c in ('U05','U06','U09','U10','U12','U14'):
        setdir(c+'-S0','-Y');setdir(c+'-S1','-Y')
        setdir(c+'-M02','-X' if c=='U12' else '+Y')
        setdir(c+'-M','-Y')
    # Distribuição em duas faces da mesa da sala coletiva.
    for i,(x,y,f) in enumerate([(1.65,23.30,'+Y'),(2.85,23.30,'+Y'),(1.65,25.30,'-Y'),(2.85,25.30,'-Y')],1):
        c='U11-M0'+str(i);move(c,x,y);setdir(c,f)
    # Lugares nos lados curtos da mesa, liberando a chegada ao cômodo.
    move('U18-M01',10.19,27.40);setdir('U18-M01','+X')
    move('U18-M02',12.46,27.40);setdir('U18-M02','-X')
    move('U16-M01',10.98,20.23);setdir('U16-M01','+X')
    setdir('U16-M02','-Y')
    for cod,f in [('U13-(P)','-Y'),('U13-(E)','+Y'),('U15-P1','+Y'),('U15-P2','+Y')]:setdir(cod,f)
    for cod in ('U03','U04'):
        x=salas[cod]['x']; move(cod+'-B',x+.19,.215); setdir(cod+'-B','+Y')
        move(cod+'-L',x+1.88,.215); setdir(cod+'-L','+Y')
        move(cod+'-G',x+.58,1.05)
    move('U17-ARM',9.5,25.14)
    move('U17-B',13.0,25.33);setdir('U17-B','-Y')
    move('U17-L',11.12,25.48);setdir('U17-L','-Y')
    move('U17-G',11.4,23.66)
    for cod,f in [('U07-EST','-Y'),('T01-ARM','-Y'),('U19-ES','-X'),('U20-TQ','+Y'),
                  ('U21-M01','+Y'),('U21-M02','+Y'),('U17-ARM','+X'),('U13-F','+Y'),
                  ('U15-BC','+Y'),('U13-BC','+Y'),('U08-BC','+Y'),('U18-BC','+Y'),('U19-BC','+Y'),('U19-M01','+Y')]:
        setdir(cod,f)
    for i in range(1,4):setdir('T02-R'+str(i),'-Y')
    move('T03-GAS',37.3,26.18);setdir('T03-GAS','+Y')
    arcos=varreduras(d)
    for e in objs.values():
        if e['tipo'] not in ('sink','cabinet') or e['codigo'] in ['U03-L','U04-L','U17-L','U07-EST','T01-ARM','U20-TQ']:continue
        r=salas[e['ambiente']]
        obst=[rect(item) for item in objs.values() if item is not e and item['ambiente']==e['ambiente'] and item['tipo'] not in ('turn','subspace')]
        # Encontrar o encaixe de menor deslocamento com frente e bancada livres.
        poss=[]
        for f,y in [('+Y',r['y']+.035),('-Y',r['y']+r['h']-.035-e['h'])]:
            for i in range(1,int((r['w']-e['w'])*20)):
                x=round(r['x']+i*.05,3)
                candidato=dict(e,x=x,y=round(y,3))
                frente=zona(candidato,f)
                total=frente.union(rect(candidato))
                if not rect(r).buffer(.001).covers(total):continue
                if any(total.intersection(o).area>.0001 for o in obst+arcos):continue
                poss.append(((x-e['x'])**2+(y-e['y'])**2,x,y,f))
        if not poss:raise ValueError(e['codigo']+' sem frente livre')
        _,x,y,f=min(poss)
        move(e['codigo'],x,round(y,3));atrib(e,f)
    # Verificar em conjunto após o último deslocamento.
    for e in objs.values():
        if e['tipo'] in ('subspace','turn'):continue
        r=salas[e['ambiente']]
        other=[rect(o) for o in objs.values() if o is not e and o['ambiente']==e['ambiente'] and o['tipo'] not in ('subspace','turn')]
        if not rect(r).buffer(.001).covers(rect(e)):raise ValueError(e['codigo']+' excede sala')
        if any(rect(e).intersection(g).area>.0005 for g in other+arcos):raise ValueError(e['codigo']+' interfere com elemento fixo ou porta')
        if e['tipo'] in ('sink','toilet','cabinet','shelf'):
            frente=zona(e,e['olhar'])
            if not rect(r).buffer(.001).covers(frente) or any(frente.intersection(g).area>.001 for g in other):
                raise ValueError(e['codigo']+' aproximação obstruída')
    for c in ('U03','U04','U17'):
        giro=objs[c+'-G']; circulo=Point(giro['x']+.75,giro['y']+.75).buffer(.75)
        assert rect(salas[c]).covers(circulo)
        assert all(circulo.intersection(rect(objs[c+'-'+mob])).area<.001 for mob in ('B','L'))
    # O eixo de cada assento de trabalho deve alcançar a sua mesa.
    destinos={'U01-M01':'U01-BAL','U16-M01':'U16-BAL','U16-M02':'U16-BAL',
              'U18-M01':'U18-M','U18-M02':'U18-M','U13-(P)':'U13-MES','U13-(E)':'U13-MES'}
    for i in range(1,5):destinos['U11-M0'+str(i)]='U11-T'
    for c in ('U05','U06','U09','U10','U12','U14'):
        for s in ('-M02','-S0','-S1'):destinos[c+s]=c+'-D'
    for cadeira,mesa in destinos.items():
        e=objs[cadeira]; dx,dy=DIR[e['olhar']]
        cx,cy=rect(e).centroid.coords[0]
        visada=LineString([(cx,cy),(cx+dx*3,cy+dy*3)])
        hit=visada.intersection(rect(objs[mesa]))
        if hit.is_empty:raise ValueError(cadeira+' fora do eixo da mesa')
        limite=Point(cx,cy).distance(hit)
        for outro in objs.values():
            if outro['ambiente']!=e['ambiente'] or outro['codigo'] in (cadeira,mesa):continue
            trecho=visada.intersection(rect(outro))
            if not trecho.is_empty and Point(cx,cy).distance(trecho)<limite-.001:
                raise ValueError(cadeira+' visada obstruída por '+outro['codigo'])
    for c in ('U03','U04','U17'):
        b=objs[c+'-B']; x,y=b['x'],b['y']
        lado=box(x+.42,y,x+1.22,y+1.20) if c!='U17' else box(x-.8,y+.65-1.2,x,y+.65)
        assert rect(salas[c]).covers(lado) and lado.intersection(rect(objs[c+'-L'])).area<.001
    for c in ('U03','U04','U17'):
        r=salas[c]
        if c=='U17':
            bars=[('BL',13.51,25.13,.05,.75),('BT',12.18,25.91,.74,.05)]
        else:
            bars=[('BL',r['x']+.045,.27,.05,.75),('BT',r['x']+.68,.245,.74,.05)]
        for code,x,y,w,h in bars:
            d['equipamentos_geometria'].append(dict(codigo=c+'-'+code,ambiente=c,nome='Barra de apoio '+('lateral' if code=='BL' else 'de fundo'),tipo='grabbar',x=x,y=y,w=w,h=h,altura=.77,cota_base=.72,fonte='Reserva V05. Validar fixação e posição final.'))
    return d
