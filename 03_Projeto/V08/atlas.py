"""Atlas vetorial e caderno de pranchas da revisão V08."""
from itertools import pairwise
from math import atan2, ceil, cos, dist, hypot, pi, sin
from pathlib import Path
import json

import fitz
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A2, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union


HERE = Path(__file__).resolve().parent
BASE = HERE.parent / 'V06'
OUT = HERE / 'pranchas'
W, H = landscape(A2)
INK, TEXT, MUTE = '#172B38', '#293E49', '#4C6270'
EDGE, LIGHT, WHITE = '#D5E0E3', '#F1F5F6', '#FFFFFF'
PALETTES = {
    'UBS': ('Atenção primária', '#D9EEEF', '#13616A'),
    'CC_publico': ('Admissão cirúrgica', '#F2E0EA', '#864364'),
    'CC': ('Cirurgia e recuperação', '#E7E1F2', '#58427E'),
    'CME': ('Processamento de materiais', '#DCEFE2', '#256442'),
    'Servico': ('Apoio e serviços', '#F5E8D5', '#805417'),
    'Tecnico': ('Infraestrutura', '#E9EBE8', '#4F5D61'),
    'Circulacao': ('Circulações', '#E8EDF1', '#344D61'),
}
OPTIONS = (20, 25, 30, 40, 50, 60, 75, 100, 125, 150, 200)
WINDOW = (44, 118, 1110, 910)
FULL = (-3.5, -3.55, 39.7, 37.1)
DETAILS = {
    'F02': ('Transferência do paciente e entrada em sala', (23.2, 16.3, 32.2, 26.7)),
    'F04': ('Acesso esquerdo, barreira e escovação', (23.5, 14, 35, 29.7)),
    'F04D': ('Acesso direito por D74 e D77', (29.5, 15.8, 37.6, 31.1)),
    'F09': ('Equipamentos de barreira da CME', (15.9, 20.1, 24.9, 29.1)),
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def geometry(data):
    wall_rects = [
        box(w['x'], w['y'], w['x'] + w['w'], w['y'] + w['h'])
        for w in data['paredes_blocos'] if w['tag'] == 'Paredes_planta'
    ]
    wall_rects.extend(box(*part['rect']) for part in data['particoes_internas'])
    return unary_union(wall_rects)


def font_setup():
    system = Path('C:/Windows/Fonts')
    for name, filename, fallback in (
        ('Normal', 'arial.ttf', 'Helvetica'),
        ('Bold', 'arialbd.ttf', 'Helvetica-Bold'),
    ):
        file = system / filename
        if file.exists():
            pdfmetrics.registerFont(TTFont(name, str(file)))
        else:
            pdfmetrics.registerFont(pdfmetrics.getFont(fallback))
            FONTS[name] = fallback


FONTS = {'Normal': 'Normal', 'Bold': 'Bold'}


class Sheet:
    def __init__(self, filename, title, category, intro, accent):
        self.filename = filename
        self.c = canvas.Canvas(str(OUT / f'{filename}.pdf'), pagesize=(W, H))
        self.c.setTitle(f'{title} | UBS + cirurgia ambulatorial V08')
        self.accent = accent
        self.rect(0, H - 9, W, 9, accent)
        self.text(44, H - 38, 'UBS + CIRURGIA AMBULATORIAL   /   ' + category.upper(), 13, accent, bold=True)
        self.text(44, H - 80, title, 33, bold=True)
        self.text(44, H - 106, intro, 15, MUTE)
        self.text(W - 44, H - 40, 'REVISÃO V08', 15, accent, bold=True, align='right')
        self.line(44, H - 124, W - 44, H - 124, EDGE)
        self.line(44, 53, W - 44, 53, EDGE)
        self.text(44, 33, 'Estudo preliminar acadêmico  •  Planta e fluxos da revisão V08', 12, MUTE)
        self.text(W - 44, 33, filename.replace('_', '  /  '), 12, MUTE, align='right')

    def text(self, x, y, value, size=14, color=INK, *, bold=False, align='left'):
        self.c.setFillColor(HexColor(color))
        self.c.setFont(FONTS['Bold' if bold else 'Normal'], size)
        draw = {'left': self.c.drawString, 'center': self.c.drawCentredString, 'right': self.c.drawRightString}
        draw[align](x, y, str(value))

    def wrap(self, x, y, value, width, size=15, leading=21, color=TEXT, *, bold=False):
        font = FONTS['Bold' if bold else 'Normal']
        for paragraph in str(value).splitlines():
            row = ''
            for word in paragraph.split():
                candidate = f'{row} {word}'.strip()
                if row and pdfmetrics.stringWidth(candidate, font, size) > width:
                    self.text(x, y, row, size, color, bold=bold)
                    y -= leading
                    row = word
                else:
                    row = candidate
            if row:
                self.text(x, y, row, size, color, bold=bold)
                y -= leading
        return y

    def line(self, x, y, X, Y, color=EDGE, weight=1):
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(weight)
        self.c.line(x, y, X, Y)

    def rect(self, x, y, w, h, fill, stroke=None, weight=1):
        self.c.setFillColor(HexColor(fill or WHITE))
        self.c.setStrokeColor(HexColor(stroke or fill or WHITE))
        self.c.setLineWidth(weight)
        self.c.rect(x, y, w, h, fill=int(fill is not None), stroke=int(stroke is not None))

    def disk(self, x, y, radius, fill, stroke=None, weight=1):
        self.c.setFillColor(HexColor(fill))
        self.c.setStrokeColor(HexColor(stroke or fill))
        self.c.setLineWidth(weight)
        self.c.circle(x, y, radius, fill=1, stroke=int(stroke is not None))

    def path(self, lines, color, weight=1, fill=None, closed=False):
        path = self.c.beginPath()
        for vertices in lines:
            first, *rest = vertices
            path.moveTo(*first)
            for xy in rest:
                path.lineTo(*xy)
            if closed:
                path.close()
        self.c.setStrokeColor(HexColor(color))
        self.c.setFillColor(HexColor(fill or WHITE))
        self.c.setLineWidth(weight)
        self.c.drawPath(path, stroke=int(weight > 0), fill=int(fill is not None), fillMode=0)

    def save(self):
        self.c.showPage()
        self.c.save()
        file = OUT / f'{self.filename}.pdf'
        with fitz.open(file) as doc:
            doc[0].get_pixmap(matrix=fitz.Matrix(1.35, 1.35), alpha=False).save(file.with_suffix('.png'))
        return file


def draw_furniture(d, items, project, bounds):
    region = box(*bounds)
    for item in items:
        x, y, w, h = (item[k] for k in ('x', 'y', 'w', 'h'))
        kind = item['tipo']
        if kind in ('turn', 'subspace') or not region.intersects(box(x, y, x + w, y + h)):
            continue
        X, Y = project(x, y)
        w_pt, h_pt = project(x + w, y + h)
        width, height = w_pt - X, h_pt - Y
        d.rect(X, Y, width, height, '#F8FAFA', '#78949A', .6)
        angle = (item.get('angulo_graus') or 0) * pi / 180
        ux, uy = cos(angle), sin(angle)

        def symbol(coords, weight=.7):
            def at(u, v):
                return X + width * (.5 + u * ux - v * uy), Y + height * (.5 + u * uy + v * ux)
            d.path([[at(*p) for p in coords]], '#557780', weight)

        if kind == 'chair':
            symbol([(-.43,.39),(.43,.39)], 1.25)
            symbol([(-.38,.21),(-.38,-.33),(.38,-.33),(.38,.21)])
        elif kind == 'toilet':
            symbol([(-.38,.4),(.38,.4),(.38,.2),(-.38,.2),(-.38,.4)])
            symbol([(.28*cos(i*pi/12),-.1+.3*sin(i*pi/12)) for i in range(25)])
        elif kind == 'sink':
            symbol([(-.32,.18),(.32,.18),(.30,-.22),(.20,-.31),(-.20,-.31),(-.30,-.22),(-.32,.18)])
            symbol([(0,.36),(0,.06)], 1.1)
        elif kind == 'bed':
            d.rect(X + .14 * width, Y + .12 * height, .72 * width, .76 * height, None, '#78949A', .6)
        elif any(word in item['nome'].casefold() for word in ('bancada', 'balcão', 'mesa de trabalho')):
            symbol([(-.38,.30),(.38,.30)], 1.05)


def draw_openings(d, data, xy, scale, bounds):
    visible = box(*bounds).buffer(1.5)
    for w in data['janelas']:
        if visible.covers(Point(w['x'], w['y'])):
            x, y = xy(w['x'], w['y'])
            half = w['largura'] * scale / 2
            if w['eixo'] == 'v':
                d.line(x, y-half, x, y+half, '#6A9DA8', 2)
            else:
                d.line(x-half, y, x+half, y, '#6A9DA8', 2)

    def swing(x, y, radius, a, b):
        coords = [(x + radius*cos(a+(b-a)*i/16), y + radius*sin(a+(b-a)*i/16)) for i in range(17)]
        d.path([coords], '#84949A', .7)
        d.line(x, y, *coords[-1], '#536C72', 1)

    for door in data['portas']:
        if not visible.covers(Point(door['x'], door['y'])):
            continue
        x, y = xy(door['x'], door['y'])
        side, axis, kind = (door[k] for k in ('lado', 'eixo', 'tipo'))
        half = door['vao_livre'] * scale / 2
        if axis == 'h':
            d.line(x-half, y, x+half, y, WHITE, .21 * scale)
        else:
            d.line(x, y-half, x, y+half, WHITE, .21 * scale)
        if side and kind in ('swing', 'double'):
            radius = half if kind == 'double' else 2 * half
            if axis == 'h':
                swing(x-half, y, radius, 0, side*pi/2)
                if kind == 'double':
                    swing(x+half, y, radius, pi, pi-side*pi/2)
            else:
                swing(x, y-half, radius, pi/2, 0 if side > 0 else pi)
                if kind == 'double':
                    swing(x, y+half, radius, -pi/2, 0 if side > 0 else -pi)
        elif kind in ('slide', 'passbox'):
            col = '#527B86' if kind == 'slide' else '#377650'
            shift = .09 * scale
            if axis == 'h':
                d.line(x-half, y+shift, x+half, y+shift, col, 1.25)
                d.line(x, y-shift, x+half, y-shift, col, 1)
            else:
                d.line(x+shift, y-half, x+shift, y+half, col, 1.25)
                d.line(x-shift, y, x-shift, y+half, col, 1)


def direction(d, x, y, ux, uy, color, length=15):
    tip = (x + ux * length/2, y + uy * length/2)
    root = (x - ux * length/2, y - uy * length/2)
    d.path([[tip, (root[0] + uy*5, root[1] - ux*5), (root[0] - uy*5, root[1] + ux*5)]],
           WHITE, 1.2, color, closed=True)


def draw_flow(d, flow, it, xy, shown):
    color = d.accent
    coords = [xy(*p) for p in flow['pontos']]
    d.c.setLineJoin(1)
    d.c.setLineCap(1)
    d.path([coords], WHITE, 8)
    if flow['codigo'] == 'F09':
        d.c.setDash([9, 5])
    d.path([coords], color, 4.8)
    d.c.setDash()

    pairs = list(pairwise(coords))
    passage = [xy(*ev['xy']) for ev in it.get('travessias',[]) if ev.get('xy')]
    for ind, (a, b) in enumerate(pairs):
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy)
        if length < 23:
            continue
        ux, uy = dx / length, dy / length
        count = int(ceil(length / 73))
        for idx in range(count):
            fractions = (.33,.20,.78) if ind % 2 else (.67,.78,.20)
            anchors = [(a[0]+dx*(idx+frac)/count,a[1]+dy*(idx+frac)/count) for frac in fractions]
            best = next(((x,y) for x,y in anchors if shown.contains(Point(x,y)) and all(
                hypot(px-x,py-y) >= 16 for px,py in [coords[0],coords[-1],*passage]
            )),None)
            if not best:
                continue
            X,Y = best
            tip = Point(X,Y)
            if any((q[0]-p[0])*ux+(q[1]-p[1])*uy < 0 and LineString([p,q]).distance(tip) < .025
                   for p,q in pairs):
                X, Y = X+uy*5, Y-ux*5
            direction(d, X, Y, ux, uy, color)

    marks = []
    points = []
    for idx, event in enumerate(it.get('travessias', []), start=1):
        if event.get('xy'):
            points.append((str(idx), xy(*event['xy']), 7.1))
    points.extend([('O', coords[0], 10), ('D', coords[-1], 10)])
    for label, (x, y), radius in points:
        if not shown.buffer(-radius-2).covers(Point(x, y)):
            continue
        X, Y = x, y
        duplicate = next(((px, py, pr) for px, py, pr in marks if dist((X,Y),(px,py)) < radius + pr + 4), None)
        if duplicate:
            options = [(x+20*cos(i*pi/4),y+20*sin(i*pi/4)) for i in range(8)]
            viable = [
                (a,b) for a,b in options if shown.buffer(-radius-2).covers(Point(a,b))
                and all(dist((a,b),(px,py)) > radius+pr+4 for px,py,pr in marks)
            ]
            if not viable:
                continue
            X, Y = viable[0]
            d.line(x, y, X, Y, color, 1.1)
        solid = label in ('O', 'D')
        d.disk(X, Y, radius, color if solid else WHITE, WHITE if solid else color, 1.45)
        d.text(X, Y-(3.5 if solid else 2.9), label, 10 if solid else 8, WHITE if solid else color, bold=True, align='center')
        marks.append((X,Y,radius))
    return LineString(coords).buffer(11), marks


