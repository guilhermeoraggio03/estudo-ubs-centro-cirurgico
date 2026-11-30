import fs from 'node:fs/promises';
import { FileBlob, SpreadsheetFile } from '@oai/artifact-tool';
const base=process.cwd();
const wb=await SpreadsheetFile.importXlsx(await FileBlob.load(`${base}/V07/CADASTRO_INSTALACOES_V07.xlsx`));
const sh=wb.worksheets.add('Cargas CC');
const header=['Célula fonte','Equipamento listado','Qtd aula','Qtd modelo / ID','Modelo referência — HIPÓTESE','W entrada unit.','VA entrada unit.','Parcial W','Parcial VA','Condição e lacuna','Fonte primária'];
const rows=[
['C13:D13','Mesa cirúrgica',1,'1 / C10-MESA','STERIS CMAX',null,420,null,null,'420 VA máximo; entrada 100–240 VAC; hipótese de modelo, não seleção.','https://www.steris.com/healthcare/products/surgical-tables/cmax-image-guided-surgical-table'],
['C14:D14','Foco cirúrgico',1,'1 / C10-FOCO','STERIS Alyon',null,null,null,null,'Fabricante informa 40 W apenas LEDs; entrada total e configuração não informadas, fora do subtotal.','https://www.steris.com/healthcare/products/surgical-lights-and-examination-lights/surgical-lights/alyon-surgical-lighting-system'],
['C15:D15','Bisturi elétrico',1,'1 / C10-BIS','Medtronic Valleylab FT10',null,950,null,null,'950 VA máximo de entrada na tensão nominal; potência de saída e calor não são carga de entrada.','https://www.medtronic.com/content/dam/medtronic-wide/public/united-states/products/surgical-energy/electrosurgical-hardware/ft10-electrosurgery-generator-specifications-information-sheet.pdf'],
['C16:D16','Aparelho de anestesia',1,'1 / C10-AN','Dräger Atlan A350 carrinho hipótese',400,null,null,null,'400 W máximos; ventilação mecânica <95 W; VA e configuração permanecem pendentes.','https://www.draeger.com/Content/Documents/Products/atlan-a350-elec-pi-9107826-en-us.pdf'],
['C17:D17','Monitor multiparamétrico',1,'1 / C10-MON','GE CARESCAPE B450 hipótese',null,200,null,null,'Ficha informa consumo <200 VA; 200 VA usado como teto conservador para a hipótese, não como consumo medido.','https://www.gehealthcare.com/en-ph/-/jssmedia/files/us/non-gated/carescape_b450_monitor_doc2140492.pdf?rev=-1'],
['C18:D18','Analisador de gases',1,'Não individualizado','Não selecionado',null,null,null,null,'Pode estar integrado à anestesia ou monitor; confirmar para evitar duplicidade.',''],
['C19:D19','Bomba de seringa',2,'C10-BOM suporte agregado','Fresenius Agilia SP hipótese',3.5,15,null,null,'Máximo 10–15 VA; adotado limite superior 15 VA; 3,5 W típico. Duas unidades didáticas; não presume compra.','https://www.fresenius-kabi.com/content/dam/fresenius-kabi/ch/documents/Gebrauchsanweisungen/agilia-sp/19443-1_ifu_agilia_sp_eng.pdf'],
['C20:D20','Bomba de infusão',2,'C10-BOM suporte agregado','Fresenius Agilia VP hipótese',4.3,15,null,null,'Máximo 10–15 VA; adotado limite superior 15 VA; 4,3 W típico. Duas unidades didáticas; fonte e configuração confirmar.','https://eifu.fresenius-kabi.com/medtech/agilia-fixed/16675-0_ifu_Agilia_VP_V4.1_Eng.pdf'],
['C21:D21','Aspirador cirúrgico',1,'Não individualizado','Não selecionado',null,null,null,null,'Avaliar equipamento elétrico versus terminal de vácuo; não assumir equivalência.','']];
header.push('Faixa nominal fabricante');
sh.getRange('A1:L1').values=[header];sh.getRange('A2:K10').values=rows;
sh.getRange('L2:L10').values=[['100–240 VCA'],['A confirmar'],['100–127 ou 220–240 VCA'],['100–240 VCA / 50–60 Hz'],['100–240 VCA ±10%'],['A confirmar'],['100–240 VCA'],['100–240 VCA'],['A confirmar']];
sh.getRange('L:L').format.columnWidth=25;
for(let i=2;i<=10;i++){sh.getRange(`H${i}`).formulas=[[`=IF(F${i}="","",C${i}*F${i})`]];sh.getRange(`I${i}`).formulas=[[`=IF(G${i}="","",C${i}*G${i})`]];}
sh.getRange('A12').values=[['Subtotal parcial conhecido — VA, sem simultaneidade; não dimensiona sistema']];sh.getRange('I12').formulas=[['=SUM(I2:I10)']];
sh.getRange('A14').values=[['Subtotal parcial W típicos das duas famílias de bombas; não somar a VA']];sh.getRange('I14').formulas=[['=SUM(H8:H9)']];sh.getRange('A17').values=[['Potência máxima em W: anestesia (hipótese), sem somar aos valores típicos']];sh.getRange('I17').formulas=[['=H5']];
sh.getRange('A13').values=[['Equipamentos listados sem VA de entrada conhecido']];sh.getRange('I13').formulas=[['=COUNTBLANK(G2:G10)']];
sh.getRange('A15').values=[['Quantidades são da planilha didática; não equivalem a demanda real. Números de fabricante são exemplos e não modelos escolhidos.']];
sh.getRange('A16').values=[['W e VA são grandezas distintas; a potência apenas dos LEDs não é entrada total e não entra no subtotal.']];
sh.getRange('A1:K1').format.fill='#24465A'; sh.getRange('A1:K1').format.font={bold:true,color:'#FFFFFF'};sh.getRange('A1:K16').format.wrapText=true;sh.getRange('A:A').format.columnWidth=15;sh.getRange('B:B').format.columnWidth=27;sh.getRange('C:D').format.columnWidth=18;sh.getRange('E:E').format.columnWidth=30;sh.getRange('F:I').format.columnWidth=16;sh.getRange('J:J').format.columnWidth=55;sh.getRange('K:K').format.columnWidth=55;sh.getRange('A2:K10').format.rowHeight=54;sh.freezePanes.freezeRows(1);
const pts=JSON.parse(await fs.readFile(`${base}/V08/pontos.json`,'utf8'));
const ultimo=pts.find(p=>p.id==='PT-U14-M-O2');
if(ultimo){const ss=wb.worksheets.getItem('Pontos');const h=ss.getRange('A1:M1').values[0];ss.getRange('A133:M133').values=[h.map(k=>ultimo[k]??'')];const cs=wb.worksheets.getItem('Circuitos');cs.getRange('A128:G128').values=[['GM-U14-O2?','U14','O2 hipótese','rede central e fonte a confirmar','gás medicinal: verificar requisitos','vazão, pressão, simultaneidade e autonomia pendentes','GM-U14-O2?']];const inv=wb.worksheets.getItem('Inventário');let rows=inv.getRange('A2:H183').values;const i=rows.findIndex(r=>r[0]==='U14-M');if(i<0)throw Error('U14-M não encontrado');inv.getRange(`F${i+2}`).values=[['PT-U14-M-O2']];inv.getRange(`D${i+2}`).values=[['Sem ponto elétrico associado; reserva de oxigênio vinculada, implantação a confirmar']];}
const cq=wb.worksheets.add('Quadro cargas');
const cv=wb.worksheets.getItem('Circuitos').getRange('A2:G128').values;
cq.getRange('A1:F1').values=[['Circuito','Ambiente','Serviço proposto','Origem no cadastro','VA parcial conhecido','Estado']];
for(let i=0;i<cv.length;i++){let a=cv[i],r=i+2;cq.getRange(`A${r}:F${r}`).values=[[a[0],a[1],a[2],a[6],null,'Carga pendente; não é circuito dimensionado']];if(a[6]==='EL-C10-MESA?')cq.getRange(`E${r}`).formulas=[['=\'Cargas CC\'!I2']];if(a[6]==='EL-C10-BIS?')cq.getRange(`E${r}`).formulas=[['=\'Cargas CC\'!I4']];if(a[6]==='EL-C10-MON?')cq.getRange(`E${r}`).formulas=[['=\'Cargas CC\'!I6']];if(a[6]==='EL-C10-BOM?')cq.getRange(`E${r}`).formulas=[['=SUM(\'Cargas CC\'!I8:I9)']];}
cq.getRange('A1:F1').format.fill='#24465A';cq.getRange('A1:F1').format.font={bold:true,color:'#FFFFFF'};cq.getRange('A:F').format.columnWidth=25;cq.getRange('A1:F128').format.wrapText=true;cq.freezePanes.freezeRows(1);
// Dados de carga nas abas originais; referências às hipóteses da aba Cargas CC.
const inv2=wb.worksheets.getItem('Inventário');
inv2.getRange('I1:P1').values=[['Tensão nominal de referência','W unitário','VA unitário','Qtd didática','W parcial (ver condição)','VA parcial teto','Condição','Fonte da hipótese']];
const ir=inv2.getRange('A2:A183').values;
const map={'C10-MESA':2,'C10-FOCO':3,'C10-BIS':4,'C10-AN':5,'C10-MON':6,'C10-BOM':8};
for(let i=0;i<ir.length;i++){
 let r=i+2,id=ir[i][0],k=map[id];
 inv2.getRange(`I${r}:P${r}`).values=[['A confirmar','A confirmar','A confirmar','A confirmar','A confirmar','A confirmar','Verificar se o item é carga elétrica; sem modelo definido','A confirmar']];
 if(k){
  for(let [dest,src] of [['I','L'],['J','F'],['K','G'],['L','C'],['M','H'],['N','I'],['O','J'],['P','K']]){
   if((dest==='J'||dest==='K'||dest==='M'||dest==='N') && k===3) continue;
   if((dest==='K'||dest==='N') && k===5) continue;
   if(k===2&&['J','M'].includes(dest))continue;
   if(k===4&&['J','M'].includes(dest))continue;
   if(k===6&&['J','M'].includes(dest))continue;
   inv2.getRange(`${dest}${r}`).formulas=[[`='Cargas CC'!${src}${k}`]];
  }
  if(k===8){inv2.getRange(`L${r}`).formulas=[["=SUM('Cargas CC'!C8:C9)"]];inv2.getRange(`M${r}`).formulas=[["=SUM('Cargas CC'!H8:H9)"]];inv2.getRange(`N${r}`).formulas=[["=SUM('Cargas CC'!I8:I9)"]];inv2.getRange(`J${r}`).values=[['3,5 e 4,3 W típicos']];inv2.getRange(`O${r}`).values=[['2 bombas SP + 2 VP são quantidades didáticas; grupo agregado no modelo']];inv2.getRange(`P${r}`).values=[['Fontes e modelos nas células K8:K9 de Cargas CC']];}
 }
}
inv2.getRange('I:P').format.columnWidth=25;inv2.getRange('I1:P1').format.fill='#24465A';inv2.getRange('I1:P1').format.font={bold:true,color:'#FFFFFF'};inv2.getRange('I1:P183').format.wrapText=true;
const cs2=wb.worksheets.getItem('Circuitos');
cs2.getRange('H1:O1').values=[['Tensão nominal de referência','W unitário','VA unitário','Qtd didática','W parcial (ver condição)','VA parcial teto','Condição','Fonte da hipótese']];
const cr=cs2.getRange('A2:G128').values;
for(let i=0;i<cr.length;i++){
 const r=i+2,row=cr[i],gas=String(row[0]).startsWith('GM-');
 cs2.getRange(`H${r}:O${r}`).values=[gas?['Não se aplica — gás','Não se aplica','Não se aplica','A confirmar','Não se aplica','Não se aplica','Rede de gás; não circuito elétrico','Conforme aba Gases V08']:['A confirmar','A confirmar','A confirmar','A confirmar','A confirmar','A confirmar','Fonte, carga e circuito a confirmar','A confirmar']];
 const orig=String(row[6]||'');const found=Object.keys(map).find(id=>orig==='EL-'+id+'?');
 if(found){let index=ir.findIndex(v=>v[0]===found);if(index<0)throw Error('Equipamento ausente '+found);let rr=index+2;for(let [dc,sc] of [['H','I'],['I','J'],['J','K'],['K','L'],['L','M'],['M','N'],['N','O'],['O','P']])cs2.getRange(`${dc}${r}`).formulas=[[`='Inventário'!${sc}${rr}`]];}
}
cq.getRange('G1:H1').values=[['Tensão nominal de referência','W parcial (ver condição)']];
for(let r=2;r<=128;r++){cq.getRange(`E${r}`).formulas=[[`='Circuitos'!M${r}`]];cq.getRange(`F${r}`).formulas=[[`='Circuitos'!N${r}`]];cq.getRange(`G${r}`).formulas=[[`='Circuitos'!H${r}`]];cq.getRange(`H${r}`).formulas=[[`='Circuitos'!L${r}`]];}
cq.getRange('G1:H1').format.fill='#24465A';cq.getRange('G1:H1').format.font={bold:true,color:'#FFFFFF'};cq.getRange('G:H').format.columnWidth=25;
cs2.getRange('H:O').format.columnWidth=25;cs2.getRange('H1:O1').format.fill='#24465A';cs2.getRange('H1:O1').format.font={bold:true,color:'#FFFFFF'};cs2.getRange('H1:O128').format.wrapText=true;
async function jsonSheet(path,name,key){try{const data=JSON.parse(await fs.readFile(`${base}/V08/${path}`,'utf8'));let v=key?data[key]:data;if(name==='Aula 8')v=v.map(({classe_funcoes,...item})=>item);
if(!Array.isArray(v))v=[v];if(!v.length)return; const headers=[...new Set(v.flatMap(o=>Object.keys(o)))];const rows=v.map(o=>headers.map(k=>{let x=o[k];return x==null?'':typeof x==='object'?JSON.stringify(x):x}));let s=wb.worksheets.add(name);let col=n=>{let r='';while(n){n--;r=String.fromCharCode(65+n%26)+r;n=Math.floor(n/26)}return r};s.getRange(`A1:${col(headers.length)}1`).values=[headers];s.getRange(`A2:${col(headers.length)}${rows.length+1}`).values=rows;s.getRange(`A1:${col(headers.length)}1`).format.fill='#24465A';s.getRange(`A1:${col(headers.length)}1`).format.font={bold:true,color:'#FFFFFF'};s.getRange(`A:${col(headers.length)}`).format.columnWidth=24;s.getRange(`A1:${col(headers.length)}${rows.length+1}`).format.wrapText=true;s.freezePanes.freezeRows(1);console.log(name,rows.length)}catch(e){if(e.code==='ENOENT')console.log('PENDENTE',path);else throw e}}
await jsonSheet('dados_aula8.json','Aula 8','ambientes');
await jsonSheet('dados_aula8.json','Quadro B1','b1');
await jsonSheet('dados_aula8.json','Quadro B2','b2');
await jsonSheet('dados_aula8.json','Fontes Aula 8','fontes');
await jsonSheet('gases.json','Gases V08','terminais');
await jsonSheet('gases.json','Resumo gases','resumo');
await jsonSheet('gases.json','Rede e reservas','rede');
// Contagens e subtotais por grandeza diretamente do quadro de circuitos.
cq.getRange('A130').values=[['Subtotal dos circuitos com VA de referência']];
cq.getRange('E130').formulas=[['=SUM(E2:E128)']];
cq.getRange('A131').values=[['Circuitos elétricos com VA a confirmar']];
cq.getRange('E131').formulas=[['=COUNTIF(E2:E128,"A confirmar")']];
cq.getRange('F130').values=[['Parcial de projeto. Exclui circuitos sem VA e redes de gás.']];
cq.getRange('F131').values=[['Pendências impedem calcular a carga instalada total do edifício.']];
cq.getRange('A130:H131').format.wrapText=true;
cq.getRange('A130:H131').format.rowHeight=48;
sh.getRange('A12:H12').merge();sh.getRange('A13:H13').merge();
sh.getRange('A14:H14').merge();sh.getRange('A15:K15').merge();
sh.getRange('A16:K16').merge();sh.getRange('A17:H17').merge();
sh.getRange('A12:L17').format.rowHeight=28;
sh.getRange('A1:L1').format.fill='#24465A';sh.getRange('A1:L1').format.font={bold:true,color:'#FFFFFF'};
await wb.recalculate();console.log('RESULT',JSON.stringify(sh.getRange('I12:I13').values));
const file=await SpreadsheetFile.exportXlsx(wb);await file.save(`${base}/V08/CADASTRO_INSTALACOES_V08.xlsx`);
