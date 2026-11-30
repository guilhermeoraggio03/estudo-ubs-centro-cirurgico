import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {Workbook,SpreadsheetFile} from '@oai/artifact-tool';
const dir=path.dirname(fileURLToPath(import.meta.url));
const d=JSON.parse(await fs.readFile(path.join(dir,'../SAIDA_3D_FINAL_2026-11-16/programa_geometria_v02.json'),'utf8'));
const wb=Workbook.create();
const names=['Resumo','Geometria','Percursos','Demanda','CCV','Fontes'];
const sh=Object.fromEntries(names.map(n=>[n,wb.worksheets.add(n)]));
function rows(n,data){const s=sh[n];s.getRange('A1').write(data);s.showGridLines=false;s.freezePanes.freezeRows(1);s.getUsedRange().format.font={name:'Arial',size:11};s.getUsedRange().format.columnWidth=20;s.getUsedRange().format.rowHeight=30;s.getUsedRange().format.wrapText=true;s.getRange('A:A').format.columnWidth=43;s.getRange(`A1:${String.fromCharCode(64+Math.max(...data.map(r=>r.length)))}1`).format={fill:'#176B70',font:{bold:true,color:'#FFFFFF'}};}
rows('Geometria',[
 ['Elemento / critério','Largura m','Comprimento m','Área m²','Perímetro m','P/A m⁻¹','Ic %','Circulação m²','Circulação/bruta'],
 ['UBS - envelope original',13.8,29,null,null,null,null,56.16],
 ['CC+CME - envelope original',18.8,29,null,null,null,null,152.64],
 ['Conjunto disjunto; soma de contornos',null,null,null,null,null,null,208.8],
 ['B: CC menos alongado, mesma área',22,545.2/22,null,null,null,null,'PENDENTE'],
 ['B: UBS igual + novo CC',null,null,null,null,null,null,'PENDENTE'],
 ['Apoio T01 (excluído do índice principal)',2.6,3.6],
 ['Apoio T02 (excluído do índice principal)',4.4,3.4],
 ['Limites: sem marquises, jardim, gases ou áreas abertas. B não é planta validada; não permite declarar redução de corredores.'],
 ['Altura de fachada de estudo m',3.8],
 ['Delta fachada B−A m²; aberturas iguais apenas para comparação']
]);
for(const r of [2,3,5,7,8])for(const [c,f] of Object.entries({D:`=B${r}*C${r}`,E:`=2*(B${r}+C${r})`,F:`=E${r}/D${r}`,G:`=100*2*SQRT(PI()*D${r})/E${r}`}))sh.Geometria.getRange(`${c}${r}`).formulas=[[f]];
for(const [r,a,b] of [[4,2,3],[6,2,5]])for(const c of ['D','E'])sh.Geometria.getRange(`${c}${r}`).formulas=[[`=${c}${a}+${c}${b}`]];
for(const r of [4,6]){sh.Geometria.getRange(`F${r}`).formulas=[[`=E${r}/D${r}`]];sh.Geometria.getRange(`G${r}`).formulas=[[`=100*2*SQRT(PI()*D${r})/E${r}`]];}
for(const r of [2,3,4])sh.Geometria.getRange(`I${r}`).formulas=[[`=H${r}/D${r}`]];
sh.Geometria.getRange('D2:H8').setNumberFormat('0.00');sh.Geometria.getRange('I2:I4').setNumberFormat('0.00%');sh.Geometria.getRange('B11').formulas=[['=(E6-E4)*B10']];
rows('Percursos',[['Fluxo / eixo ilustrativo','Código','Comprimento JSON m','Recalculado m','Diferença m','Viagens/turno (ida)','Velocidade m/min','Distância/turno m','Minutos/turno','Condição'],...d.fluxos_geometria.map(f=>[f.nome,f.codigo,f.comprimento_eixo_m,Math.round(f.pontos.slice(1).reduce((s,p,i)=>s+Math.hypot(p[0]-f.pontos[i][0],p[1]-f.pontos[i][1]),0)*100)/100,null,'PENDENTE','PENDENTE',null,null,'Eixo desenhado; portas, paredes, manobras e cruzamentos exigem validação'])]);
for(let r=2;r<=16;r++){sh.Percursos.getRange(`E${r}`).formulas=[[`=D${r}-C${r}`]];sh.Percursos.getRange(`H${r}`).formulas=[[`=IF(ISNUMBER(F${r}),D${r}*F${r},"PENDENTE")`]];sh.Percursos.getRange(`I${r}`).formulas=[[`=IF(AND(ISNUMBER(H${r}),ISNUMBER(G${r}),G${r}>0),H${r}/G${r},"PENDENTE")`]];}
sh.Percursos.getRange('F2:G16').format.font={color:'#1565C0'};
rows('Demanda',[
 ['Dimensionamento / sensibilidade','Entrada','Unidade / critério'],
 ['Demanda cirúrgica base por turno','PENDENTE','procedimentos/turno, validar equipe'],
 ['Minutos disponíveis por sala/turno','PENDENTE','min/turno líquidos'],
 ['Tempo sala por procedimento com giro','PENDENTE','min/procedimento'],
 ['Permanência RPA média','PENDENTE','min/procedimento; variabilidade pendente'],
 ['Salas propostas',1,'capacidade geométrica; não autorização'],
 ['Posições RPA propostas',2,'não comprova suficiência'],
 ['Cenário','Fator de sensibilidade','Demanda','Ocupação sala','Ocupação RPA'],
 ['Baixa - hipótese paramétrica',0.5],['Base - dado a coletar',1],['Alta - hipótese paramétrica',1.5],
 ['RPA usa mesma janela de sala apenas como hipótese; confirmar tempo operativo próprio e picos. Não define escala de equipe.'],
 ['Velocidade, frequências e tempo de espera não constam dos dados; preencher Percursos com medições.']
]);
for(let r=9;r<=11;r++){sh.Demanda.getRange(`C${r}`).formulas=[[`=IF(ISNUMBER(B2),B2*B${r},"PENDENTE")`]];sh.Demanda.getRange(`D${r}`).formulas=[[`=IF(AND(ISNUMBER(C${r}),ISNUMBER(B3),ISNUMBER(B4),B3>0),C${r}*B4/(B3*B6),"PENDENTE")`]];sh.Demanda.getRange(`E${r}`).formulas=[[`=IF(AND(ISNUMBER(C${r}),ISNUMBER(B3),ISNUMBER(B5),B3>0),C${r}*B5/(B3*B7),"PENDENTE")`]];}
rows('CCV',[
 ['CCV A versus B; R$ constantes da mesma data','A conservar pavilhões','B recompor CC','Unidade / condição'],
 ['Horizonte N','PENDENTE',null,'anos inteiros 1 a 30; estender linhas se necessário'],
 ['Taxa real r','PENDENTE',null,'fração a.a.; mesma taxa nas alternativas'],
 ['Investimento inicial C0','PENDENTE','PENDENTE','R$; projeto+obra+equipamentos sem dupla contagem'],
 ['Valor residual final VR','PENDENTE','PENDENTE','R$ no ano N'],
 ['CCV calculado',null,null,'Só calcula após preencher entradas e anos até N'],
 ['Ano','Energia A','Manutenção A','Outros OPEX A','Reposições A','Total A','VP A','Energia B','Manutenção B','Outros OPEX B','Reposições B','Total B','VP B'],
 ...Array.from({length:30},(_,i)=>[i+1,'PENDENTE','PENDENTE','PENDENTE','PENDENTE',null,null,'PENDENTE','PENDENTE','PENDENTE','PENDENTE'])
]);
for(let r=8;r<=37;r++)for(const [c,f] of Object.entries({F:`=IF(COUNT(B${r}:E${r})=4,SUM(B${r}:E${r}),"PENDENTE")`,L:`=IF(COUNT(H${r}:K${r})=4,SUM(H${r}:K${r}),"PENDENTE")`,G:`=IF(AND(ISNUMBER($B$2),ISNUMBER($B$3),ISNUMBER(F${r})),IF(A${r}<=$B$2,F${r}/(1+$B$3)^A${r},0),"PENDENTE")`,M:`=IF(AND(ISNUMBER($B$2),ISNUMBER($B$3),ISNUMBER(L${r})),IF(A${r}<=$B$2,L${r}/(1+$B$3)^A${r},0),"PENDENTE")`}))sh.CCV.getRange(`${c}${r}`).formulas=[[f]];
for(const [c,vp] of [['B','G'],['C','M']])sh.CCV.getRange(`${c}6`).formulas=[[`=IFERROR(IF(AND(ISNUMBER(B2),B2>=1,B2<=30,MOD(B2,1)=0,ISNUMBER(B3),B3>-1,ISNUMBER(${c}4),ISNUMBER(${c}5),COUNT(${vp}8:INDEX(${vp}8:${vp}37,B2))=B2),${c}4+SUM(${vp}8:INDEX(${vp}8:${vp}37,B2))-${c}5/(1+B3)^B2,"PENDENTE"),"PENDENTE")`]];
rows('Fontes',[
 ['Fonte / localização','Páginas físicas','Aplicação / limite'],
 ['Aula5: auditoria/aulas/08', '6–9,18–29','CCV, áreas e Ic; percentuais históricos não são orçamento'],
 ['Aula6: auditoria/aulas/09','25–27,31–39','Cortes/sheds, percursos, acessos manutenção; sem parâmetros HVAC'],
 ['Aula6: auditoria/aulas/09','40–42','Comparar programa/capacidade iguais; valores fictícios não usados'],
 ['programa_geometria_v02.json','envelopes, ambientes, fluxos_geometria','Versão H-A1; coordenadas locais em metros'],
 ['LEITURA_AULAS.md','auditoria SAIDA_ESTUDO_UBS_CC','Revisão textual e interpretação dos gráficos'],
 ['Alternativa B','Hipótese desta análise','22×24,7818m CC; mesma área externa; novo layout pendente; nenhuma sala reduzida aqui'],
 ['Monetização','PENDENTE','Preços, energia, manutenção, produtividade, horizonte, taxa e demanda sem fonte não inventados']
]);
rows('Resumo',[
 ['Revisão quantitativa Aulas 5–6','Resultado','Unidade / decisão'],
 ['Área bruta pavilhões',null,'m²; apoios externos excluídos'],
 ['Perímetro conjunto disjunto',null,'m; não é retângulo envolvente'],
 ['Índice conjunto',null,'%; não média dos índices'],
 ['Circulação/bruta',null,'fração; 208,8m² de circulação'],
 ['A: conservar dois pavilhões','REFERÊNCIA','Preservar CS; mapear conflitos e horários; manutenção periférica'],
 ['B: CC menos alongado, mesma área','CONDICIONAL','Menor fachada; refazer programa completo/portas/fluxos antes de escolher'],
 ['Delta perímetro B−A',null,'m; não equivale ao delta custo total'],
 ['Delta fachada B−A, H=3,8m',null,'m² brutos sem descontar aberturas'],
 ['CCV A',null,'R$; pendente até inserir dados reais'],
 ['CCV B',null,'R$; comparar manutenção e investimento'],
 ['Demanda e percursos','PENDENTES','Sem frequências não há minutos-pessoa ou economia de pessoal comprovada'],
 ['Recomendação','A para desenvolvimento imediato','B como comparação de partido, condicionada à equivalência assistencial'],
 ['Não usar o retângulo 34,8×29 como área edificada: ele inclui jardim de 2,2×29=63,8m².']
]);
for(const [r,f] of Object.entries({2:'Geometria!D4',3:'Geometria!E4',4:'Geometria!G4',5:'Geometria!I4',8:'Geometria!E6-Geometria!E4',9:'Geometria!B11',10:'CCV!B6',11:'CCV!C6'}))sh.Resumo.getRange(`B${r}`).formulas=[['='+f]];
sh.Resumo.getRange('B5').setNumberFormat('0.00%');
wb.recalculate();
console.log((await wb.inspect({kind:'region',sheetId:'Resumo',range:'A1:C14',maxChars:3500,tableMaxRows:14,tableMaxCols:3})).ndjson);
await (await SpreadsheetFile.exportXlsx(wb)).save(path.join(dir,'ANALISE_CUSTOS_E_PERCURSOS.xlsx'));
console.log('XLSX exportado');
