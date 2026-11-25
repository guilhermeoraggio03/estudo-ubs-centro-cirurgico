# -*- coding: utf-8 -*-
"""Cadastro preliminar: coordenadas locais derivadas do programa entregue a gerar()."""
import csv, json, math
from pathlib import Path
from shapely.geometry import Point, Polygon
from shapely.ops import nearest_points
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

# Associação explícita proposta, não é identificação de circuitos dimensionados.
ALVOS = {
 'U13-F': ('refrigeração de imunobiológicos','seguranca?'),
 'C09-DP': ('indicador de pressão diferencial','normal'),
 'C10-MESA': ('mesa cirúrgica motorizada se aplicável','seguranca?'),
 'C10-AN': ('aparelho de anestesia','IT?'),
 'C10-MON': ('monitor multiparamétrico','IT?'),
 'C10-BIS': ('bisturi elétrico','avaliar circuito dedicado'),
 'C10-BOM': ('bombas de infusão','IT?'),
 'C10-FOCO': ('foco cirúrgico','seguranca?'),
 'C11-EM': ('carro de emergência/desfibrilador','seguranca?'),
 'C11-M01': ('monitor RPA 1','seguranca?'),
 'C11-M02': ('monitor RPA 2','seguranca?'),
 'M02-AUT': ('autoclave proposta','avaliar circuito dedicado'),
 'M02-SEL': ('seladora proposta','avaliar circuito dedicado'),
 'M03-LAV': ('lavadora proposta','avaliar circuito dedicado'),
}

