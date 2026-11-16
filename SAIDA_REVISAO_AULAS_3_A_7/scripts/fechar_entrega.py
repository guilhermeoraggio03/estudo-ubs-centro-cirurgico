from pathlib import Path
import json,hashlib,zipfile,csv
from xml.sax.saxutils import escape
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4,landscape
import openpyxl,fitz
O=Path(__file__).resolve().parents[1]
old=O.parent/'SAIDA_3D_FINAL_2026-11-16/modelo/UNIDADE_SAUDE_HA1_3D_FINAL_2017.skp'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(old)=='8d812d9d1a415d107069a126a64533645087b38c587d274d312a2cc6dabfd58d'
r=json.loads((O/'VALIDACAO_REABERTURA_V03.json').read_text(encoding='utf-8'))
model=O/'modelo/UNIDADE_SAUDE_HA1_REVISAO_V03_2017.skp'
assert r['reaberto'] and r['rotas_legendas_revisadas'] and model.stat().st_size==r['bytes']
checks=[]
for p in O.glob('*.xlsx'):
 w=openpyxl.load_workbook(p,data_only=True)
 errors=[(s.title,c.coordinate) for s in w for row in s for c in row if c.data_type=='e']
 assert not errors
 checks.append(dict(arquivo=p.name,abas=w.sheetnames,erros=errors))
summary='''# Revisão V03 — aulas 3 a 7

Modelo revisado executado e reaberto no SketchUp2017 17.2.2555. Preservados46 ambientes,118 equipamentos/reservas,56 portas,19 janelas,84 pontos de infraestrutura e o quadro de áreas; agora17 cenas. A V02 foi preservada por SHA256.

Melhorias físicas: superfície conceitual de cortina retrátil entre as duas posições de RPA; quatro marcadores de sinalização com texto3D para orientação dos acessos; rotas aéreas conceituais e identificação da reserva de quadros/manutenção em C14, isoladas em camada e cena próprias. Sinalização não é mecanismo de bloqueio ou controle eletrônico de acesso. A cortina não inclui detalhamento de trilho, suportes, material ou higienização, e sua operação deve preservar observação e acesso ao paciente.

Aulas3–4: revisão de humanização, expansão, flexibilidade, adjacências, sete famílias de fluxos e barreiras. Fontes e ressalvas em REVISAO_AULAS_3_4.md. Não se adicionou programa hospitalar ao núcleo de atenção primária.

Aulas5–6: planilha de geometria/compacidade,15 eixos de fluxo, demanda e custo de ciclo de vida com entradas pendentes. Circulação208,80m²/945,40m²=22,09%; no CC28%. O cenário de CC menos alongado economizaria apenas2,04m de perímetro do conjunto(1,12%), sem prova de equivalência funcional. Mantida a geometria atual; não se converteram percentuais de fachada em economia financeira. Ver REVISAO_AULAS_5_6.md e ANALISE_CUSTOS_E_PERCURSOS.xlsx.

Aula7: inventário118 equipamentos e49 marcadores elétricos, relações por ambiente a validar. W/VA/FP, simultaneidade, classificação clínica, classe de energia e dados de fabricante continuam pendentes. Nenhuma bitola, proteção, potência ou autonomia final foi atribuída. Ver REVISAO_AULA_7.md e INVENTARIO_ELETRICO_PRELIMINAR.xlsx.

Equipe: Terra — arquitetura/aulas3–4; Sol — custos/geometria/aulas5–6; Terra — circuitos/aula7. Integração, execução nativa, correção de legendas e inspeção visual pelo agente principal.

Verificação: reabertura nativa, contagens e atributos de áreas preservados; capturas reais da RPA e da cena técnica inspecionadas. Planilhas abertas e sem células de erro. O teste dos atributos de áreas não constitui nova medição de cada face: a revisão não alterou os pisos. Perspectivas sem escala mensurável. As capturas incluem a interface e não são renderizações fabricadas.

Uso: abrir modelo/UNIDADE_SAUDE_HA1_REVISAO_V03_2017.skp. Para reproduzir, melhorias_v03.rb gera a cópia a partir daV02 e legendas_v03.rb simplifica as anotações no modelo ativo. Scripts dependem da pasta do projeto; o SKP abre sem executá-los. As plantas2D e quadro de áreas daV02 continuam sendo a base espacial, com esta revisão complementar de privacidade e reservas.

Limites: estudo preliminar. Perfil assistencial, validação daCME, retaguarda, acessibilidade integral, operação daRPA/cortina, estrutura, HVAC, gases, incêndio e elétrica executiva dependem de dados e profissionais habilitados. Rotas de forro são reservas, sem verificação de interferências com redes ainda não projetadas. Custos, frequências e velocidades reais não foram inventados. Terreno45x45m e norte continuam hipotéticos.
'''
(O/'LEIA-ME_RESULTADO_V03.md').write_text(summary,encoding='utf-8')
# Caderno de síntese e evidências; análises completas nos três memoriais editáveis.
c=canvas.Canvas(str(O/'REVISAO_E_MELHORIAS_V03.pdf'),pagesize=A4)
W,H=A4;c.setFont('Helvetica-Bold',16);c.drawString(36,H-45,'REVISAO V03 | AULAS 3 A 7')
import textwrap
y=H-75
for paragraph in summary.split('\n\n')[1:]:
 for line in textwrap.wrap(paragraph,102):
  if y<45:c.showPage();c.setFont('Helvetica',9);y=H-45
  c.setFont('Helvetica',9);c.drawString(36,y,line);y-=13
 y-=10
