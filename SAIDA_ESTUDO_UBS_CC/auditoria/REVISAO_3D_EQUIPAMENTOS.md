# Revisão do mobiliário e equipamentos para o 3D

Fonte exclusiva de posições: programa_geometria.json atual. Não foram alteradas geometria ou rotinas Ruby. Auditoria de proporções e representação, sem certificação de fabricantes ou de circulação normativa.

## Inventário atual

118 registros:43 box,28 chair,19 sink,13 bed,7 turn,6 toilet,1 subspace e 1 focus. São 109 objetos físicos ou projeção técnica,7 reservas de giro,1 subárea e 1 foco suspenso. Não modelar 118 sólidos opacos: giro e subárea são grafismos opcionais de auditoria, e foco é elemento suspenso. O total de componentes pode continuar 118 se as reservas forem grupos vazios/contornos, preservando códigos.

46 ambientes e 56 aberturas;15 rotas. As seis portas antes conflitantes D12,D20,D22,D26,D29,D55 já são slide. A execução do checker com convenção exata dos arcos do renderer não identificou colisão física entre equipamentos, círculos de giro ou arcos atuais. Coordenadas locais recebem translação de implantação(5,7)m uma única vez.

## Modelos simplificados recomendados

| Família | Representação 3D adequada | Proporção e cuidado |
|---|---|---|
|Maca de exame/preparo/RPA|Estrutura metálica aberta,4pés/rodízios, colchão claro, encosto curto, grades baixas somente RPA|Manter footprint 0,80x 2,00;0,85x 2,10;0,90x 2,10m conforme código; altura 0,80m é plano superior do leito, não bloco cheio.|
|Mesa cirúrgica C10-MESA|Base central/pedestal, tampo segmentado estreito e colchão fino|0,65x 2,00m, tampo 0,85m. Não converter em cama de internação ou mesa maciça.|
|Equipo odontológico U10-OD|Cadeira reclinada com apoio cabeça, pedestal, pequeno braço/bandeja e refletor local|Envelope 1,00x 2,10m e altura referencial 0,85m. Detalhes devem caber na projeção; fabricante não escolhido.|
|Poltrona medicação U15-P1/P2|Assento, encosto reclinado e dois braços, base aberta|0,85x 1,40m, referência 0,80m. Distinguir de maca com silhueta de cadeira.|
|Cadeiras|Assento 0,45/0,48m,4pés finos e encosto|altura JSON0,45m é assento: encosto até cerca 0,85-0,90m como detalhe visual. Não extrudar cubo 0,45m como cadeira inteira. Manter implantação.|
|Mesas/postos/balcões|Tampo fino, pernas/painel lateral, vão inferior; trechos de atendimento acessível legíveis|0,75m até tampo. Bancada de serviço 0,85m. Não vedar o volume de aproximação com caixa opaca ao piso.|
|Bancadas box|Tampo, módulos inferiores discretos e rodapé recuado|Preservar 0,60/0,65m de profundidade e altura 0,85m; modular sem acrescentar obstáculos externos.|
|Lavatórios sink|Cuba côncava, torneira esquemática e suporte leve|Não criar armário sob lavatório acessível;altura 0,80/0,85m refere-se à borda/tampo. Compatibilização de infra posterior.|
|Tanques DML e despejo|Cuba profunda e torneira; separar duas cubas no símbolo 1,20x 0,60 quando nome indica despejo+lavatório|Preservar código e não confundir com lavatório clínico de mãos.|
|Bacias sanitárias|Base cerâmica, cuba/tampa e caixa acoplada simplificada quando couber|Footprint 0,42x 0,65m;altura 0,42m é assento. Barras finas são reserva visual; não alegar dimensionamento aprovado.|
|Armários/lockers/estantes|Corpo vertical com portas ou prateleiras abertas; linhas de subdivisão|Altura 1,80m conforme JSON. Estantes de farmácia 0,45x 3,60m devem ser fileira longitudinal, não pilar profundo.|
|Câmara rede de frio|Armário alto com porta, puxador e indicaçãoVACINA|0,80x 0,80x 1,80m, sem logotipo comercial. Não acrescentar freezer maior sem rever coordenadas.|
|Anestesia/monitor/bisturi/bombas|Carrinho de anestesia com tela e cilindro pequeno simbólico; monitor com tela sobre suporte; bisturi sobre carro; bombas em haste|Cada conjunto cabe na caixa atribuída. As alturas 1,30-1,50m são altura total do conjunto, não altura de um cubo desde o chão.|
|Carro emergência C11-EM|Carrinho com gavetas e desfibrilador/tela no tampo|0,70x 0,70x 1,00m é envelope esquemático. Não acrescentar saliência na rota livre.|
|Mesa instrumental|Bandeja inox sobre pés/rodízios, base aberta|0,60x 1,20m;altura 0,90m.|
|Lavadora/autoclave barreira|Gabinete inox, portas opostas claramente identificadas, frente de carga/descarga|1,20x 0,70x 1,60 e 1,40x 0,70x 1,60m. Cruzam divisória intencionalmente; não representar porta humana atravessando máquina.|
|Foco C10-FOCO|Disco/lóbulo leve, braço articulado e haste suspensa|Footprint 1x 1m é projeção,altura 2,70m é nível suspenso. Proibido extrudar torre opaca de 2,70m sobre mesa cirúrgica.|
|Compressor/vácuo T01|Reservatório horizontal/cilindro e conjunto motor sobre base|Cabe em 1,40x 1,80x 1,20m;porta abre para fora, sem invasão.|
|Gases T03|Conjunto de cilindros verticais presos a suporte em área reservada|Envelope 1,80x 2,80x 1,80m não é depósito fechado de um único bloco. Quantidade/dimensões reais pendentes.|
|turn/subspace|Contorno de piso em tag de auditoria, desligado em cenas de apresentação|Não criar laje elevada, cilindro amarelo ou parede adicional. Reservas de giro não são equipamentos físicos.|