def gerar(d, out):
    out=Path(out); out.mkdir(parents=True,exist_ok=True)
    ambientes={a['codigo']:a for a in d['ambientes']}
    eqs={e['codigo']:e for e in d['equipamentos_geometria']}
    pontos=[]; circuitos={}; ids=set(); marcadores={}
    fonte='Programa geométrico V06; Aulas 8 pp. 8–25, 9 pp. 5–7, 17–19, 29–31 e 10 pp. 3, 7–9, 32–41.'
    def point(a, alvo=None):
        poly=Polygon(a['poligono']); inner=poly.buffer(-0.08)
        if inner.is_empty: inner=poly
        if alvo:
            p=Point(alvo['x']+alvo.get('w',0)/2,alvo['y']+alvo.get('h',0)/2)
        else:
            p=Point(a['x']+a['w']*.35,a['y']+a['h']*.78)
        # marcador próximo ao contorno interno, não ponto executivo de tomada
        borda=inner.boundary
        q=nearest_points(borda,p)[0]
        anteriores=marcadores.setdefault(a['codigo'],[])
        inicio=borda.project(q)
        for i in range(100):
            candidato=borda.interpolate((inicio+i*0.20)%borda.length)
            if (all(candidato.distance(v)>=0.18 for v in anteriores) and all(candidato.distance(Point(porta['x'],porta['y'])) >= porta['vao_livre']/2+0.20 for porta in d.get('portas',[]) if a['codigo'] in (porta.get('de'),porta.get('para')))):
                anteriores.append(candidato)
                return round(candidato.x,3),round(candidato.y,3)
        raise ValueError('Não há espaço gráfico para marcadores em '+a['codigo'])
    def add(ident, a, tipo, circ, equipamento, descricao, alvo=None):
        if ident in ids: raise ValueError('ID duplicado '+ident)
        ids.add(ident); x,y=point(a,alvo)
        if tipo=='gas': fisico='Terminal de gás medicinal em hipótese'
        elif ident.startswith('PT-IL-'): fisico='Ponto de iluminação / comando a definir'
        elif ident.endswith('-GER'): fisico='TUG em hipótese; uso geral'
        elif any(k in ident for k in ('C10-FOCO','C09-DP')): fisico='Alimentação possivelmente fixa; fabricante e solução a confirmar'
        elif any(k in ident for k in ('M02-AUT','M03-LAV','M02-SEL')): fisico='TUE ou ligação fixa; fabricante a confirmar'
        else: fisico='Tomada para equipamento ou ligação fixa; fabricante a confirmar'
        pontos.append(dict(id=ident,ambiente=a['codigo'],x=x,y=y,tipo=tipo,tipo_fisico=fisico,circuito=circ,equipamento=equipamento,descricao=descricao,fonte=fonte,hipotese='Marcador preliminar; posição, quantidade, ligação e requisitos a validar em projeto.'))
    # Uma reserva genérica por local, sem afirmar que é tomada, carga ou circuito instalado.
    for code,a in ambientes.items():
        if a.get('tipo') not in ('ambiente','circulacao'): continue
        c='EL-'+code+'-N?'
        circuitos[c]=dict(id=c,ambiente=code,servico='normal hipotética',fonte='origem e proteção a definir',classificacao='pendente',cargas='inventário e simultaneidade pendentes')
        add('EL-'+code+'-GER',a,'eletrica',c,'USO GERAL A DEFINIR','Reserva genérica de alimentação normal')
        il='IL-'+code+'?'
        circuitos[il]=dict(id=il,ambiente=code,servico='iluminação hipotética',fonte='normal/segurança e comando por função a definir',classificacao='pendente',cargas='luminárias, potência e emergência pendentes')
        add('PT-'+il,a,'eletrica',il,'ILUMINAÇÃO A DEFINIR','Marcador de circuito de iluminação, não luminária')
    for eid,(nome,classe) in ALVOS.items():
        e=eqs.get(eid)
        if not e: continue
        a=ambientes.get(e['ambiente'])
        if not a: raise ValueError('Ambiente ausente para '+eid)
        c='EL-'+eid+'?'
        circuitos[c]=dict(id=c,ambiente=a['codigo'],servico=classe,fonte='normal/segurança/IT e origem a decidir por função',classificacao='pendente por uso e função',cargas='tensão, fases, W/VA, FP, partida, simultaneidade e manual pendentes')
        add('PT-'+eid,a,'eletrica',c,eid+' | '+nome,'Ponto proposto para equipamento; circuito e fonte pendentes',e)
    # Duas posições na RPA e uma interface de anestesia no CC, condicionadas ao programa.
    for room, targets in [('C10',[('C10-AN','anestesia')]),('C11',[('C11-M1','posição RPA 1'),('C11-M2','posição RPA 2')])]:
        if room not in ambientes: continue
        for eid,nome in targets:
            e=eqs.get(eid)
            if not e: continue
            for gas in ('O2','AM','VAC'):
                c='GM-'+room+'-'+gas+'?'
                circuitos.setdefault(c,dict(id=c,ambiente=room,servico=gas+' hipótese',fonte='central/rede e setorização pendentes',classificacao='gás medicinal: verificar requisitos',cargas='vazão, pressão, simultaneidade e autonomia pendentes'))
                add('PT-'+eid+'-'+gas,ambientes[room],'gas',c,eid+' | '+nome,'Reserva conceitual '+gas+'; não conexão especificada',e)
    # Quantidades didáticas da planilha original C10: segunda reserva O2 e AM.
    if 'C10' in ambientes and 'C10-AN' in eqs:
        for gas in ('O2','AM'):
            add('PT-C10-AN-'+gas+'-2',ambientes['C10'],'gas','GM-C10-'+gas+'?', 'C10-AN | anestesia','Segunda reserva didática '+gas+' por sala; confirmar projeto',eqs['C10-AN'])
    # Reservas em cabeceiras, deduzidas das macas atuais; não são traçados de instalações.
    por_id={p['id']:p for p in pontos}
    for num in (1,2):
        maca=eqs.get('C11-M'+str(num)); monitor=eqs.get('C11-M0'+str(num))
        if not maca: continue
        cx=maca['x']+maca['w']/2.0; cy=maca['y']+maca['h']+0.18
        for offset,gas in [(-0.30,'O2'),(-0.10,'AM'),(0.10,'VAC')]:
            p=por_id.get('PT-C11-M'+str(num)+'-'+gas)
            if p:
                p.update(x=round(cx+offset,3),y=round(cy,3),z=1.30,suporte='Régua esquemática em pedestal atrás da cabeceira RPA '+str(num))
        p=por_id.get('PT-C11-M0'+str(num)) if monitor else None
        if p:
            p.update(x=round(cx+0.30,3),y=round(cy,3),z=1.30,suporte='Régua esquemática em pedestal atrás da cabeceira RPA '+str(num))
    an=eqs.get('C10-AN')
    if an:
        cx=an['x']+an['w']/2.0;cy=an['y']+an['h']/2.0
        for offset,gas in [(-0.30,'O2'),(-0.15,'O2-2'),(0.00,'AM'),(0.15,'AM-2'),(0.30,'VAC')]:
            p=por_id.get('PT-C10-AN-'+gas)
            if p: p.update(x=round(cx+offset,3),y=round(cy,3),z=2.35,suporte='Pendente esquemática acima do posto de anestesia')
        p=por_id.get('PT-C10-AN')
        if p: p.update(x=round(cx,3),y=round(cy+0.25,3),z=2.35,suporte='Pendente esquemática acima do posto de anestesia; face elétrica distinta')
    for p in pontos:
        p.setdefault('z',None);p.setdefault('suporte','Marcador genérico; suporte a definir')
    # Referência legível e estável para uma mesma ordenação de dados; não é número executivo.
    remap={key:('C-%02d'%i if v['servico'] not in ('O2 hipótese','AM hipótese','VAC hipótese') else key) for i,(key,v) in enumerate(circuitos.items(),1)}
    for p in pontos: p['circuito']=remap[p['circuito']]
    for key,v in circuitos.items(): v['referencia_origem']=key; v['id']=remap[key]
    (out/'pontos.json').write_text(json.dumps(pontos,ensure_ascii=False,indent=2),encoding='utf-8')
    def csvout(name,rows):
        if not rows:return
        with (out/name).open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';');w.writeheader();w.writerows(rows)
    inventario=[]
    for eid,e in eqs.items():
        propostos=[p for p in pontos if p['equipamento'].startswith(eid+' |')]
        els=[p for p in propostos if p['tipo']=='eletrica']; gs=[p for p in propostos if p['tipo']=='gas']
        inventario.append(dict(id=eid,ambiente=e['ambiente'],equipamento=e['nome'],decisao=('Ponto associado em hipótese; validar fabricante e circuito' if els else 'Sem ponto associado; verificar necessidade conforme modelo e uso'),pontos_eletricos=', '.join(x['id'] for x in els),pontos_gases=', '.join(x['id'] for x in gs),lacunas='Modelo, alimentação, potência, W/VA, fases, frequência, partida, criticidade e manual pendentes conforme aplicável',fonte=e.get('fonte','Programa geométrico V06')))
    referencias=[]
    base=Path(__file__).resolve().parents[1]
    files=list(base.glob('*/TABELA DE INSTALAÇÕES ELETRICAS.xlsx'))
    if files:
        original=load_workbook(files[0],data_only=False,read_only=True)
        sheet=original['INSTALAÇÕES ELETRICAS']
        for row in range(13,22):
            nome=sheet.cell(row,3).value
            if nome:
                referencias.append(dict(aba=sheet.title,celula='C'+str(row),equipamento=str(nome),quantidade_celula='D'+str(row),quantidade_exemplo=str(sheet.cell(row,4).value or ''),decisao='Referência didática: conferir programa real; não transferir quantidade ou potência automaticamente'))
        for sheetname,rows in [('CIRCUITOS',[2,3]),('GASES MEDICINAIS',[3,8])]:
            sheet=original[sheetname]
            for row in rows:
                vals=['%s=%s'%(sheet.cell(row,c).coordinate,sheet.cell(row,c).value) for c in range(1,6+1) if sheet.cell(row,c).value is not None]
                if vals: referencias.append(dict(aba=sheetname,celula='linha '+str(row),equipamento='; '.join(vals),quantidade_celula='',quantidade_exemplo='',decisao='Referência didática; confirmar aplicação e programa clínico'))
        for cell,gas in [('C3','Óxido nitroso N2O'),('F3','Dióxido de carbono CO2')]:
            referencias.append(dict(aba='GASES MEDICINAIS',celula=cell,equipamento=gas,quantidade_celula=cell,quantidade_exemplo='1 POR SALA',decisao='Quantidade didática registrada; necessidade clínica, rede e terminal pendentes; não representado como terminal adotado'))
        original.close()
    csvout('INVENTARIO_ALIMENTACAO_V06.csv',inventario);csvout('REFERENCIAS_PLANILHA_V06.csv',referencias)
    cs=list(circuitos.values());csvout('PONTOS_INSTALACOES_V06.csv',pontos);csvout('CIRCUITOS_INSTALACOES_V06.csv',cs)
    wb=Workbook();wb.remove(wb.active)
    for title,rows in [('Pontos',pontos),('Circuitos',cs),('Inventário',inventario),('Fontes tabela grupo',referencias)]:
        ws=wb.create_sheet(title)
        if not rows: continue
        ws.append(list(rows[0]));
        for row in rows: ws.append(list(row.values()))
        ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
        for c in ws[1]: c.font=Font(bold=True,color='FFFFFF');c.fill=PatternFill('solid',fgColor='24465A')
        for col in ws.columns:
            letter=col[0].column_letter;ws.column_dimensions[letter].width=min(45,max(14,max(len(str(c.value or '')) for c in col)+2))
        for row in ws.iter_rows():
            for cell in row: cell.alignment=Alignment(vertical='top',wrap_text=True)
    wb.save(out/'CADASTRO_INSTALACOES_V06.xlsx')
    texto='''# Cadastro preliminar de instalações V06

Pontos são reservas esquemáticas de coordenação em coordenadas locais do JSON (implantação +5 m X, +7 m Y no modelo). Os identificadores vinculam ponto → circuito hipotético → equipamento/uso; sufixo ? significa que a associação, fonte e proteção não foram decididas. Um ponto genérico e um marcador de iluminação por ambiente não constituem contagem mínima nem especificação. A separação por circuito é uma hipótese de coordenação, não um quadro dimensionado. Pontos para equipamentos só surgem quando o respectivo identificador existe nos dados fornecidos; não se assume alimentação de mobiliário passivo. As coordenadas são marcadores internos próximos ao contorno, não posições definitivas nem redes; o espaçamento entre marcadores é gráfico, não distância técnica, e a separação entre gases e elétrica deve ser compatibilizada por projeto.

A tabela de gases original indica, para o centro cirúrgico (linha 3), duas saídas de O2 e duas de ar por sala, além de outras opções; o esquema de C10 representa duas reservas de O2 e duas de ar medicinal, e uma de vácuo, conforme a contagem didática, sem validá-la como requisito final. Confirmar quantitativos, inclusive N2O e CO2 (um de cada por sala na tabela), com programa clínico e projeto; não se presumiu sua necessidade e não se desenharam seus terminais. RPA: cada cabeceira possui régua em pedestal simbólica imediatamente atrás da maca, z=1,30 m, com monitor e três tipos de gases; compatibilizar circulação, acesso de emergência, visibilidade e cabos. C10: pendente acima da anestesia a z=2,35 m representa interface, não especificação de equipamento nem altura livre verificada. C10 e C11 recebem reservas de O2, ar medicinal (AM) e vácuo (VAC) vinculadas ao equipamento ou posição assistencial existente, sujeitas à definição clínica, central, setorização, fluxo, pressão e requisitos normativos. Não representam projeto de gases, bocais definidos ou capacidade disponível. Consultar aulas e programa assistencial, com engenharias e assistência.

A classificação de grupo é decisão conjunta por uso clínico; IT? é hipótese de circuito e não fonte de emergência. A seleção de normal, segurança e IT, tempos de transferência e autonomia exigem inventário de equipamentos, fabricante, tensão, fases, W/VA, FP, partida, simultaneidade, proteção, seletividade e expansão. Não foram definidos potência, bitola, disjuntor, fonte, gerador, UPS, transformador, rede de gases ou classificação definitiva. Confirmar posição, acessibilidade, manutenção, interferências e critérios vigentes antes de qualquer execução.

Planilha fornecida TABELA DE INSTALAÇÕES ELETRICAS.xlsx: aba INSTALAÇÕES ELETRICAS C13:D21 relaciona equipamentos exemplificativos do centro cirúrgico; CIRCUITOS A2:A3 identifica tomadas gerais e iluminação; GASES MEDICINAIS A3:F3 e A8:F8 são hipóteses para confronto, não prescrição. A planilha Matriz de Adjacência + Equipo. e Consumo.xlsx tem abas Equipamentos x Consumo Elétrico e Quadro de Cargas sem células preenchidas; não se inferem valores. Células e decisões estão na aba Fontes tabela grupo.

Exemplo de leitura: localizar PT-C10-AN na aba Pontos, seguir o identificador C-número para a aba Circuitos e consultar C10-AN na aba Inventário; a origem IT? e o ponto são hipóteses, sem definição de proteção, ligação ou fonte. Numeração C é apenas índice desta versão.

Fontes: Aulas 8 (segurança elétrica), 9 (IT médico), 10 (condutores e circuitos), auditoria LEITURA_AULAS.md e dados geométricos V06. Consulte os textos integrais vigentes de ABNT NBR 5410, NBR 13534, normas aplicáveis de gases medicinais, RDC 50/2002 e alterações; não foram integralmente verificadas aqui. [Anvisa — legislação](https://www.gov.br/anvisa/pt-br/assuntos/servicosdesaude/seguranca-do-paciente/legislacao) e [Nota Técnica 03/2021 de choque elétrico](https://www.gov.br/anvisa/pt-br/centraisdeconteudo/publicacoes/servicosdesaude/notas-tecnicas/notas-tecnicas-vigentes/nota-tecnica-no-03-2021-gvims-ggtes-anvisa-praticas-seguras-para-a-prevencao-de-lesoes-e-obitos-de-pacientes-associados-a-choque-eletrico-durante-a-assistencia-em-servicos-de-saude).
'''
    (out/'MEMORIAL_INSTALACOES_V06.md').write_text(texto,encoding='utf-8')
    return pontos

