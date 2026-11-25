# Auditoria dos fluxos V07

O estudo representa 26 percursos em coordenadas locais. A classificação segue as sete categorias da Aula 4, páginas 20–27 do PDF. As categorias descrevem quem ou o que circula. Os perfis APS, CIR, EQP, LIM, SUJ e APO agrupam a apresentação dos eixos.

| Categoria da Aula 4 | Aplicação no estudo |
|---|---|
| 1 · Paciente externo | F01, F16–F18, F20–F22 e F23. |
| 2 · Paciente interno e transporte assistido | F02, F03, F03A, F03B, F08 e F15, incluindo paciente em procedimento ou recuperação de curta permanência. |
| 3 · Acompanhantes e visitantes | F12. |
| 4 · Corpo clínico e funcionários | F04, F13 e F24. |
| 5 · Suprimentos e materiais limpos | F05 e F11. F09 representa o ciclo de carga em barreiras até material esterilizado. |
| 6 · Resíduos e materiais contaminados | F06 e F10 levam instrumental usado a M03. F07 e F14 entregam RSS em T02. |
| 7 · Remoção após óbito | F19, cenário eventual condicionado de C11 ao embarque leste. |

## Correções dos percursos

- F01 e F16 incluem atendimento junto ao balcão U01. F16 chega à escuta U12 pelo lado livre das cadeiras e segue até U05. F01 chega à área livre ao lado do posto de vacinação. F17 e F18 saem por U01 a partir dos pontos de atendimento. F20–F22 detalham os percursos de farmácia, curativos e medicação/coleta.
- F02 e F15 passam pelo balcão no C01 e pela troca em C05. F23 documenta a avaliação ambulatorial em C02 anterior ao caso programado de F02. F12 usa o balcão e segue aos assentos em C01. F03A e F03B complementam F03 com manobras nas duas baias da RPA.
- F04 entra no CB e passa por CE5 e CE9 antes de entrar em C10. A parada de escovação fica junto à face de uso da cuba CE9-L1. F05 segue de M01 a C10 por D56/D48/D49N. F06 sai por CT/D76 e entra em M03 pelo centro de D58. F24 explicita o uso de D58 pela equipe dedicada, condicionado à definição da paramentação e à separação operacional dos acessos.
- F07 segue da posição de coleta em C12 à faixa de serviço leste. O eixo usa x = 35,30 m junto ao jardim e chega ao interior de T02. F10 e F14 conectam U14 ao apoio de utilidades U08 e ao pátio norte. O acondicionamento se inicia no local de geração. F10 chega a D58 pelo centro do vão. F14 passa a sul do canteiro norte e chega ao abrigo. F11 usa a galeria ML e chega ao almoxarifado U21. F09 identifica as duas passagens exclusivas de material nos equipamentos de barreira, ainda sujeitos à validação de fabricante e de instalação.
- F13 usa o acesso independente D74. O giro e reposicionamento do C14-IT permite chegar às frentes dos quadros IT e QN. Há 1,32 m entre o gabinete IT e a parede leste em planta. A área de inspeção efetiva depende dos equipamentos e de suas folhas. Em U14, a cadeira U14-S0 foi deslocada 0,18 m para sul e permanece a 0,02 m da mesa vizinha em projeção. A posição ensaiada corresponde à cadeira recolhida.
- F19 usa o eixo físico de F08 por D35, com equipe acompanhante, cobertura opaca e bloqueio de CP, do embarque e das linhas de visão. O programa carece de necrotério e de acesso privativo de remoção. A hipótese depende de procedimento institucional, avaliação sanitária e validação da privacidade no local. Se o uso exclusivo de CP/D35 for inviável, o cenário exige outra solução de remoção.

## Ensaios em planta

FOLGAS_FLUXOS_V07.csv registra a menor distância às paredes, ao mobiliário, às folhas abertas e ao paisagismo, com a posição do ponto restritivo. Os 25 eixos físicos comportam o envelope didático centrado de 0,60 m. As menores folgas são 0,305 m na região de D10 e 0,309 m em D21. A avaliação de largura regulamentar, acessibilidade, cargas móveis ou giro de cadeira de rodas exige verificações próprias. Portas de giro foram representadas abertas. Canteiros e troncos foram reconstruídos a partir de V06/modelar.rb e finalizar_3d.rb. Desníveis, piso, galhos, cobertura e condições de campo ainda requerem confirmação. FOLGAS_EIXOS_HERDADOS_V06.csv registra a situação anterior, inclusive as folgas de 0,10 m na aproximação da escuta e de 0,178 m na passagem descentrada de D58.

ENSAIO_MACA.json e ENSAIO_MACA.csv verificam maca de 0,70 × 2,00 m com margem de 0,07 m, centros espaçados em até 0,04 m e orientações a cada 5°. Os casos F02 a partir de C05, F03, F03A, F03B e F08 passaram. ENSAIO_MACA_CONTINUO.json e o CSV correspondente impõem continuidade dos ângulos nos percursos de C05 até cada baia da RPA via mesa cirúrgica e de cada baia até o embarque. Os quatro casos passaram, com orientação paralela à maca da RPA na chegada e na partida nas duas baias. As projeções dos pedestais baixos entram no ensaio. As réguas de cabeceira apoiadas em cota de 1,24 m ficam acima da faixa de colisão usada. A admissão anterior à troca em F02 representa acesso ambulante no caso tratado. A transferência assistida e as interferências de equipe, cabos, tubos e apoios móveis exigem validação em uso.

## Conflitos e controles

CONFLITOS_FLUXOS_V07.csv registra 76 pares com contato geométrico. São 59 coincidências parciais ou integrais de eixo, 13 cruzamentos ou contatos pontuais e quatro proximidades entre envelopes de 0,60 m sem interseção de eixos. Um par pode compartilhar um segmento e cruzar em outro ponto. As geometrias constam também em CONFLITOS_FLUXOS_V07.geojson no referencial local. MAPA_CONFLITOS_V07.pdf localiza os pontos prioritários. A criticidade depende das categorias e das condições de operação.

- Na APS, F10/F14 compartilham trechos de F16, F17, F21 e F22 e chegam próximos de F01/F18. A coleta em recipiente e carro fechados só se inicia dentro de janela com circulação pública temporariamente interrompida.
- No pátio norte, F10/F14 cruzam F11, e F04 cruza F06 perto de D61. D58 é compartilhada por F06/F10 e F24. Reservar janelas distintas de coleta, entrega limpa e passagem de equipe.
- C09 e o acesso de pacientes a C10 recebem F05 além dos percursos de maca. A entrega fechada ocupa o trecho somente fora das manobras de pacientes. F08 tem prioridade em CP e no embarque. F19 exige exclusividade e privacidade no mesmo trecho.
- F12 compartilha a chegada e o balcão com pacientes. O acompanhante permanece na espera e D31 fica sob controle de acesso. Em T02, programar a entrega de F07/F14 e coordenar a travessia da faixa de serviço com F13.

