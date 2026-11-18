"""Leitura e gravação com a SDK nativa do SketchUp 2017, sem captura de tela."""
import ctypes as c
import json
import math
import os
import sys
from pathlib import Path

project_cwd = Path.cwd()
sdk_dir = Path(os.environ['ProgramFiles'])/'SketchUp'/'SketchUp 2017'
search_dir = os.add_dll_directory(str(sdk_dir))
api = c.CDLL(str(sdk_dir/'SketchUpAPI.dll'))
Ref = c.c_void_p
Size = c.c_size_t
Point = c.c_double * 3
Color = c.c_ubyte * 4
ptr = c.byref
api.SUInitialize()
os.chdir(project_cwd)
for n in ['SUGroupToEntity','SUGroupToDrawingElement','SUFaceToDrawingElement']:
    getattr(api,n).restype = Ref


def call(name,*args):
    rc = getattr(api,name)(*args)
    if rc: raise RuntimeError((name,rc))


def result(name,*args):
    obj = Ref()
    call(name,*args,ptr(obj))
    return obj


def elements(entities,kind):
    count = Size()
    call('SUEntitiesGetNum'+kind,entities,ptr(count))
    if not count.value: return []
    array = (Ref*count.value)()
    call('SUEntitiesGet'+kind,entities,count,array,ptr(count))
    return [Ref(x) for x in array]


def name_of(g):
    st = result('SUStringCreate')
    call('SUGroupGetName',g,ptr(st))
    n = Size()
    call('SUStringGetUTF8Length',st,ptr(n))
    b = c.create_string_buffer(n.value+1)
    call('SUStringGetUTF8',st,Size(len(b)),b,ptr(n))
    call('SUStringRelease',ptr(st))
    return b.value.decode('utf8')


def read(path):
    m=Ref()
    call('SUModelCreateFromFile',ptr(m),os.fsencode(path))
    return m


def hierarchy(e,depth=0):
    for g in elements(e,'Groups'):
        sub=result('SUGroupGetEntities',g)
        ch=elements(sub,'Groups')
        print(depth,name_of(g),len(ch), [name_of(q) for q in ch[:2]])
        if depth<1: hierarchy(sub,depth+1)


if __name__=='__main__' and sys.argv[1]=='inspect':
    m=read(sys.argv[2])
    hierarchy(result('SUModelGetEntities',m))

INCH=1/0.0254


