# Auditoria final da entrega

Estudo preliminar arquitetônico original H-A1, desenvolvido com três agentes Sol/Terra e modelado no SketchUp Make 2017, versão 17.2.2555 / Ruby 2.2.4. O usuário delegou a decisão de escopo. Adotaram-se APS baseada na UBS Porte I, uma sala cirúrgica, duas posições RPA e CME local proposta, sem enquadramento sanitário aprovado.

## Entregas e verificações efetivamente realizadas

| Entrega | Evidência e resultado |
|---|---|
| Modelo editável | `modelo/UBS_CC_HA1_SketchUp2017.skp`, criado na aplicação e reaberto a partir da pasta de entrega, inclusive no caminho com caracteres Unicode. |
| Organização | Uma raiz de projeto, grupos nomeados por ambiente, paredes, folhas, janelas, equipamentos, reservas, cotas, fluxos e implantação; sete cenas. Metros e duas casas decimais. Paredes principais com 0,20 m; paredes altas e coberturas reservadas em camadas próprias. |
| Conferência nativa | 46 ambientes, 118 equipamentos/objetos de reserva, 56 portas/aberturas e 84 pontos de infraestrutura. Áreas dos pisos medidas no SketchUp e reconciliadas individualmente com o programa. Nenhuma aresta de comprimento nulo na verificação após correção inicial. Ver `modelo/VALIDACAO_REABERTURA.json`. |
| Programa | CSV, JSON e `PROGRAMA_E_RASTREABILIDADE.xlsx`, com oito abas. Excel recalculou 51 fórmulas; cache reaberto sem erros. Quantidades, dimensões, áreas, funções, equipamentos, acessos e fontes associados a códigos. |
| Pranchas | Caderno PDF de cinco páginas: implantação/planta, dois mapas de fluxos, ampliação CC/CME e partidos/adjacências. PDFs, PNGs e SVGs individuais conferidos. P01 em A1 a 1:100; P03 em A1 a 1:50, impressão sem ajuste de escala. |
| Alternativas editáveis | SVGs das pranchas e `pranchas/BASE_EDITAVEL.dxf`, base conceitual suplementar; o SKP é o modelo arquitetônico principal. |
| Evidências visuais | Cinco capturas reais da janela do modelo aberto em `modelo/evidencias/`: planta geral, ampliação cirúrgica, volumetria, fluxos e reservas de infraestrutura. |
| Preservação | 29 arquivos do ZIP conferidos por caminho e SHA-256, sem divergência. O RBZ adicional da raiz foi preservado; 30 arquivos originais locais contando esse plugin. O texto temporário de extração não é original. |

As pranchas vetoriais foram geradas da mesma base geométrica JSON do modelo, e não são exportações do SketchUp. O exportador automático de PNG do SketchUp 2017 apresentou artefatos e um BugSplat; o arquivo salvo foi recuperado e reaberto. Os exports intermediários incorretos foram removidos da pasta de entrega. As capturas reais substituem essa evidência nativa; PDF/PNG das pranchas permanecem íntegros.

## Reconciliação das áreas

| Categoria | m² |
|---|---:|
| Útil de ambientes nos pavilhões | 633,38 |
| Circulações internas | 208,80 |
| Paredes e resíduos geométricos internos | 103,22 |
| Bruta dos dois pavilhões | **945,40** |
| Bruta dos apoios externos T01/T02 | 24,32 |
| Edificada sem marquises | **969,72** |
| Marquises/passarelas reservadas | 130,36 |
| Cobertura hipotética total | **1.100,08** |
| Terreno hipotético | 2.025,00 |
| Área não coberta resultante, sem classificação de permeabilidade | 924,92 |

A reserva de expansão de 48,00 m² e a plataforma de gases de 10,00 m² são parcelas externas, sem soma adicional à área do terreno. A soma nativa de 871,22 m² corresponde aos 46 polígonos: inclui circulação e reservas externas, exclui paredes e não equivale à área útil assistencial nem à área construída. A representação externa foi aproximada ao piso interno, sem degrau intencional; as microdiferenças gráficas de 1–2 mm evitam faces sobrepostas. Cotas reais, drenagem e rotas exteriores dependem de levantamento.