def fit_scale(bounds, width, height):
    x1, y1, x2, y2 = bounds
    limit = min((width-25)/(x2-x1), (height-25)/(y2-y1))
    denominator = next(n for n in OPTIONS if 1000*mm/n <= limit)
    return denominator, 1000*mm/denominator


def draw_map(d, data, walls, bounds, window, flow=None, itinerary=None, overview=False, terrain=False):
    x1, y1, x2, y2 = bounds
    x, y, w, h = window
    n, scale = fit_scale(bounds, w, h)
    ox, oy = x + (w-(x2-x1)*scale)/2, y + (h-(y2-y1)*scale)/2

    def xy(a, b):
        return ox+(a-x1)*scale, oy+(b-y1)*scale

    minx, miny = xy(x1,y1)
    maxx, maxy = xy(x2,y2)
    shown = box(minx,miny,maxx,maxy)
    world = box(*bounds)
    d.rect(x, y, w, h, '#FCFDFD', EDGE)
    d.c.saveState()
    clip = d.c.beginPath()
    clip.rect(minx,miny,maxx-minx,maxy-miny)
    d.c.clipPath(clip, stroke=0, fill=0)
    if terrain:
        X,Y = xy(-5,-7)
        d.rect(X,Y,45*scale,45*scale,'#F5F7F2','#687E73',1.2)
    for x0,y0,w0,h0,fill in (
        (13.8,0,2.2,29,'#E8F0E3'), (0,32,12,4,'#F1F6EA'),
        (35.05,3.5,4.5,5.5,'#EEEAE1'), (16,29,18.8,2.2,'#EFEDE6')
    ):
        X, Y = xy(x0,y0)
        d.rect(X,Y,w0*scale,h0*scale,fill,'#CCD5CD',.65)
    if terrain:
        d.text(*xy(17.5,-5.2),'FRENTE DO LOTE  /  45 m',10,MUTE,align='center')
        d.text(*xy(6,34),'RESERVA DE EXPANSÃO',10,MUTE,align='center')
        d.text(*xy(25.4,30.8),'ACESSOS DE SERVIÇO',10,MUTE,align='center')
    candidates = []
    for room in data['ambientes']:
        polygon = Polygon(room['poligono'])
        visible = polygon.intersection(world)
        if visible.is_empty or visible.area < .25:
            continue
        _, fill, fg = PALETTES[room['setor']]
        if flow and room['codigo'] not in itinerary['sequencia']:
            fill = '#EEF2F2'
            fg = MUTE
        d.path([[xy(*p) for p in room['poligono']]], '#BBC9C9', .55, fill, closed=True)
        candidates.append((room,visible,fg))
    vw = walls.intersection(world)
    polys = [vw] if vw.geom_type == 'Polygon' else getattr(vw, 'geoms', [])
    for polygon in polys:
        if polygon.geom_type != 'Polygon':
            continue
        rings = [polygon.exterior, *polygon.interiors]
        d.path([[xy(*p) for p in ring.coords] for ring in rings], MUTE, 0, '#64757A', closed=True)
    draw_furniture(d, data['equipamentos_geometria'], xy, bounds)
    draw_openings(d, data, xy, scale, bounds)
    if not overview and (not flow or flow['codigo'] == 'F04D'):
        for door in data['portas']:
            if door['codigo'] in ('D74', 'D77') and world.covers(Point(door['x'], door['y'])):
                d.text(*xy(door['x']+.67, door['y']+.14),door['codigo'],8,'#275854',bold=True)
        for item in data['equipamentos_geometria']:
            if item['codigo'] in ('C14-QN','C14-IT') and world.covers(Point(item['x'],item['y'])):
                d.text(*xy(item['x']+.06,item['y']+.16),item['codigo'].split('-')[-1],8,'#275854',bold=True)
    route_area, marks = (draw_flow(d,flow,itinerary,xy,shown) if flow else (Polygon(), []))
    used = [box(x-r-2,y-r-2,x+r+2,y+r+2) for x,y,r in marks]
    for room, visible, fg in sorted(candidates, key=lambda item: item[1].area):
        label = room['codigo']
        size = 9.4 if overview else 10.1
        text_half = pdfmetrics.stringWidth(label,FONTS['Bold'],size)/2 + 3
        x0,y0,x3,y3 = visible.bounds
        center = visible.representative_point()
        if label in ('U02', 'C02', 'CF'):
            anchor_set = [(center.x,y0+.82*(y3-y0)), (center.x,y0+.65*(y3-y0))]
        else:
            anchor_set = [(center.x,center.y)]
        anchor_set.extend((x0+u*(x3-x0),y0+v*(y3-y0)) for u,v in
                          ((.5,.72),(.27,.58),(.72,.58),(.5,.28),(.72,.74),(.23,.24),(.72,.24)))
        for a,b in anchor_set:
            xpt,ypt = xy(a,b)
            chip = box(xpt-text_half,ypt-5.5,xpt+text_half,ypt+5.5)
            if not visible.covers(Point(a,b)) or not shown.covers(chip):
                continue
            if route_area.intersects(chip) or any(shape.intersects(chip) for shape in used):
                continue
            d.rect(xpt-text_half,ypt-5.5,2*text_half,11,WHITE)
            d.text(xpt,ypt-3.25,label,size,fg,bold=True,align='center')
            used.append(chip)
            break
    d.c.restoreState()
    return n, scale


