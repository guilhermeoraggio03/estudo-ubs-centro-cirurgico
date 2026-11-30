# Aula 8 — segurança elétrica e classificação aplicada

## Escopo e rastreabilidade

Complemento do memorial para o item 3: B.1, B.2 e B.3 da Aula_8_Seguranca_eletrica_ambientes_saude.pdf. Páginas físicas 8, 14 e 15 foram inspecionadas como imagem, incluindo notas; páginas 5 e 10 também foram revistas para o contexto dos prints. As páginas originais foram renderizadas em fontes_aula8, sem alegar que são os anexos enviados pelo usuário. Programa aplicado: `V08/dados.json`, SHA256 `7ff076aea292b95d84f133102f10c7b91ac3487df4e692d1657f30d01f78a5cd`. O programa atual possui 53 ambientes e substituiu nomes/funções antigos: U06/U10 são consultórios clínicos; U07 guarda de insumos; C06 apoio/descanso; C09 antecâmara do paciente; CB é barreira, CE9 é escovação. Não transplantar nomenclatura da versão anterior.

Os dados para a planilha estão em dados_aula8.json e CLASSIFICACAO_AULA8.csv, com código, atividade, equipamentos, grupo proposto, classe por função, modo, justificativa, fonte, premissa e pendência. Grupo e classe são campos distintos. Todas as propostas estão identificadas como **A validar** no cadastro elétrico da entrega.

## B.1 — critério do grupo

A tabela B.1 da Aula 8, p. 8 distingue: grupo 0 sem parte aplicada; grupo 1 com parte aplicada externa ou em fluidos corporais, ressalvado o uso crítico; grupo 2 em aplicação cardíaca ou manutenção vital. O slide p. 10 amplia o contexto para procedimentos cirúrgicos e consequência da falha. Não reduzir a decisão ao contato elétrico direto com o coração nem ao nome arquitetônico da sala.