## Auditoria visual e funcional

Foram revistos portas e varreduras, aproximação por maca, rotas indicadas, círculos de giro reservados, implantação, separação de acesso público/cirúrgico/serviço, equipamentos principais, interfaces CME, cotas e totais. Os conflitos encontrados foram corrigidos: entrada APS passou a ocorrer pelo vestíbulo; remoção foi desviada das macas; equipamentos e giros sanitários foram reposicionados; seis portas passaram a correr (D12/D20/D22/D26/D29/D55); aberturas técnicas e foco foram corrigidos para divisão numérica real no Ruby; identificações da barreira e sanitários foram reposicionadas.

Na RPA, as duas macas de 0,90 × 2,10 m estão separadas por 1,30 m; a primeira fica a 0,80 m da parede lateral; há faixa de manobra aos pés. A sala cirúrgica tem 5,80 × 6,00 m e 34,80 m², com uma mesa e apoios principais representados. As circulações restrita e de contaminados têm larguras propostas de 2,40 e 2,00 m. Esses valores não comprovam conformidade integral de manobra, atividade clínica, equipamentos ou acessibilidade.

Na CME, passagem por lavadora e autoclave de barreira é hipótese de equipamento, não circulação de pessoas. D62 é caixa de transferência intertravada proposta, somente para volumes. D45/D61 são saídas de emergência propostas, sem entrada cotidiana. Os percursos externos de materiais limpos fechados, contaminados e resíduos incluem pontos controlados e janelas operacionais; não se declara segregação física absoluta. A remoção excepcional de corpo usa a rota clínica reservada, sujeita a protocolo, sem necrotério próprio. As relações da matriz cujos setores não existem em A são marcadas inaplicáveis, sem substituir UTI adjacente por retaguarda externa.

## Limites que permanecem

O serviço cirúrgico, anestesia, seleção/alta, produtividade, equipe, retaguarda e transporte não foram definidos por dados clínicos. CME exige produção, instrumental, fabricantes, validação de processo, manutenção e parecer sanitário. Equipamentos são volumes referenciais, sem modelos comerciais confirmados. Infraestrutura é reserva conceitual: não há quadro definitivo de cargas, potência, proteção, bitola, autonomia, pressão, vazão ou dimensionamento HVAC/gases. Classificação dos locais médicos, necessidade de IT médico e equipotencialização permanecem para equipe clínica e engenharia.

Terreno real, cidade/UF, topografia, orientação solar, rede assistencial, recuos, estacionamento/vagas acessíveis, manobra de ambulância, acessos, perímetro, drenagem, incêndio e paisagismo não foram aprovados ou dimensionados integralmente. A implantação de 45 × 45 m é hipótese; os 35 × 40 m são sugestão da referência, não fato do empreendimento. A reserva de expansão não comprova possibilidade legal de ampliar.

A pesquisa normativa consta de `auditoria/NORMAS_VERIFICADAS.md`, com fontes primárias e itens consultados. O acervo RDC 50 é histórico; alterações e normas correlatas foram pesquisadas. Não se obteve confirmação inequívoca da edição vigente nem texto integral das NBR 13534, 12188 e 7256. Não se afirma conformidade global, aprovação, enquadramento CNES ou licenciamento. O estudo deverá ser revisto e assinado por profissionais habilitados antes de aprovação ou obra.

As leituras, limites e referências por página/aba/célula estão em `auditoria/LEITURA_AULAS.md`, `auditoria/LEITURA_PROGRAMA_FONTES.md`, `auditoria/NORMAS_VERIFICADAS.md`, `auditoria/PRESERVACAO_E_FERRAMENTAS.md` e nas revisões independentes. A inspeção visual integral das aulas foi registrada em 332 páginas. A RDC foi extraída integralmente e as páginas/tabelas prioritárias foram conferidas; não se declara leitura visual detalhada de todas as suas tabelas.
