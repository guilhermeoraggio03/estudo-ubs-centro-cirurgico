# Entrega V04 — estudo preliminar revisável

Comece por MEMORIAL_E_VISTAS_3D_V04.pdf (memorial e nove capturas reais, incluindo dois detalhes das esperas) e pranchas/CADERNO_PRANCHAS.pdf (desenhos 2D).
O modelo editável salvo está em modelo/. A validação de reabertura e suas contagens constam de VALIDACAO_REABERTURA_V04.json.

As revisões das aulas e a planilha CRITERIOS_CIRCUITOS_E_DADOS_PENDENTES.xlsx registram decisões e faltas de dados. As linhas candidatas não são circuitos fechados; campos vazios não são zero. Não há seleção final de potência, condutor, proteção, UPS ou transformador.

Cadastro legado: 118 objetos, 113 ativos e 5 retirados arquivados. Novos móveis: 30; total ativo: 143; cadastro agregado: 148. Os 16 assentos de espera legados são subconjunto do cadastro: 11 ativos e 5 retirados. Espera APS: 3 ativos; espera cirúrgica: 8 ativos. A soma dos polígonos dos 46 ambientes é 871,22 m², distinta da área construída global. Modelo com 26 cenas.

A coordenação inspecionou no 3D as esperas, postos profissionais, recepção, orientação das cadeiras e acabamento opaco, e reabriu o modelo final salvo. O alinhamento final de U16-M02 foi confirmado sem deslocar a mesa. Os testes geométricos dos postos estão em postos_consulta.json. Não substituem revisão funcional com usuários nem verificação normativa.

RESUMO_PROGRAMA_V04.csv é um quadro legível em planilha, com 46 ambientes, capacidades declaradas, áreas e contagens de equipamentos ativos/retirados por ambiente; foi extraído diretamente do JSON V04 final. Não recalcula quantitativos de instalações. O balcão U01 foi reposicionado e compactado; os assentos e cadeiras orientados conforme o layout documentado.

Este pacote não comprova conformidade normativa, acessibilidade, dimensionamento clínico ou projeto executivo. Requer validação dos responsáveis e compatibilização das instalações. Os procedimentos de verificação automatizada estão em VERIFICACAO_PACOTE_V04.json; não equivalem a revisão visual ou ensaio no Excel nativo.

O ZIP exclui dependências node_modules, backups, prévias intermediárias, logs de inspeção e temporários. Scripts são incluídos para rastreabilidade; não executar alterações no modelo sem revisão.
