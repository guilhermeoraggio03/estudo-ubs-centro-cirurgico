# Revisão visual independente do 3D final

## Método e procedência

As oito imagens 08 a 15 foram abertas individualmente com view_image e inspecionadas visualmente, incluindo equipamentos e interfaces de circulação. Não se inferiu aprovação visual apenas de tamanho de arquivo, histogramas ou sucesso de exportação. Nenhum modelo foi editado nesta revisão.

Os arquivos são capturas reais do SketchUp 2017 reaberto, com recorte da interface, conforme PROCEDENCIA_VISTAS_3D.json. Não são exports nativos de lote: a instabilidade do exportador foi contornada com captura da aplicação. Todas as oito imagens abrem normalmente; dimensões e SHA256 conferem com a procedência. As vistas 08-11 têm 1616x 893px,12-15 têm 1616x 929px. O recorte foi cotejado pixel a pixel com a captura integral correspondente; resultado registrado na tabela.

## Resultado visual por vista

| Vista | Observação objetiva | Resultado |
|---|---|---|
|08 Exterior geral|Dois pavilhões completos, coberturas contínuas com platibandas, entradas e marquise frontal legíveis, volumes técnicos e reserva de gases externos visíveis. Modelo inteiro cabe no quadro, sem parede ou cobertura faltante aparente.|Sem bloqueio visual.|
|09 Fachadas/acessos|Ângulo complementar mostra identificaçãoAPS/cirurgia, vãos externos, portas de entrada, janelas e marquise. Pavimento e terreno aparecem completos. Nenhuma fachada está totalmente obstruída por vegetação.|Sem bloqueio visual.|
|10 Serviço/CME/técnicas|Fundos e laterais mostram acessos de serviço, saídas e abrigos, cobertura dos volumes principais e reserva de gases. A cena não demonstra por si só detalhamento de rota protegida ou dimensões de operação.|Sem bloqueio visual; limites técnicos preservados.|
|11 Interior sem cobertura|Visão geral reconhecível dos dois pavilhões, paredes completas e distribuição de ambientes. A ausência de cobertura é estado de visualização; as coberturas existem nas vistas 08-10. Paredes altas ocultam parte do mobiliário, esperado nesta cena geral.|Sem bloqueio visual.|
|12 Cirurgia/RPA/CME|Ampliação mostra duas macas RPA, posto, cirurgia com mesa e foco, apoios e sequência CME. Recorte corta ambientes vizinhos nos limites da tela, mas o núcleo de interesse permanece dentro doquadro.|Legível; crop contextual intencional.|
|13 Cirurgia corte 1,10m|Mesa cirúrgica segmentada, foco suspenso, monitor/suportes, carros e mesa instrumental são reconhecíveis e posicionados dentro da sala. Portas estão visíveis e o corredor não recebeu equipamentos decorativos. Não há mesa ou carro atravessando parede aparente.|Sem bloqueio visual.|
|14 RPA corte 1,10m|Duas macas com grades e travesseiros, mesa/posto, carro e lavatório legíveis. Há espaço aparente de circulação na frente das macas. O vestiário em L e sanitário próximo são compreensíveis.|Sem bloqueio visual; não certifica giro real de maca.|
|15 CME corte 1,10m|Três zonas verdes, bancadas, estantes e duas máquinas de barreira reconhecíveis. Máquinas cruzam as interfaces entre zonas intencionalmente. Os equipamentos não aparecem como blocos perdidos fora de ambiente.|Sem bloqueio visual; instalação/selagem técnica continua pendente.|

## Interpretação dos cortes e limitações

Nas vistas 13,14 e 15 as paredes são apresentadas somente até 1,10m para leitura do mobiliário. Portas, janelas, máquinas e equipamentos mais altos podem ficar acima da faixa de parede visível; isso não significa que as paredes físicas tenham 1,10m nem que haja furos acidentais. Nas demais vistas a configuração física de paredes é 3,80m, informada pelo autor e visualmente representada. Não transformar as imagens cortadas em promessa de ausência de barreiras sanitárias.