A [Nota Técnica Anvisa 03/2021](https://www.gov.br/anvisa/pt-br/centraisdeconteudo/publicacoes/servicosdesaude/notas-tecnicas/notas-tecnicas-vigentes/nota-tecnica-no-03-2021-gvims-ggtes-anvisa-praticas-seguras-para-a-prevencao-de-lesoes-e-obitos-de-pacientes-associados-a-choque-eletrico-durante-a-assistencia-em-servicos-de-saude), pp. 8-9, também relaciona grupo ao procedimento, às partes aplicadas e à sustentação vital; grupo 2 envolve requisitos especiais de proteção/supervisão. É orientação oficial complementar, não substituto da norma técnica integral.

Aplicação ao estudo: mobiliário, computador e maca não demonstram por si só parte aplicada. Se um consultório receber ECG, monitoração ou outro equipamento com parte aplicada, revisar o enquadramento. Vacina manual e agulha isolada não são partes aplicadas de um equipamento eletromédico. Câmara de conservação tem criticidade operacional própria, sem tornar automaticamente o recinto grupo 2. Nenhuma dessas premissas dispensa requisitos gerais de segurança.

## B.2 — classe, modo e autonomia são decisões distintas

| Classe da tabela B.2 | Tempo de restabelecimento | Modo da tabela | Aplicação acadêmica |
|---|---|---|---|
|0,5|até 0,5 s|automático|Funções que admitem interrupção muito breve, selecionadas por risco/função.|
|15|até 15 s|automático|Funções cujo atendimento admite esse limite, conforme o serviço.|
|>15|mais de 15 s|automático ou manual|Funções que admitam a demora; não significa toda carga não assistencial ligada obrigatoriamente.|

A nota da Aula 8, p. 8 reconhece que alguns equipamentos podem precisar de alimentação ininterrupta. Portanto, 0,5 s não é sem interrupção, e uma fonte rápida não prova autonomia. Aula 8, pp. 20-21 e 25: selecionar cargas reais, condição da bateria, transitórios e tempo tolerável. Não escolher gerador, UPS, kVA ou baterias apenas pela classe.

A [RDC 50, item 7.2.1](https://bvsms.saude.gov.br/bvs/saudelegis/anvisa/2002/rdc0050_21_02_2002.html) descreve 0,5 s automático para luminárias cirúrgicas com suporte mínimo 1 h; classe 15 automática com 24 h nos casos ali indicados; >15 permite comutação manual ou automática, também com 24 h no escopo descrito. Esses valores são referências regulamentares a conferir com as prescrições atuais e o enquadramento específico, não autonomias comprovadas dos volumes desenhados.

## B.3 — aplicação com hipóteses explícitas

A tabela B.3 das páginas 14-15 é uma lista didática de exemplos e notas, não levantamento do programa atual. Há um cuidado regulatório material: a [RDC 50, item 7.2](https://bvsms.saude.gov.br/bvs/saudelegis/anvisa/2002/rdc0050_21_02_2002.html) declara substituir B.3 pela sua listagem 7.2.1. Para CC, essa listagem refere cirurgia a grupo 2 e recuperação a grupo 1, combinando classe 15 com 0,5 para funções selecionadas. Não concluir "toda RPA é grupo 2" nem atribuir uma classe única a todas as tomadas da cirurgia. Resolver diferenças entre uso real, norma técnica aplicável e listagem regulatória com responsáveis clínicos/elétricos e autoridade sanitária.

A tabela abaixo resume propostas de estudo. A relação completa dos 53 ambientes e equipamentos efetivamente cadastrados está nos arquivos estruturados; apoios não receberam grupo clínico automático apenas por pertencerem ao bloco.

| Código/uso atual | Grupo proposto | Classes por função, em campo separado | Premissa decisiva / A validar |
|---|---|---|---|
|U05/U06/U09/U10 consulta; U12 escuta; C02 avaliação|0 sob premissa;1 quando partes aplicadas externas|Informática/iluminação a definir; exame eletromédico exige análise própria|Confirmar lista de equipamentos e procedimento. Não manter grupo 0 se vier ECG.|
|U14 curativos; U15 medicação/coleta|1 condicional|15 para função assistencial selecionada, automático|Sem suporte vital planejado; reavaliar risco das partes aplicadas e interrupção.|
|U13 vacinação/frio|0 sob premissa sem parte elétrica aplicada|Câmara/alarme: estratégia de continuidade própria, referência >15 a validar|Confirmar autonomia térmica, alarmes e contingência; fabricante pendente.|
|C05 preparo|1 condicional|15 proposto para monitorização externa prevista|Não é sala de indução por nome; se houver indução/anestesia, reavaliar.|
|C10 cirurgia|2 proposto|Foco C10-FOCO: 0,5 automático; anestesia/monitoração/outros:15 e seleção 0,5/ininterrupta conforme risco|Definir aparelhos, circuito IT/exceções, autonomia e seletividade.|
|C11RPA/posto|1 proposto para recuperação; reavaliar 2 com suporte vital|15 proposto;0,5/ininterrupta somente para funções críticas selecionadas|Dois monitores não equivalem automaticamente a UTI. Especificar recuperação, ventilação e risco da interrupção.|
|M01/M02/M03 processamento|0 proposto sem paciente|>15 para funções de processo compatíveis; fabricante pode exigir continuidade maior|Interrupção/retomada e segurança do ciclo são diferentes de suporte vital.|
|C14 apoio técnico; T03 reserva gases|0 sem parte aplicada direta|15 como referência de função essencial, não de toda a sala|C14 é reserva de quadros; T03 não é central dimensionada. Definir cadeia real e alarmes.|
|C08 apoio; CE5 preparo equipe; CE9 escovação|Avaliar função; não copiar B.3 literalmente|Definir iluminação, controles e apoio ao CC|B.3 cita lavabo 0/>15, listagem RDC usa categoria CC mais abrangente. Formalizar enquadramento, sem decidir por legenda.|

B.3, p. 15, nota 1 faz ressalva específica para foco/equipamentos associados à fonte até 0,5 s; nota 2 trata a hipótese de gases anestésicos inflamáveis no preparo; nota 3 trata central de monitoração acoplada à UTI. Essas notas não autorizam adicionar gás inflamável, UTI ou central de monitoração ao estudo. Os setores ausentes continuam ausentes.

## Fontes e vigência: o que foi e não foi verificado

Foram consultados texto público BVSMS da RDC 50 e página/arquivo da NT Anvisa 03/2021. O índice oficial [HU Brasil — normas de infraestrutura](https://www.gov.br/hubrasil/pt-br/acesso-a-informacao/institucional/legislacao-e-normas/legislacao-e-normas-de-infraestrutura/) oferece cadernos elétricos 2ª e 3ª edições; são documentos da rede, não norma nacional nem programa obrigatório desta unidade. O endereço antigo da 2ª edição retornou 404; não foi usado como comprovação. A consulta pública não confirmou diretamente no catálogo ABNT a edição/status vigente da NBR 13534 ou 5410. Não declarar que a edição citada no slide é atual nem que seu Anexo B corresponde ao anexo da última edição. Essa verificação e o texto integral autorizado permanecem pendência técnica.

O cadastro mantém a classificação como hipótese acadêmica rastreável. Potência, circuitos, condutores e fontes devem ser dimensionados com os dados reais e a edição normativa aplicável.

## Prints solicitados e busca local

Foram localizadas as páginas 5, 8 e 10 dentro da Aula 8 e página 34 no PDF Aula_10_Dimensionamento_Condutores_3Q_2026.pdf. Renderizações novas: `fontes_aula8/Aula8_p05.png`, `fontes_aula8/Aula8_p08.png`, `fontes_aula8/Aula8_p10.png` e `fontes_aula8/Dimensionamento_p34.png`. B.3 está em `fontes_aula8/Aula8_p14.png` e `fontes_aula8/Aula8_p15.png`. São reproduções das páginas existentes, não anexos originais com timestamp.

Buscas recursivas no workspace e em C:/Users/Guilherme Oraggio/Downloads por variantes 22.14.36/22.15.33 (ponto, hífen, sublinhado e espaço) não localizaram arquivos desses prints de planta. Não afirmar que foram vistos ou que reproduzem o modelo. As quatro imagens referidas pelo usuário foram identificadas pelo conteúdo informado; os dois horários não foram encontrados no escopo local pesquisado.