def compass_scale(d, x, y, n, scale):
    d.line(x+10,y+3,x+10,y+23,INK,1.5)
    direction(d,x+10,y+25,0,1,INK)
    d.text(x+10,y+35,'N',10,bold=True,align='center')
    x += 42
    step = .5 if n <= 50 else 1
    for i in range(4):
        d.rect(x+i*step*scale,y+12,step*scale,6,INK if i%2==0 else WHITE,INK,.65)
    def metres(val):
        return f'{val:g}'.replace('.', ',')
    for i in (0,1,2,4):
        d.text(x+i*step*scale,y,metres(i*step),10,align='center')
    d.text(x+4*step*scale+13,y,'m',10)
    d.text(x,y+29,f'1:{n} em A2   •   Norte de projeto',11,MUTE)
def route_bounds(points):
    cols, rows = zip(*points, strict=True)
    # Reserve room around endpoints so thresholds and room IDs remain visible.
    dx = max(1.9, (max(cols)-min(cols))*.09)
    dy = max(1.9, (max(rows)-min(rows))*.07)
    if max(cols)-min(cols) < 4.5:
        dx += 1.25
    if max(rows)-min(rows) < 4.5:
        dy += 1.25
    return (
        max(FULL[0],min(cols)-dx), max(FULL[1],min(rows)-dy),
        min(FULL[2],max(cols)+dx), min(FULL[3],max(rows)+dy),
    )