Detalhes visuais acima são convenções de modelagem dentro dos envelopes, não compras/especificações. Usar componentes agrupados pelo código de origem, material fosco e pouco detalhe; conservar a contagem e a possibilidade de rastrear cada código. Não inventar marcas, doses, circuitos ou potência.

## Relações e sobreposições intencionais

C10-FOCO está sobre a mesa cirúrgica na projeção; isso é correto apenas com foco suspenso. U17-S é subárea sanitária contida em U17; não deve receber chão sobreposto opaco. M03-LAV cruza y 26,0..26,2 e M02-AUT cruza y 23,2..23,4 para representar barreiras. A geometria de parede ainda é conceitual nessas interfaces; marcar guarnição e abertura de equipamento em vez de esconder máquina atrás de parede opaca. D62 é pass-box para volumes, não porta pessoal.

As rotas centrais F01-F15 não interceptam caixas físicas atuais, exceto F09 que atravessa lavadora/autoclave como processo de material. Linhas livres não garantem envelope de maca em curva; não adicionar cilindros, cadeiras ou carrinhos decorativos nos corredoresCR2,40m,CS2,00m,CX2,00m ouUC2,40m. C06 tem faixa emL estreita junto a C07: preservar banco e lockers na faixa frontal e não preencher o braço de circulação com bancadas adicionais.

## Limites encontrados

U11 possui apenas mesa coletiva, sem cadeiras no inventário. C01/U01 reservam espaço para cadeiras de rodas sem objeto correspondente. Não preencher reservas com assentos extras para melhorar render. U06 possui maca genérica, sem biombo; não confundir a presença de uma cama com detalhamento ginecológico. Os suportes deinfusão/monitor RPA não possuem registros separados: não anunciar inventário clínico completo do 3D. Equipamentos de infraestrutura (84pontos) e mobiliário são coleções distintas e não devem ser duplicados como 118+84caixas.

