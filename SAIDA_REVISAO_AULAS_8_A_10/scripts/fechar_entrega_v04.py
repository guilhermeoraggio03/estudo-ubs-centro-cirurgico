"""Fechamento somente após sinal final do coordenador: python ... --final.
Não altera modelo, geometria ou pranchas 2D. Lê contagens do modelo reaberto.
"""
from pathlib import Path
import argparse, json, hashlib, zipfile, subprocess, csv
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader
from PIL import Image
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
FONT='Helvetica'
def wrap(c,text,x,y,width,size=11,leading=17):
    words=text.split(); line=''
    for word in words:
        candidate=(line+' '+word).strip()
        if c.stringWidth(candidate,FONT,size)>width and line:
            c.drawString(x,y,line);y-=leading;line=word
        else:line=candidate
    if line:c.drawString(x,y,line);y-=leading
    return y

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--final',action='store_true');args=ap.parse_args()
    if not args.final:raise SystemExit('Aguardando sinal final. Não foram gerados PDF ou ZIP.')
    validation_path=ROOT/'VALIDACAO_REABERTURA_V04.json'
    v=json.loads(validation_path.read_text(encoding='utf-8-sig'))
    if v.get('reaberto') is not True:raise ValueError('Modelo não confirmado como reaberto')
    if v.get('contagens',{}).get('Ambiente')!=46:raise ValueError('Número de ambientes inesperado')
    if abs(v.get('soma_poligonos',0)-871.22)>0.02:raise ValueError('Soma de áreas divergente')
    postos=json.loads((ROOT/'postos_consulta.json').read_text(encoding='utf-8-sig'))
    approved=[x for x in postos['consultorios'] if x.get('aprovado_geometria')]
    novos=23+len(approved);legados=v['equipamentos_legados_ativos'];retirados=v['assentos_retirados'];total=legados+novos
    if v.get('contagens',{}).get('MobiliarioV04')!=novos:raise ValueError('Contagem de novos móveis diverge dos postos aprovados')
    if not v.get('alinhamento_U16_final'):raise ValueError('Alinhamento final U16 não confirmado')
    if len(v.get('cenas',[]))!=26:raise ValueError('Esperadas 26 cenas')
    if v.get('equipamentos_legados_ativos')!=113 or v.get('assentos_retirados')!=5:raise ValueError('Esperados 113 legados ativos e 5 retirados')
    if v.get('assentos_espera_APS_ativos')!=3 or v.get('assentos_espera_CC_ativos')!=8:raise ValueError('Capacidades de espera divergentes')
    if not v.get('acabamento_opaco_frente_verso'):raise ValueError('Acabamento opaco não confirmado')
    captures=[]
    for n in range(1,10):
        matches=list((ROOT/'capturas').glob(f'{n:02d}_*.png'))
        if len(matches)!=1:raise ValueError(f'Esperada uma captura real {n:02d}; encontradas {len(matches)}')
        with Image.open(matches[0]) as im:im.verify()
        captures.append(matches[0])
    geo=json.loads((ROOT/'programa_geometria_v04.json').read_text(encoding='utf-8-sig'))
    active=geo['equipamentos_geometria']; removed=geo['equipamentos_retirados']
    if len(active)!=total or len(removed)!=retirados:raise ValueError('Contagens JSON divergem do modelo reaberto e dos postos aprovados')
    if not str(next(a for a in geo['ambientes'] if a['codigo']=='U01')['capacidade']).startswith('3 '):raise ValueError('U01 sem capacidade corrigida no JSON')
    with (ROOT/'RESUMO_PROGRAMA_V04.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        writer=csv.writer(stream,delimiter=';');writer.writerow(['Código','Ambiente','Setor','Área polígono m²','Capacidade declarada','Equipamentos ativos','Equipamentos retirados arquivados','Utilidades','Fonte','Estado'])
        for a in geo['ambientes']:writer.writerow([a['codigo'],a['nome'],a['setor'],a['area_proposta'],a.get('capacidade',''),sum(x.get('ambiente')==a['codigo'] for x in active),sum(x.get('ambiente')==a['codigo'] for x in removed),a.get('utilidades',''),a.get('fonte',''),'Estudo preliminar; validação técnica pendente'])
    for name in ['pranchas/CADERNO_PRANCHAS.pdf','CRITERIOS_CIRCUITOS_E_DADOS_PENDENTES.xlsx','REVISAO_AULA_10.md','REVISAO_AULAS_8_9.md']:
        if not (ROOT/name).is_file():raise FileNotFoundError(name)
    # Marca obrigatória antes da criação; nenhum PDF é criado sem o sinal --final.
    marker=Path.home()/'.codex/plugins/cache/openai-primary-runtime/pdf/26.1112.11011/skills/pdf/container_tools/mark_artifact_operation_started.mjs'
    subprocess.run(['node',str(marker),'--operation-kind','create','--expected-output-count','1','--output-format','pdf'],check=True)
    pdf=ROOT/'MEMORIAL_E_VISTAS_3D_V04.pdf'; W,H=landscape(A3); c=canvas.Canvas(str(pdf),pagesize=(W,H));c.setTitle('Estudo preliminar V04 — memorial e vistas 3D')
    c.setFont(FONT,21);c.drawString(42,H-55,'Estudo preliminar V04 — memorial e vistas 3D')
    c.setFont(FONT,11); y=H-90
    paragraphs=[
      'Revisão didática das aulas 8 a 10: elétrica em saúde, IT médico e pré-dimensionamento de condutores. Estudo revisável; não comprova conformidade e não autoriza construção.',
      'Modelo-base preservado, com acréscimos e correções documentados. A validação abaixo vem do arquivo de reabertura do modelo salvo, e não da contagem de objetos de uma imagem.',
      f"Ambientes medidos: {v['contagens']['Ambiente']}. Soma dos polígonos de ambientes: {v['soma_poligonos']:.2f} m² (não equivale à área construída global).",
      f'Cadastro legado: {legados+retirados} equipamentos, sendo {legados} ativos e {retirados} assentos retirados arquivados. Mobiliário novo: {novos} objetos, incluindo cadeiras profissionais dos postos aprovados. Total em uso: {total} objetos; retirados separados: {retirados}; cadastro agregado: {total+retirados}. Os 16 assentos de espera legados são subconjunto do cadastro, não itens adicionais.',
      'Espera APS: 3 assentos junto à parede oeste olhando +X; balcão compacto 0,65 x 0,80 m na coordenada local (4,70;4,20). Espera cirúrgica: 8 assentos reorganizados (5 a oeste e 3 a norte). Corrigidas as orientações em U16 e o alinhamento em C04. Conferir os nove registros visuais e as 26 cenas no modelo.',
      'Postos profissionais: U05/U06/U09 tiveram mesas e posições de pacientes deslocadas +0,60 m em Y; U14, +0,30 m; U12 recebe posição profissional lateral voltada a -X, sem mover os existentes. Os testes geométricos identificam colisões, mas o uso também depende da posição de atendimento, frente da cadeira, relação com mesa e pacientes, acesso à maca e portas. Ergonomia e acessibilidade permanecem em validação.',
      'C01 e C02 receberam posições profissionais adicionais conforme o registro de testes. Em U16, o alinhamento final da cadeira M02 é mesa.x +0,50 m e mesa.y + comprimento +0,20 m, com frente -Y; mesa preservada. A coordenação inspecionou no modelo 3D as esperas, postos, orientação das cadeiras, recepção e acabamento opaco; essa inspeção não constitui aprovação técnica.',
      'Recepção compacta reposicionada; materiais opacos corrigidos. Conferir layout, áreas de manobra, circulação, alcances, atendimento e operação com equipe responsável antes de consolidar. As imagens documentam o modelo; não são ensaios de acessibilidade.',
      'Elétrica: normal e segurança são suprimentos; IT médico é esquema de isolação/supervisão. Grupo clínico, classe de energia, autonomia, demanda e seleção dos equipamentos continuam sujeitos a validação clínica e elétrica.',
      'A planilha é de pré-dimensionamento: faltam placas e potências reais, tensões, circuitos consolidados, rotas/comprimentos, método de instalação, agrupamento, temperatura, queda de tensão e curto-circuito/proteções. Não foram inventadas bitolas ou disjuntores. Os exemplos residenciais da Aula 10 não dimensionam esta unidade.',
      'Manutenção: estudar quadros e eletrocalhas acessíveis pelo apoio/circulação técnica, identificação funcional, tampas removíveis, derivações compatibilizadas e rota de substituição. Dimensões, segregações e detalhes executivos dependem do projeto coordenado.',
      'CME: a visualização de mobiliário e reservas não demonstra despacho de material esterilizado segregado nem valida fluxo operacional. Confirmar retirada/entrega, acondicionamento, cruzamentos e rotina com o responsável do processamento. Elétrica: os volumes separados em C14 são reservas gráficas para normal, segurança e IT, com acesso e compatibilização pendentes; separação visual não comprova segregação executiva ou conformidade.',
      'Fontes: REVISAO_AULAS_8_9.md, REVISAO_AULA_10.md, inventário elétrico preliminar, programa geométrico V04 e VALIDACAO_REABERTURA_V04.json. Material fornecido e referências didáticas, sem certificação de vigência normativa.',
      'Contagens do arquivo reaberto: '+json.dumps(v['contagens'],ensure_ascii=False)+'.',
    ]
    c.setFont(FONT,10)
    for p in paragraphs:y=wrap(c,p,42,y,W-84,size=10,leading=14)-9
    if y<45:raise ValueError('Memorial excedeu página: ajustar redação antes de entregar')
    c.setFont(FONT,9);c.drawString(42,27,'Memorial | Estudo preliminar — verificar com responsáveis técnicos');c.showPage()
    for i,img in enumerate(captures,1):
        c.setFont(FONT,16);c.drawString(36,H-38,f'V04 | {img.stem.replace("_"," ")}')
        c.drawImage(ImageReader(str(img)),36,55,width=W-72,height=H-115,preserveAspectRatio=True,anchor='c',mask='auto')
        c.setFont(FONT,9);c.drawString(36,25,f'Captura real do modelo | {i}/9 | Estudo preliminar; verificar projeto e operação');c.showPage()
    c.save()
    if len(PdfReader(str(pdf)).pages)!=10:raise ValueError('PDF 3D deve conter memorial + nove vistas')
    checks={'pdfs':{},'pngs':{},'xlsx':{},'fonte_modelo_reaberto':str(validation_path.name),'observacao':'Verificação estrutural automatizada; revisão visual separada obrigatória.'}
    for f in [pdf,*sorted((ROOT/'pranchas').glob('*.pdf'))]:checks['pdfs'][str(f.relative_to(ROOT))]=len(PdfReader(str(f)).pages)
    for f in sorted((ROOT/'capturas').glob('*.png'))+sorted((ROOT/'pranchas').glob('*.png')):
        with Image.open(f) as im:im.load();checks['pngs'][str(f.relative_to(ROOT))]=list(im.size)
    for f in ROOT.glob('*.xlsx'):
        with zipfile.ZipFile(f) as z:
            if z.testzip():raise ValueError('XLSX corrompido')
            errs=[]
            for name in z.namelist():
                if name.startswith('xl/worksheets/') and name.endswith('.xml'):
                    for cell in ET.fromstring(z.read(name)).iter('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}c'):
                        if cell.attrib.get('t')=='e':errs.append(cell.attrib.get('r'))
            if errs:raise ValueError(f'Erros XLSX: {errs}')
            checks['xlsx'][f.name]='Pacote XML íntegro; nenhum valor de erro; fórmulas verificadas pelo gerador Artifact.'
    (ROOT/'VERIFICACAO_PACOTE_V04.json').write_text(json.dumps(checks,indent=2,ensure_ascii=False),encoding='utf-8')
    readme='''# Entrega V04 — estudo preliminar revisável

Comece por MEMORIAL_E_VISTAS_3D_V04.pdf (memorial e nove capturas reais, incluindo dois detalhes das esperas) e pranchas/CADERNO_PRANCHAS.pdf (desenhos 2D).
O modelo editável salvo está em modelo/. A validação de reabertura e suas contagens constam de VALIDACAO_REABERTURA_V04.json.

As revisões das aulas e a planilha CRITERIOS_CIRCUITOS_E_DADOS_PENDENTES.xlsx registram decisões e faltas de dados. As linhas candidatas não são circuitos fechados; campos vazios não são zero. Não há seleção final de potência, condutor, proteção, UPS ou transformador.

CADASTRO_DINAMICO

A coordenação inspecionou no 3D as esperas, postos profissionais, recepção, orientação das cadeiras e acabamento opaco, e reabriu o modelo final salvo. O alinhamento final de U16-M02 foi confirmado sem deslocar a mesa. Os testes geométricos dos postos estão em postos_consulta.json. Não substituem revisão funcional com usuários nem verificação normativa.

RESUMO_PROGRAMA_V04.csv é um quadro legível em planilha, com 46 ambientes, capacidades declaradas, áreas e contagens de equipamentos ativos/retirados por ambiente; foi extraído diretamente do JSON V04 final. Não recalcula quantitativos de instalações. O balcão U01 foi reposicionado e compactado; os assentos e cadeiras orientados conforme o layout documentado.

Este pacote não comprova conformidade normativa, acessibilidade, dimensionamento clínico ou projeto executivo. Requer validação dos responsáveis e compatibilização das instalações. Os procedimentos de verificação automatizada estão em VERIFICACAO_PACOTE_V04.json; não equivalem a revisão visual ou ensaio no Excel nativo.

O ZIP exclui dependências node_modules, backups, prévias intermediárias, logs de inspeção e temporários. Scripts são incluídos para rastreabilidade; não executar alterações no modelo sem revisão.
'''
    readme=readme.replace('CADASTRO_DINAMICO',f'Cadastro legado: {legados+retirados} objetos, {legados} ativos e {retirados} retirados arquivados. Novos móveis: {novos}; total ativo: {total}; cadastro agregado: {total+retirados}. Os 16 assentos de espera legados são subconjunto do cadastro: 11 ativos e 5 retirados. Espera APS: {v["assentos_espera_APS_ativos"]} ativos; espera cirúrgica: {v["assentos_espera_CC_ativos"]} ativos. A soma dos polígonos dos 46 ambientes é 871,22 m², distinta da área construída global. Modelo com {len(v["cenas"])} cenas.')
    (ROOT/'LEIA-ME_ENTREGA_V04.md').write_text(readme,encoding='utf-8')
    archive=ROOT.parent/'ENTREGA_REVISAO_AULAS_8_A_10_V04.zip'
    exclude={'node_modules','tmp','temp','backups','__pycache__'}
    files=[]
    for f in ROOT.rglob('*'):
        rel=f.relative_to(ROOT)
        if any(p.lower() in exclude for p in rel.parts):continue
        if not f.is_file():continue
        if f.suffix.lower() in {'.skb','.bak','.tmp','.log'} or f.name.endswith('.inspect.ndjson') or f.name.startswith('previa_') or '_mini' in f.name or f.name in {'inventario_lido.json','MANIFESTO_SHA256_V04.json'}:continue
        files.append(f)
    manifest={str(f.relative_to(ROOT)):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    mf=ROOT/'MANIFESTO_SHA256_V04.json';mf.write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding='utf-8');files=[f for f in files if f!=mf]+[mf]
    with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
        for f in files:z.write(f,ROOT.name+'/'+str(f.relative_to(ROOT)))
    with zipfile.ZipFile(archive) as z:
        if z.testzip():raise ValueError('ZIP corrompido')
    print(json.dumps({'pdf':str(pdf),'zip':str(archive),'arquivos':len(files)},ensure_ascii=True))

if __name__=='__main__':main()