def node_label(code, rooms, as_seen):
    if code in rooms:
        return f"{code}   {rooms[code]['nome']}"
    if code.startswith('EXT'):
        suffix = code.removeprefix('EXT').lstrip('-')
        return f'Área externa  •  {suffix}' if suffix else 'Área externa'
    return as_seen.get(code, code)


def accent_color(hex_value):
    value = hex_value.lstrip('#')
    rgb = [int(value[i:i+2],16) for i in (0,2,4)]
    if max(rgb) > 123:
        fraction = 122 / max(rgb)
        rgb = [round(v*fraction) for v in rgb]
    return '#' + ''.join(f'{v:02x}' for v in rgb)


def route_legend(d, y):
    x = 44
    for offset, label, style in (
        (345, 'Origem', 'O'), (465, 'Destino', 'D'),
        (585, 'Travessia numerada', '1'), (785, 'Sentido do percurso', 'arrow'),
    ):
        X = x+offset
        if style == 'arrow':
            d.line(X-10,y,X+10,y,d.accent,3.8)
            direction(d,X,y,1,0,d.accent,14)
        else:
            solid = style in ('O','D')
            d.disk(X,y,8,d.accent if solid else WHITE,d.accent,1.5)
            d.text(X,y-3,style,8.5,WHITE if solid else d.accent,bold=True,align='center')
        d.text(X+15,y-4,label,11,MUTE)
    d.rect(x+1008,y-6,13,12,'#F8FAFA','#78949A',.8)
    d.text(x+1027,y-4,'Mobiliário',11,MUTE)


