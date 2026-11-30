from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3,landscape
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import fitz
r=Path(__file__).resolve().parent.parent; v=r/'vistas_3d'; pdfmetrics.registerFont(TTFont('Arial','C:/Windows/Fonts/arial.ttf'))
labels={8:'Exterior geral',9:'Fachadas e acessos',10:'Serviço, CME e áreas técnicas',11:'Interior sem cobertura',12:'Cirurgia, RPA e CME',13:'Cirurgia — corte a 1,10 m',14:'RPA — corte a 1,10 m',15:'CME — corte a 1,10 m'}
files={i:list(v.glob(f'{i:02}_*.png')) for i in labels}
missing=[i for i,x in files.items() if len(x)!=1]
if missing: raise SystemExit('Aguardando uma imagem por cena: '+str(missing))
out=r/'PRANCHAS_3D.pdf';W,H=landscape(A3); c=canvas.Canvas(str(out),pagesize=(W,H));c.setTitle('Estudo preliminar — vistas 3D')
for page,pair in enumerate(((8,9),(10,11),(12,13),(14,15)),1):
 c.setFont('Arial',16);c.drawString(35,H-39,'ESTUDO PRELIMINAR | VISTAS 3D')
 c.setFont('Arial',9);c.drawRightString(W-35,H-38,f'{page:02} / 04')
 c.setStrokeColorRGB(.75,.8,.82);c.line(35,H-50,W-35,H-50)
 gap=18;x0=35; width=(W-70-gap)/2; bottom=96; maxh=H-180
 for k,i in enumerate(pair):
  x=x0+k*(width+gap);c.setFont('Arial',11);c.drawString(x,H-70,f'{i:02}  {labels[i]}'); img=ImageReader(str(files[i][0]));iw,ih=img.getSize(); scale=min(width/iw,maxh/ih); ww,hh=iw*scale,ih*scale;c.drawImage(img,x+(width-ww)/2,bottom+(maxh-hh)/2,width=ww,height=hh,mask='auto')
 c.setFont('Arial',8);c.drawString(35,72,'Capturas reais da janela SketchUp 2017, recortadas. Perspectivas sem escala mensurável.')
 c.drawString(35,58,'Cortes 13, 14 e 15: plano a 1,10 m. Terreno e orientação norte são hipóteses de estudo.')
 c.setFillColorRGB(.3,.35,.38);c.drawString(35,37,'ESTUDO PRELIMINAR • Sem projeto executivo, licenciamento ou comprovação de conformidade.')
 c.showPage()
c.save();doc=fitz.open(out);assert len(doc)==4
print('PDF criado; páginas:',len(doc),'imagens por página:',[len(p.get_images()) for p in doc])