A altura JSON deve ser interpretada por família: assento/tampo/leito versus altura total ou nível suspenso. Se o gerador atual aplicar altura como extrusão uniforme em todos os registros, o resultado parecerá bloco de estudo, não mobiliário pronto. Esta é a principal recomendação para elevar a legibilidade do 3D sem alterar plantas.

## Relação completa por ambiente

|Ambiente|Código|Item|Envelope LxP x referência vertical(m)|Tipo JSON|
|---|---|---|---|---|
|U05|U05-M|Maca de exame|0.80x 2.00x 0.800|bed|
|U05|U05-D|Mesa atendimento|1.40x 0.70x 0.750|box|
|U05|U05-S0|Cadeira|0.45x 0.45x 0.450|chair|
|U05|U05-S1|Cadeira|0.45x 0.45x 0.450|chair|
|U05|U05-L|Lavatório|0.60x 0.50x 0.850|sink|
|U06|U06-M|Maca de exame|0.80x 2.00x 0.800|bed|
|U06|U06-D|Mesa atendimento|1.40x 0.70x 0.750|box|
|U06|U06-S0|Cadeira|0.45x 0.45x 0.450|chair|
|U06|U06-S1|Cadeira|0.45x 0.45x 0.450|chair|
|U06|U06-L|Lavatório|0.60x 0.50x 0.850|sink|
|U09|U09-M|Maca de exame|0.80x 2.00x 0.800|bed|
|U09|U09-D|Mesa atendimento|1.40x 0.70x 0.750|box|
|U09|U09-S0|Cadeira|0.45x 0.45x 0.450|chair|
|U09|U09-S1|Cadeira|0.45x 0.45x 0.450|chair|
|U09|U09-L|Lavatório|0.60x 0.50x 0.850|sink|
|U12|U12-M|Maca de exame|0.80x 2.00x 0.800|bed|
|U12|U12-D|Mesa atendimento|1.40x 0.70x 0.750|box|
|U12|U12-S0|Cadeira|0.45x 0.45x 0.450|chair|
|U12|U12-S1|Cadeira|0.45x 0.45x 0.450|chair|
|U12|U12-L|Lavatório|0.60x 0.50x 0.850|sink|
|U14|U14-M|Maca de exame|0.80x 2.00x 0.800|bed|
|U14|U14-D|Mesa atendimento|1.40x 0.70x 0.750|box|
|U14|U14-S0|Cadeira|0.45x 0.45x 0.450|chair|
|U14|U14-S1|Cadeira|0.45x 0.45x 0.450|chair|
|U14|U14-L|Lavatório|0.60x 0.50x 0.850|sink|
|C02|C02-M|Maca de exame|0.80x 2.00x 0.800|bed|
|C02|C02-D|Mesa atendimento|1.40x 0.70x 0.750|box|
|C02|C02-S0|Cadeira|0.45x 0.45x 0.450|chair|
|C02|C02-S1|Cadeira|0.45x 0.45x 0.450|chair|
|C02|C02-L|Lavatório|0.60x 0.50x 0.850|sink|
|U03|U03-B|Bacia e barras reserva|0.42x 0.65x 0.420|toilet|
|U03|U03-L|Lavatório acessível|0.50x 0.45x 0.800|sink|
|U03|U03-G|Giro reservado Ø1,50m; não comprova transferência|1.50x 1.50x 0.015|turn|
|U04|U04-B|Bacia e barras reserva|0.42x 0.65x 0.420|toilet|
|U04|U04-L|Lavatório acessível|0.50x 0.45x 0.800|sink|
|U04|U04-G|Giro reservado Ø1,50m; não comprova transferência|1.50x 1.50x 0.015|turn|
|U07|U07-B|Bacia e barras reserva|0.42x 0.65x 0.420|toilet|
|U07|U07-L|Lavatório acessível|0.45x 0.40x 0.800|sink|
|U07|U07-G|Giro reservado Ø1,50m; não comprova transferência|1.50x 1.50x 0.015|turn|
|C03|C03-B|Bacia e barras reserva|0.42x 0.65x 0.420|toilet|
|C03|C03-L|Lavatório acessível|0.50x 0.45x 0.800|sink|
|C03|C03-G|Giro reservado Ø1,50m; não comprova transferência|1.50x 1.50x 0.015|turn|
|C07|C07-B|Bacia e barras reserva|0.42x 0.65x 0.420|toilet|
|C07|C07-L|Lavatório acessível|0.45x 0.40x 0.800|sink|
|C07|C07-G|Giro reservado Ø1,50m; não comprova transferência|1.50x 1.50x 0.015|turn|
|U01|U01-A1|Assento espera|0.48x 0.48x 0.450|chair|
|U01|U01-A2|Assento espera|0.48x 0.48x 0.450|chair|
|U01|U01-A3|Assento espera|0.48x 0.48x 0.450|chair|
|U01|U01-A4|Assento espera|0.48x 0.48x 0.450|chair|
|U01|U01-A5|Assento espera|0.48x 0.48x 0.450|chair|
|U01|U01-A6|Assento espera|0.48x 0.48x 0.450|chair|
|U01|U01-A7|Assento espera|0.48x 0.48x 0.450|chair|
|U01|U01-A8|Assento espera|0.48x 0.48x 0.450|chair|
|C01|C01-A1|Assento espera|0.48x 0.48x 0.450|chair|
|C01|C01-A2|Assento espera|0.48x 0.48x 0.450|chair|
|C01|C01-A3|Assento espera|0.48x 0.48x 0.450|chair|
|C01|C01-A4|Assento espera|0.48x 0.48x 0.450|chair|
|C01|C01-A5|Assento espera|0.48x 0.48x 0.450|chair|
|C01|C01-A6|Assento espera|0.48x 0.48x 0.450|chair|
|C01|C01-A7|Assento espera|0.48x 0.48x 0.450|chair|
|C01|C01-A8|Assento espera|0.48x 0.48x 0.450|chair|
|U01|U01-BAL|Balcão recepção com trecho acessível|1.40x 0.65x 0.750|box|
|C01|C01-BAL|Balcão / mesa administrativa|1.60x 0.70x 0.750|box|
|C04|C04-BAL|Balcão / mesa administrativa|1.60x 0.70x 0.750|box|
|U16|U16-BAL|Balcão / mesa administrativa|1.60x 0.70x 0.750|box|
|U10|U10-OD|Equipo odontológico|1.00x 2.10x 0.850|bed|
|U10|U10-B|Bancada odontologia|2.50x 0.60x 0.850|box|
|U13|U13-BC|Bancada / apoio conforme programa|2.50x 0.60x 0.850|box|
|U15|U15-BC|Bancada / apoio conforme programa|2.50x 0.60x 0.850|box|
|U19|U19-BC|Bancada / apoio conforme programa|2.50x 0.60x 0.850|box|
|U08|U08-BC|Bancada / apoio conforme programa|2.00x 0.60x 0.850|box|
|U18|U18-BC|Bancada / apoio conforme programa|2.50x 0.60x 0.850|box|
|C12|C12-BC|Bancada / apoio conforme programa|2.50x 0.60x 0.850|box|
|C13|C13-BC|Bancada / apoio conforme programa|2.50x 0.60x 0.850|box|
|M01|M01-BC|Bancada / apoio conforme programa|2.50x 0.60x 0.850|box|
|M02|M02-BC|Bancada / apoio conforme programa|2.50x 0.60x 0.850|box|
|M03|M03-BC|Bancada / apoio conforme programa|2.50x 0.60x 0.850|box|
|C08|C08-BC|Bancada / apoio conforme programa|2.50x 0.60x 0.850|box|
|U13|U13-F|Câmara rede de frio; fabricante pendente|0.80x 0.80x 1.800|box|
|U19|U19-ES|Estantes farmácia|0.45x 3.60x 1.800|box|
|U15|U15-P1|Poltrona medicação|0.85x 1.40x 0.800|bed|
|U15|U15-P2|Poltrona medicação|0.85x 1.40x 0.800|bed|
|U11|U11-T|Mesa coletiva|2.50x 1.20x 0.750|box|
|U17|U17-S|Reserva sanitário acessível APS (subárea incluída)|2.40x 2.20x 0.020|subspace|
|U17|U17-B|Bacia sanitário equipe|0.42x 0.65x 0.420|toilet|
|U17|U17-L|Lavatório sanitário equipe|0.55x 0.50x 0.800|sink|
|U17|U17-G|Giro reservado equipe|1.50x 1.50x 0.015|turn|
|U17|U17-ARM|Armário vestuário|0.50x 0.80x 1.800|box|
|U18|U18-M|Mesa copa|1.50x 0.80x 0.750|box|
|C05|C05-M|Maca preparo|0.85x 2.10x 0.800|bed|
|C05|C05-L|Lavatório preparo|0.60x 0.50x 0.850|sink|
|C06|C06-ARM|Lockers barreira|0.60x 0.80x 1.800|box|
|C06|C06-BAN|Banco de troca|0.45x 0.80x 0.450|box|
|C06|C07-G2|Giro reservado na entrada barreira|1.50x 1.50x 0.015|turn|
|C08|C08-AN|Guarda de carro anestesia|0.90x 1.10x 1.400|box|
|C09|C09-ESC|Escovação duas torneiras|2.00x 0.60x 0.900|sink|
|C10|C10-MESA|Mesa cirúrgica|0.65x 2.00x 0.850|bed|
|C10|C10-AN|Aparelho de anestesia|0.80x 0.80x 1.400|box|
|C10|C10-MON|Monitor multiparamétrico|0.50x 0.50x 1.300|box|
|C10|C10-BIS|Bisturi elétrico|0.60x 0.60x 0.900|box|
|C10|C10-INST|Mesa instrumental|0.60x 1.20x 0.900|box|
|C10|C10-BOM|Bombas infusão/seringa em suporte|0.40x 0.40x 1.500|box|
|C10|C10-FOCO|Projeção foco cirúrgico|1.00x 1.00x 2.700|focus|
|C11|C11-M1|Maca RPA 1|0.90x 2.10x 0.800|bed|
|C11|C11-M2|Maca RPA 2|0.90x 2.10x 0.800|bed|
|C11|C11-POSTO|Posto enfermagem com visão das 2 macas|1.60x 0.70x 0.750|box|
|C11|C11-EM|Carro emergência; desfibrilador|0.70x 0.70x 1.000|box|
|C11|C11-L|Lavatório RPA|0.60x 0.50x 0.850|sink|
|M03|M03-LAV|Lavadora barreira proposta; validar fabricante|1.20x 0.70x 1.600|box|
|M02|M02-AUT|Autoclave barreira proposta; validar fabricante|1.40x 0.70x 1.600|box|
|M01|M01-EST|Estantes esterilizado|2.40x 0.45x 1.800|box|
|M02|M02-PRE|Preparo/selagem|1.50x 0.65x 0.850|box|
|T01|T01-CP|Compressor/vácuo odontológico reserva|1.40x 1.80x 1.200|box|
|T03|T03-GAS|Reserva equipamentos gases; sem distâncias aprovadas|1.80x 2.80x 1.800|box|
|U20|U20-TQ|Tanque DML|0.65x 0.65x 0.850|sink|
|C13|C13-TQ|Tanque DML|0.65x 0.65x 0.850|sink|
|U08|U08-DS|Pia de despejo e lavatório separados|1.20x 0.60x 0.850|sink|
|C12|C12-DS|Pia de despejo e lavatório separados|1.20x 0.60x 0.850|sink|

SHA256 JSON examinado: d 9efb 5b 60f 12d 81d 7873e 6e 64961cb 34b 6ae 69dc 94b 64913f 6ed 8c 62f 2603c 8a