def route_sidebar(d, flow, it, rooms, detail):
    x, width = 1182, W-44-1182
    accent = d.accent
    y = 1028
    labels = flow.get('origem'), flow.get('destino')
    for i, (caption, value) in enumerate(zip(('ORIGEM', 'DESTINO'), labels, strict=True)):
        if not value:
            value = node_label(it['sequencia'][0 if i==0 else -1], rooms, {})
        d.text(x,y,caption,12,accent,bold=True)
        y = d.wrap(x,y-25,value,width,17,22,bold=True)-15
    length = f"{flow['comprimento_eixo_m']:.2f}".replace('.', ',')
    metric_type = 'Eixo do processo' if flow['codigo']=='F09' else 'Extensão pelo eixo'
    d.text(x,y,f'{metric_type}  •  {length} m',13,MUTE)
    y -= 30
    d.line(x,y,x+width,y,EDGE)
    y -= 25
    d.text(x,y,'SEQUÊNCIA DO ITINERÁRIO',12,accent,bold=True)
    y -= 25
    seq = it['sequencia']
    steps = it.get('travessias', [])
    remaining = iter(enumerate(steps,start=1))
    next_crossing = next(remaining,None)
    for idx, code in enumerate(seq):
        d.disk(x+8,y+4,3.05,accent)
        y2 = d.wrap(x+23,y,node_label(code,rooms,{}),width-27,13,16,TEXT,bold=idx in (0,len(seq)-1))
        if idx<len(seq)-1:
            d.line(x+8,y-1,x+8,y2-8,EDGE,1.55)
            d.path([[(x+5,y2-5),(x+8,y2-8),(x+11,y2-5)]],MUTE,.8)
            if next_crossing and (next_crossing[1]['de'],next_crossing[1]['para']) == (code,seq[idx+1]):
                number, crossing = next_crossing
                d.text(x+23,y2-1,f"{number:02}   {crossing['codigo']}",10.5,accent,bold=True)
                y2 -= 14
                next_crossing = next(remaining,None)
            elif code.startswith('EXT-') and seq[idx+1].startswith('EXT-'):
                d.text(x+23,y2-1,'Trecho externo',10.5,MUTE)
                y2 -= 14
            y = y2-6
        else:
            y = y2-12
    if flow.get('controle'):
        d.line(x,y,x+width,y,EDGE)
        d.text(x,y-22,'CONTROLE OPERACIONAL',12,accent,bold=True)
        y = d.wrap(x,y-45,flow['controle'],width,13,18)-9
    if detail:
        y = d.wrap(x,y-8,'Recorte ampliado. A origem, o destino e as travessias fora do recorte podem ser localizados na prancha do percurso completo.',width,12,17,MUTE)
    elif flow['codigo']=='F09':
        y = d.wrap(x,y-6,'Traço descontínuo indica o avanço do material pelo processo de barreira.',width,12,17,MUTE)
    elif flow['codigo'] in ('F01','F02','F04','F10','F12','F14','F15','F16','F20','F21','F22','F23'):
        y = d.wrap(x,y-6,'As setas nos dois sentidos identificam o trecho de retorno sobre o mesmo eixo.',width,12,17,MUTE)
    if y < 315:
        raise ValueError(f"Texto do percurso {flow['codigo']} invade o localizador.")


