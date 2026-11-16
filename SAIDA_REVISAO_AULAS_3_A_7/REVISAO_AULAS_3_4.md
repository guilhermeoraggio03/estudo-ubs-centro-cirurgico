# Revisão arquitetônica — aulas 3 e 4

## Escopo e decisões

Estudo preliminar da hipótese anterior: APS, uma sala cirúrgica, duas posições de RPA e CME local; não se acrescentam UTI, pronto-socorro ou necrotério apenas para reproduzir exemplos da aula. A implantação horizontal mantém a proximidade funcional, mas exige atenção aos acessos e aos percursos. As aulas 3 pp. 6, 8, 15–16 e 19 pedem zoneamento, expansão, fluxos definidos, humanização e manutenção; a aula 4 pp. 14–16 e 20–25 pede vínculos proporcionais a urgência, frequência e risco e distingue acesso público e técnico. As páginas ilustradas 03/p008 e 04/p014 foram conferidas visualmente.

| Relação aplicada | Peso desejado | Evidência e limite |
|---|---:|---|
| Sala cirúrgica C10 ↔ RPA C11 | 3 | Ambas ligam à CR por D49/D50; percurso assistido em circulação compartilhada, não contiguidade comprovada independente. |
| CME limpa M01 ↔ C10 | 3 | D56 e D49 ligam à CR. Proximidade por corredor, sem afirmar barreira sanitária executiva. |
| Público C01/CP ↔ núcleo C10/CR | 0/X | Acesso previsto via preparo C05 e vestiário C06, com portas existentes; placas indicam ponto de controle, mas não implantam controle eletrônico ou garantem segurança. |
| Expurgo M03 ↔ espera C01 | 0/X | Acessos distintos D58/D30; conferir rotas externas, horários e acondicionamento na operação. |
| APS ↔ bloco cirúrgico | 2 | Acessos distintos e ligação funcional a pactuar; não se pressupõe um único corredor público/técnico exclusivo. |

Os pesos são prioridades do estudo, não verificação de atendimento. A inexistência de UTI impede aplicar literalmente o triângulo CC–UTI–CME. O esboço não comprova segregação física integral nem corrige cruzamentos externos: mapeamento do trajeto de maca, RSS e suprimentos, acondicionamento na origem e eventual temporização permanecem necessários (aula 4 pp. 20, 24 e 27–31). O controle de acesso deve preservar saída de emergência, livre trânsito assistido e compatibilidade com a operação clínica.

## Alterações propostas no modelo

- Superfície conceitual de cortina retrátil de privacidade no C11, representada fechada entre as duas macas; é separação visual, não parede nem isolamento de infecção. A superfície não detalha trilho, suportes, material ou procedimento de higienização. O grupo editável situa-se em x=18,55, y=16,00–18,10, z=0,30–2,20 m na base local. Macas ocupam x=17,00–17,90 e 19,20–20,10, ambas em y=16,00–18,10: afastamento horizontal ao plano 0,65 m de cada maca. Trilho, deslocamento da cortina, visibilidade da equipe, atendimento simultâneo e higienização requerem validação; esse cálculo não é certificação de afastamentos clínicos. Referência: aula 3 p. 8, aula 4 pp. 22–23 e 31.
- Quatro placas finas de orientação nos acessos APS, cirúrgico e entradas de paciente/equipe; nomes e conteúdo constam nos atributos dos grupos. São marcadores conceituais com texto 3D, sem fechadura, leitor ou bloqueio de vão. Dimensões 0,35 × 0,18 m, base a 1,50 m; localizar definitivamente após conferência da interface de parede e orientação, e especificar comunicação acessível. A placa de paciente fica afastada do vão D40 e a da equipe do D42, sem adição de barras no piso. Referências: aula 3 pp. 8 e 15; aula 4 pp. 22–23 e 31.
- A expansão é mantida como diretriz, sem desenhar área construída ou reservar terreno sobre uso existente sem levantamento. Setores de baixa densidade podem ser reestudados para futura ampliação do núcleo rígido, sujeitos a topografia, recuos, circulação e infraestrutura (aula 3 pp. 6, 8, 12 e aula 4 pp. 10–12). Manutenção técnica sem invadir ambientes críticos permanece objetivo não comprovado: não se adiciona pavimento intersticial artificial.

Coordenadas locais do JSON recebem translação de +5 m em X e +7 m em Y no modelo. A geometria nova é isolada em camada V03 e grupos, sem alteração voluntária de ambientes, portas, janelas, equipamentos, infraestrutura original ou áreas. O modelo foi executado, salvo em formato 2017 e reaberto no SketchUp 17.2.2555. A validação de reabertura registrou 46 ambientes, 118 equipamentos, 56 portas, 19 janelas, 84 pontos de infraestrutura, quadro de áreas inalterado e 17 cenas. A captura RPA_PRIVACIDADE_V03.png mostra a superfície entre as macas na cena de corte. A observação visual não comprova acesso assistencial, afastamentos clínicos, detalhamento construtivo nem higienização; permanecem sujeitos à validação pela equipe de projeto e operação.