class Modelo:
    def __init__(self):
        self.model=result('SUModelCreate')
        self.root=result('SUModelGetEntities',self.model)
        self.materials={}

    def material(self,rgb):
        if rgb not in self.materials:
            m=result('SUMaterialCreate')
            call('SUMaterialSetName',m,('V05 '+rgb).encode())
            color=Color(*bytes.fromhex(rgb),255)
            call('SUMaterialSetColor',m,ptr(color))
            call('SUModelAddMaterials',self.model,Size(1),ptr(m))
            self.materials[rgb]=m
        return self.materials[rgb]

    def group(self,parent,name):
        g=result('SUGroupCreate')
        call('SUGroupSetName',g,name.encode())
        call('SUEntitiesAddGroup',parent,g)
        return result('SUGroupGetEntities',g)

    def face(self,parent,verts,rgb):
        arr=(Point*len(verts))(*(Point((x+5)*INCH,(y+7)*INCH,z*INCH) for x,y,z in verts))
        f=Ref()
        call('SUFaceCreateSimple',ptr(f),arr,Size(len(arr)))
        mat=self.material(rgb)
        call('SUFaceSetFrontMaterial',f,mat)
        call('SUFaceSetBackMaterial',f,mat)
        call('SUEntitiesAddFaces',parent,Size(1),ptr(f))

    def box(self,par,x,y,z,w,h,height,rgb):
        bottom=[(x,y,z),(x+w,y,z),(x+w,y+h,z),(x,y+h,z)]
        top=[(a,b,z+height) for a,b,_ in bottom]
        self.face(par,top,rgb)
        self.face(par,bottom[::-1],rgb)
        for i in range(4):
            j=(i+1)%4
            self.face(par,[bottom[i],bottom[j],top[j],top[i]],rgb)

    def floor(self,d):
        parent=self.group(self.root,'V05 | Ambientes e pisos')
        colors={'UBS':'CDE4E5','CME':'B9D4AF','Tecnico':'B9C3C3'}
        for r in d['ambientes']:
            g=self.group(parent,r['codigo']+' | '+r['nome'])
            self.face(g,[(x,y,.009) for x,y in r['poligono']],colors.get(r['setor'],'D9D2E6'))
        p=self.group(self.root,'Implantação e jardim contemplativo')
        self.box(p,-5,-7,-.15,45,45,.1,'DDE7CC')
        self.box(p,14.0,.4,-.045,1.7,28.0,.04,'83AB77')
        self.box(p,34.8,4.7,-.045,4.8,3.0,.04,'BAC2C1')

    def furniture(self,d):
        par=self.group(self.root,'Mobiliário e equipamentos em escala')
        for e in d['equipamentos_geometria']:
            t=e['tipo']
            if t in ['turn','subspace']:continue
            g=self.group(par,e['codigo']+' | '+e['nome'])
            x,y,w,h,z=[e[k] for k in ('x','y','w','h','altura')]
            if t=='chair':
                self.box(g,x,y,.04,w,h,.36,'6E8B94')
                self.box(g,x,y,.40,w,h,.07,'739AA5')
                look=e.get('olhar','-Y')
                self.box(g,x+(w-.055 if look=='-X' else 0),y+(h-.055 if look=='-Y' else 0),.47,.055 if 'X' in look else w,h if 'X' in look else .055,.37,'557E8A')
            elif t=='bed':
                self.box(g,x+.07,y+.07,.04,w-.14,h-.14,z*.62,'637B83')
                self.box(g,x,y,z*.62+.04,w,h,z*.38,'A3C7CD')
                self.box(g,x+.035,y+h-.35,z+.04,w-.07,.31,.06,'DFEEEF')
            else:
                self.box(g,x,y,2.55 if t=='focus' else .018,w,h,max(.025,z),'BCD3D4' if t in ['sink','toilet'] else 'D6C5A7')

    def build(self,d):
        self.floor(d)
        p=self.group(self.root,'Paredes V05 | vãos e vergas')
        for i,e in enumerate(d['paredes_blocos']):
            self.box(p,e['x'],e['y'],e.get('z',0),e['w'],e['h'],e['altura'],'E6E2DB')
        p=self.group(self.root,'Esquadrias V05')
        for e in d['portas']:
            typ=e['tipo']; w=e['vao_livre'];x=e['x'];y=e['y'];s=e['lado']
            if typ=='open':continue
            g=self.group(p,e['codigo']+' | '+e['de']+' / '+e['para'])
            if typ=='passbox':
                self.box(g,x-.18,y-w/2,.78,.36,w,.82,'839D9D')
                continue
            vertical=e['eixo']=='v'
            if typ=='slide':
                # Folha recolhida junto à parede para leitura do vão livre.
                self.box(g,x+.11 if vertical else x+w/2,y+w/2 if vertical else y+.11,0,.045 if vertical else w,w if vertical else .045,2.08,'CDB89A')
            else:
                for j in range(2 if typ=='double' else 1):
                    span=w/2 if typ=='double' else w
                    if vertical: self.box(g,x+min(0,s*span),y-w/2+j*w,0,span,.042,2.08,'CDB89A')
                    else:self.box(g,x-w/2+j*w,y+min(0,s*span),0,.042,span,2.08,'CDB89A')
        for e in d['janelas']:
            vert=e['eixo']=='v';w=e['largura']
            g=self.group(p,e['codigo'])
            self.box(g,e['x']-(.02 if vert else w/2),e['y']-(w/2 if vert else .02),e['peitoril'],.04 if vert else w,w if vert else .04,e['verga']-e['peitoril'],'C0DEE3')
        self.furniture(d)
        # A representação de fluxo em planta pode ser ocultada como um grupo.
        gp=self.group(self.root,'Fluxos V05 | eixos funcionais')
        for f in d['fluxos_geometria']:
            g=self.group(gp,f['codigo']+' | '+f['nome'])
            for (ax,ay),(bx,by) in zip(f['pontos'],f['pontos'][1:]):
                length=math.hypot(bx-ax,by-ay)
                if length<.001:continue
                dx=.028*(by-ay)/length;dy=-.028*(bx-ax)/length
                self.face(g,[(ax+dx,ay+dy,.023),(bx+dx,by+dy,.023),(bx-dx,by-dy,.023),(ax-dx,ay-dy,.023)],f['cor'].strip('#'))
        gp=self.group(self.root,'Infraestrutura | reservas do estudo')
        for e in d['infra_pontos']:
            g=self.group(gp,e['ambiente']+' | '+e['simbolo']+' | '+e['descricao'])
            self.box(g,e['x']-.065,e['y']-.065,.91,.13,.13,.10,'E3B05C')
        cam=result('SUModelGetCamera',self.model)
        eye=Point(22*INCH,21.5*INCH,84*INCH); target=Point(22*INCH,21.5*INCH,0);up=Point(0,1,0)
        call('SUCameraSetOrientation',cam,ptr(eye),ptr(target),ptr(up))
        call('SUCameraSetPerspective',cam,False)
        call('SUCameraSetOrthographicFrustumHeight',cam,c.c_double(46*INCH))

    def save(self,out):
        import tempfile,shutil
        with tempfile.TemporaryDirectory() as t:
            path=Path(t)/'V05.skp'
            call('SUModelSaveToFile',self.model,os.fsencode(path))
            call('SUModelRelease',ptr(self.model))
            reopened=read(str(path))
            groups=elements(result('SUModelGetEntities',reopened),'Groups')
            report=[name_of(g) for g in groups]
            assert len(groups)>=6
            call('SUModelRelease',ptr(reopened))
            shutil.copy2(path,out)
            return report


if __name__=='__main__' and sys.argv[1]=='build':
    d=json.loads(Path(sys.argv[2]).read_text(encoding='utf8'))
    m=Modelo()
    m.build(d)
    print(json.dumps(m.save(sys.argv[3]),ensure_ascii=False))