O mobiliário é simplificado, mas agora distinguível de caixas genéricas: camas têm estrutura e colchão, cadeiras têm encosto, bancadas têm tampos/pernas, cubas são côncavas, equipamentos têm carros/telas e o foco é suspenso. Não há objeto decorativo evidente ocupando os principais eixos de circulação. Não observei extrusão do foco até o piso nem cilindros de giro sólidos bloqueando ambientes.

Persistem limites de apresentação: pequenos textos/anotações residuais no terreno em algumas vistas externas; enquadramentos gerais não mostram todo equipamento por oclusão natural das paredes; máquinas CME e gases são genéricas. São detalhes que não impedem a leitura do conjunto, e não constituem verificação de projeto executivo, filtragem/HVAC, elétrica, gases, transferências sanitárias ou acessibilidade. Não identifiquei defeito visual bloqueante nas oito imagens entregues.

## Verificação dos arquivos

|Arquivo|Dimensões|SHA corresponde|Recorte coincide com captura|
|---|---|---|---|
|08_3D_EXTERIOR_GERAL.png|1616x 893|sim|sim|
|09_3D_FACHADAS_ACESSOS.png|1616x 893|sim|sim|
|10_3D_SERVICO_CME_TECNICAS.png|1616x 893|sim|sim|
|11_3D_INTERIOR_SEM_COBERTURA.png|1616x 893|sim|sim|
|12_3D_CIRURGIA_RPA_CME.png|1616x 929|sim|sim|
|13_3D_CIRURGIA_CORTE_110.png|1616x 929|sim|sim|
|14_3D_RPA_CORTE_110.png|1616x 929|sim|sim|
|15_3D_CME_CORTE_110.png|1616x 929|sim|sim|

## Última rechecagem - travessas inferiores removidas

Após a correção das molduras, as novas imagens 13 e14 foram novamente abertas individualmente com view_image. Nos acessos visíveis da cirurgia e RPA, as molduras agora mostram montantes e travessa superior sem barra escura atravessando o piso. As folhas abertas e equipamentos permanecem legíveis; não surgiu clipping grave ou deslocamento de mobiliário. Os cortes a 1,10m continuam exclusivamente recurso visual.

O autor informa remoção de 51travessas inferiores e relatório de 0restantes, com 6peitoris confinados à espessura 0,20m. Minha verificação visual confirma a condição nos vãos observáveis de 13/14; os totais de peças são resultado da validação de código/modelo do autor, não contagem por imagem. Não se declara acessibilidade integral, ausência de todo desnível ou conformidade executiva a partir dessa revisão.

As oito vistas 08-15 refeitas tiveram hashes novamente cotejados com PROCEDENCIA_VISTAS_3D.json e recortes comparados pixel a pixel com as capturas integrais: 8/8 hashes e 8/8 recortes coincidem. Esse estado substitui a captura anterior. Não encontrei defeito visual bloqueante novo.

Hashes finais das vistas:

- 08_3D_EXTERIOR_GERAL.png: b8af20f1beeccd53c690ece15db84dc9aec788a3d3dd792dc4805c7728989f1e
- 09_3D_FACHADAS_ACESSOS.png: 326f019ac656e46e0c0add1de2a6ac7e0848aa806b3cdd8ac3f19e9ab606db22
- 10_3D_SERVICO_CME_TECNICAS.png: 94f515bb8fa9430de103299e7ec324ff9c475c5356c31ce4d074ffe560b20ba7
- 11_3D_INTERIOR_SEM_COBERTURA.png: 122d6b50d4eabe3bf9f9a9a22b966a2660fcee601b987da2f4bdfe00ba431194
- 12_3D_CIRURGIA_RPA_CME.png: c0dbce95a1a4542c961a915a84047181cca72448482116acae1e82a802e02b02
- 13_3D_CIRURGIA_CORTE_110.png: 91e0739d6742150940d8876909255b6e37e59520999e2fb952f0aee0d7e60c97
- 14_3D_RPA_CORTE_110.png: a8021dfe4b282f79cbda4fd9ed9ffa6ae9b8a7c861543c46b10a9e20fdec6e71
- 15_3D_CME_CORTE_110.png: fb946e2ef6b93d219803180100fd76572cb34e0e93d140a6fbaaba08f25e9bf4