def locator(d, data, bounds):
    x, y, scale = 1194, 116, 3.9
    d.text(x,y+169,'LOCALIZAÇÃO DO RECORTE',11,d.accent,bold=True)
    for a,b,width,height in data['envelopes_com_apoios']:
        d.rect(x+(a+4)*scale,y+(b+4)*scale,width*scale,height*scale,'#E5EDF0','#ABBDC3',.65)
    a,b,c,e = bounds
    d.rect(x+(a+4)*scale,y+(b+4)*scale,(c-a)*scale,(e-b)*scale,None,d.accent,1.65)
    d.wrap(x+183,y+107,'O contorno localiza nesta implantação a área desenhada ao lado.',200,12,17,MUTE)
    d.wrap(x+183,y+49,'Os ambientes do itinerário recebem a cor do setor na planta ampliada.',200,12,17,MUTE)


def route_sheet(data, walls, flow, itinerary, rooms, detail=None):
    code = flow['codigo']
    profile = flow.get('categoria_aula','Fluxo operacional').split(' — ')[-1]
    if detail:
        title, bounds = detail
        name = f'{code}_DETALHE'
        intro = f'{code}  /  {profile}'
    else:
        bounds = route_bounds(flow['pontos'])
        title = flow['nome'].strip()
        title = title[:1].upper() + title[1:]
        name = f'{code}_PERCURSO'
        intro = f'{code}  /  {profile}  /  Percurso completo'
    d = Sheet(name,title,'Atlas de fluxos',intro,accent_color(flow['cor']))
    scale = draw_map(d,data,walls,bounds,WINDOW,flow,itinerary)
    compass_scale(d,44,68,*scale)
    route_legend(d,83)
    route_sidebar(d,flow,itinerary,rooms,detail)
    locator(d,data,bounds)
    return d.save()