for filename,title in [('RPA_PRIVACIDADE_V03.png','RPA | privacidade retratil conceitual'),('INFRA_CONCEITUAL_V03.png','Infraestrutura | reservas no forro e C14')]:
 c.showPage();c.setPageSize(landscape(A4));w,h=landscape(A4)
 c.setFont('Helvetica-Bold',14);c.drawString(25,h-35,title)
 p=O/'capturas'/filename;im=Image.open(p);im.verify()
 c.drawImage(str(p),25,65,width=w-50,height=h-120,preserveAspectRatio=True,anchor='c')
 c.setFont('Helvetica',8);c.drawString(25,30,'Captura real do modelo reaberto | Estudo preliminar | Sem escala mensuravel')
c.save()
doc=fitz.open(O/'REVISAO_E_MELHORIAS_V03.pdf');assert len(doc)>=3
for pg in doc:assert len(pg.get_text())>30;pg.get_pixmap(matrix=fitz.Matrix(.2,.2))
audit=dict(reabertura=r,sha256_skp=sha(model),v02_preservada_sha256=sha(old),planilhas=checks,pdf_paginas=len(doc),capturas_inspecionadas=2)
(O/'VERIFICACAO_ENTREGA_V03.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
files=sorted(p for p in O.rglob('*') if p.is_file() and not any(s in p.parts for s in ['node_modules','__pycache__']) and p.suffix not in ['.zip','.skb','.ndjson'] and p.name!='MANIFESTO.csv')
with (O/'MANIFESTO.csv').open('w',newline='',encoding='utf-8-sig') as f:
 wr=csv.writer(f);wr.writerow(['arquivo','bytes','sha256'])
 for p in files:wr.writerow([p.relative_to(O).as_posix(),p.stat().st_size,sha(p)])
with zipfile.ZipFile(O/'ENTREGA_REVISAO_AULAS_3_A_7.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in files+[O/'MANIFESTO.csv']:z.write(p,p.relative_to(O))
with zipfile.ZipFile(O/'ENTREGA_REVISAO_AULAS_3_A_7.zip') as z:assert z.testzip() is None
print(json.dumps(dict(arquivo_skp_bytes=model.stat().st_size,cenas=len(r['cenas']),pdf_paginas=len(doc),arquivos=len(files)+1,zip_bytes=(O/'ENTREGA_REVISAO_AULAS_3_A_7.zip').stat().st_size),ensure_ascii=True))
