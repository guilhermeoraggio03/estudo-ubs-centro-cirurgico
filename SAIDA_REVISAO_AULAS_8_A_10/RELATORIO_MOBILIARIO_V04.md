# Mobiliário complementar V04

## Fechamento da revisão

O resultado final contém **30 grupos novos de mobiliário**: 22 da proposta inicial descrita abaixo, uma cadeira da recepção APS e sete cadeiras de postos (cinco consultórios APS, pré-anestesia C02 e recepção cirúrgica C01). Dos 118 registros legados, cinco assentos da espera APS foram retirados de uso e arquivados; permanecem 113 registros legados ativos. Assim, há **143 registros ativos** no total, incluindo reservas legadas e mobiliário; esse número não representa 143 equipamentos médicos. A espera APS passou de oito para três assentos, e a espera cirúrgica mantém oito. A verificação visual final está em `AUDITORIA_VISUAL_FINAL_V04.md`.

O resultado de 22 objetos apresentado a seguir refere-se à etapa inicial e é mantido como histórico.

O levantamento considerou os 46 ambientes, os 118 objetos existentes, 56 portas e os 15 eixos de fluxo registrados no JSON V02. A proposta mantém os mobiliários e equipamentos existentes; inclui somente objetos funcionais posicionados com geometria demonstrável. Os itens são hipóteses para validação pela equipe e não são especificações de compra.

As projeções foram verificadas com Shapely dentro dos polígonos dos ambientes, com 10 cm de afastamento das projeções existentes e novas, exclusão circular conservadora ao redor das portas (raio igual ao vão mais 10 cm), e faixa de 1,20 m centrada nos fluxos desenhados. Não houve exceções de colisão nem sobreposição vertical. A verificação não demonstra conformidade das áreas de trabalho, transferência, giro ou manutenção; eixos registrados não representam todas as possíveis rotas. Portas deslizantes também foram submetidas ao envelope circular conservador.

O centro cirúrgico já possui foco e carros, e não recebeu duplicatas. Bancadas e lavatórios existentes foram preservados. T03, circulações e sanitários não receberam objetos. Não foi incluída infraestrutura de UTI, internação ou gases. Quando não houve espaço que satisfizesse os critérios, o item foi omitido, sem forçar sua inclusão. As cadeiras são aproximadas das mesas quando possível, mas sem invadir os volumes existentes.

**Resultado:** 22 objetos adicionados; 0 posições propostas não foram encontradas. Detalhes, coordenadas de origem, dimensões, justificativa e itens omitidos constam em `novos_objetos.json`. A execução aplica a translação de +5 m em X e +7 m em Y, cria a tag `Mobiliario_V04` e grupos individuais com dicionário `MobiliarioV04`, sem salvar ou abrir o modelo.

## Contagem por ambiente
- U11 — Atividades coletivas: 4 adicionados; 0 omitidos.
- U16 — Administração e equipe: 3 adicionados; 0 omitidos.
- U18 — Copa de funcionários: 2 adicionados; 0 omitidos.
- U19 — Farmácia e dispensação: 1 adicionados; 0 omitidos.
- U21 — Almoxarifado APS: 2 adicionados; 0 omitidos.
- C04 — Registros e coordenação: 2 adicionados; 0 omitidos.
- C05 — Troca e preparo do paciente: 1 adicionados; 0 omitidos.
- C11 — RPA e posto de enfermagem: 2 adicionados; 0 omitidos.
- U05 — Consultório indiferenciado: 1 adicionados; 0 omitidos.
- U06 — Consultório ginecológico: 1 adicionados; 0 omitidos.
- U09 — Consultório multiprofissional Lilás: 1 adicionados; 0 omitidos.
- U12 — Acolhimento e escuta: 1 adicionados; 0 omitidos.
- U14 — Curativos e procedimentos APS: 1 adicionados; 0 omitidos.