def overview_sheet(data, walls, flows):
    d = Sheet('00_VISAO_GERAL','Visão geral e índice de fluxos','Atlas de fluxos',
              'Setores do estudo, famílias de usuários e códigos das pranchas de percurso.','#20556B')
    n, scale = draw_map(d,data,walls,FULL,(44,118,962,900),overview=True)
    compass_scale(d,44,68,n,scale)
    x = 1036
    for i,(label,fill,fg) in enumerate(PALETTES.values()):
        c,r = divmod(i,4)
        X,Y = x+c*300,1002-r*28
        d.rect(X,Y-4,18,14,fill,fg,.65)
        d.text(X+26,Y,label,14,fg,bold=True)
    d.line(x,908,W-44,908,EDGE)
    d.text(x,879,'PRANCHAS POR USO',13,d.accent,bold=True)
    groups = (
        ('Pacientes APS',('F01','F16','F17','F18','F20','F21','F22')),
        ('Cirurgia, acompanhantes e contingência',('F02','F03','F03A','F03B','F08','F12','F15','F19','F23')),
        ('Equipe e manutenção',('F04','F04D','F13','F24')),
        ('CME e materiais',('F05','F06','F09','F10','F11')),
        ('Resíduos',('F07','F14')),
    )
    bycode = {f['codigo']:f for f in flows}
    y = 847
    for label, codes in groups:
        d.text(x,y,label,15,bold=True)
        y -= 24
        for code in codes:
            if code not in bycode:
                continue
            f = bycode[code]
            d.text(x,y,code,12,accent_color(f['cor']),bold=True)
            d.text(x+45,y,f['nome'],13,TEXT)
            y -= 22
        y -= 10
    unknown = set(bycode) - {code for _, codes in groups for code in codes}
    for code in sorted(unknown):
        f = bycode[code]
        d.text(x,y,code,12,accent_color(f['cor']),bold=True)
        y = d.wrap(x+45,y,f['nome'],W-44-x-45,13,17)-5
    d.line(x,y,x+(W-44-x),y,EDGE)
    d.wrap(x,y-20,'Clique no código para abrir o trajeto, as travessias e as condições de operação.',W-44-x,13,18,MUTE)
    return d.save()


def index_sheet(data, walls):
    d = Sheet('01_MAPA_DE_AMBIENTES','Planta geral e identificação dos ambientes','Atlas de fluxos',
              'Os códigos aparecem nas plantas de percurso e na sequência de cada itinerário.','#20556B')
    scale = draw_map(d,data,walls,FULL,(44,118,962,900),overview=True)
    compass_scale(d,44,68,*scale)
    columns = (('UBS','Servico','Circulacao'), ('CC_publico','CC','CME','Tecnico'))
    for col, sectors in enumerate(columns):
        x, y = 1036+col*304, 1006
        for sector in sectors:
            label, fill, fg = PALETTES[sector]
            d.rect(x,y-7,276,23,fill)
            d.text(x+7,y,label,12.5,fg,bold=True)
            y -= 21
            for room in sorted(data['ambientes'],key=lambda room:room['codigo']):
                if room['setor'] != sector:
                    continue
                d.text(x+6,y,room['codigo'],10.2,fg,bold=True)
                y = d.wrap(x+43,y,room['nome'],231,10.5,13.5)-4
            y -= 12
    return d.save()


def building_sheet(data, walls, name, title, intro, bounds, terrain=False):
    d = Sheet(name,title,'Arquitetura',intro,'#20556B')
    window = (44,118,962,900) if terrain else WINDOW
    scale = draw_map(d,data,walls,bounds,window,overview=terrain,terrain=terrain)
    compass_scale(d,44,68,*scale)
    if terrain:
        x = 1036
        for i,(label,fill,fg) in enumerate(PALETTES.values()):
            d.rect(x,995-i*32,22,16,fill,fg,.65)
            d.text(x+32,999-i*32,label,15,fg,bold=True)
        d.wrap(x,725,'Lote hipotético de 45 × 45 m. Os pavilhões têm chegada pela frente, relação com o jardim central e acessos de apoio pelo norte. O embarque assistido fica a leste do bloco cirúrgico.',520,15,24)
        d.wrap(x,580,'Consulte o Mapa de ambientes para o programa identificado e o Atlas de fluxos para os percursos e controles de uso.',520,14,22,MUTE)
    else:
        x, y = 1182, 1010
        d.text(x,y,'PROGRAMA NO RECORTE',14,d.accent,bold=True)
        d.text(W-44,y,'ÁREA LIVRE (m²)',11,MUTE,bold=True,align='right')
        y -= 26
        area = box(*bounds)
        rooms = sorted(data['ambientes'],key=lambda r:(r['setor'],r['codigo']))
        for room in rooms:
            if not area.covers(Polygon(room['poligono']).representative_point()):
                continue
            fg = PALETTES[room['setor']][2]
            d.text(x,y,room['codigo'],11.5,fg,bold=True)
            d.text(W-44,y,f"{room['area_proposta']:.2f}".replace('.',','),11,TEXT,align='right')
            y = d.wrap(x+41,y,room['nome'],W-x-142,12,15)-7
    return d.save()


def combine(paths, dest, title):
    with fitz.open() as doc:
        bookmarks = []
        positions = {}
        for path in paths:
            with fitz.open(path) as source:
                name = source.metadata.get('title') or path.stem
                bookmarks.append([1,name.split(' | ')[0],doc.page_count+1])
                positions[path.stem] = doc.page_count
                doc.insert_pdf(source)
        index = doc[positions['00_VISAO_GERAL']]
        index_words = {word[4]:word[:4] for word in index.get_text('words')}
        for name, page in positions.items():
            if name.endswith('_PERCURSO'):
                code = name.split('_')[0]
                index.insert_link({'kind':fitz.LINK_GOTO,'from':fitz.Rect(index_words[code]),'page':page})
        doc.set_toc(bookmarks)
        doc.set_metadata({'title':title,'subject':'Estudo preliminar acadêmico UBS + cirurgia ambulatorial'})
        doc.save(dest,garbage=4,deflate=True)


def main():
    font_setup()
    OUT.mkdir(exist_ok=True)
    revised = HERE/'dados.json'
    data = read(revised if revised.exists() else BASE/'dados.json')
    flows = sorted(read(HERE/'fluxos.json'),key=lambda row:row['codigo'])
    itineraries = {row['codigo']:row for row in read(HERE/'itinerarios.json')}
    rooms = {room['codigo']:room for room in data['ambientes']}
    walls = geometry(data)
    if set(itineraries) != {row['codigo'] for row in flows}:
        raise ValueError('Os códigos dos fluxos e itinerários precisam corresponder.')
    atlas = [overview_sheet(data,walls,flows),index_sheet(data,walls)]
    for flow in flows:
        code = flow['codigo']
        it = itineraries[code]
        atlas.append(route_sheet(data,walls,flow,it,rooms))
        if code in DETAILS:
            atlas.append(route_sheet(data,walls,flow,it,rooms,DETAILS[code]))
    atlas.append(HERE/'MAPA_CONFLITOS_V08.pdf')
    combine(atlas,OUT/'ATLAS_FLUXOS_V08.pdf','Atlas de fluxos V08')
    building = [
        building_sheet(data,walls,'ARQ_01_IMPLANTACAO','Implantação e acessos',
                       'Pavilhões de atenção primária, cirurgia ambulatorial e apoios.',
                       (-6,-8,41,39),terrain=True),
        building_sheet(data,walls,'ARQ_02_APS','Atenção primária',
                       'Planta de layout e quadro de ambientes APS.',
                       (-3.2,-.65,13.98,29.8)),
        building_sheet(data,walls,'ARQ_03_CIRURGIA_CME','Bloco cirúrgico, CME e serviços',
                       'Planta de layout e quadro de ambientes do bloco e apoios.',
                       (15.8,-.65,39.7,35.8)),
    ]
    legacy = sorted((BASE/'pranchas').glob('*.pdf'))
    building += [p for p in legacy if p.name.startswith('07_')]
    prefix = ('11_','12_','13_')
    installations = {p.name:p for p in legacy if p.name.startswith(prefix)}
    installations.update({
        p.name:p for p in (HERE/'base_instalacoes').glob('*.pdf') if p.name.startswith(prefix)
    })
    detalhe_gases = HERE/'base_instalacoes'/'12B_GASES_DETALHE.pdf'
    if detalhe_gases.exists():
        installations[detalhe_gases.name] = detalhe_gases
    ordem_instalacoes = sorted(installations, key=lambda nome: nome.replace('12B_', '12_zz_'))
    combine(building+atlas+[installations[nome] for nome in ordem_instalacoes],
            OUT/'CADERNO_PRANCHAS_V08.pdf','Caderno de pranchas V08')


if __name__ == '__main__':
    main()
