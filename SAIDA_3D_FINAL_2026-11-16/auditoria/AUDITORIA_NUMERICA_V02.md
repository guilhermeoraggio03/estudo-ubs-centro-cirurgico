# Auditoria numérica e limites — V02

- Reabertura do modelo informada pela equipe: 46 ambientes, 118 equipamentos, 56 portas, 19 janelas, 84 reservas de infraestrutura e 15 cenas. A contagem é evidência de objetos, não verificação de conformidade ou de cada detalhe visual.
- JSON V02: janela J-C01 x=22,10 m, largura 2,00 m, peitoril 1,10 m e verga 2,30 m. Confirmar acabamento e relação com parede no modelo final.
- Cálculo das áreas: 633,38 + 208,80 + 103,22 = 945,40 m²; com 24,32 m² de apoios = 969,72 m². A área de paredes é residual.
- Coberturas: 63,80 + 41,36 + 25,20 = 130,36 m²; 969,72 + 130,36 = 1.100,08 m² em projeção horizontal hipotética. Não corresponde automaticamente à superfície inclinada de telhas, área tributária ou custo.
- Terreno 45 × 45 = 2.025 m²; expansão reservada 48 m² e plataforma gases 10 m² não fazem parte da área edificada.
- Cota de parede 3,80 m, forro proposto 2,80 m e espaço nominal 1,00 m; sem provar passagem útil de instalações ou encontros construtivos.
- PDFs das pranchas 2D abertos programaticamente: caderno de 5 páginas, P02 de 2, demais individuais de 1. DXF passou auditoria de leitura sem erros. Planilha contém 8 abas, 46 ambientes e 51 fórmulas; Excel recalculou sem erros de células e confirmou totais acima.
- As pranchas são derivadas do JSON, não capturas de cena do SketchUp; uma auditoria programática não garante legibilidade ou consistência visual integral. Cenas 08–15 revisadas visualmente pela equipe principal; revisão independente concluída, incluindo as cenas corrigidas 13 e 14. Gases, IT, HVAC, incêndio, CME, acessibilidade e retaguarda aguardam projeto e validação. Não há potência ou conformidade presumida.

As vistas 08–15 de `PRANCHAS_3D.pdf` são capturas reais da janela do SketchUp 2017, recortadas para remover margens da interface; detalhes e hashes em `PROCEDENCIA_VISTAS_3D.json`. A exportação nativa em lote falhou com BugSplat. O SKP final foi reaberto pela interface usando caminho curto 8.3, sem erro de leitura; o original foi preservado.

A inspeção visual da equipe principal confirmou as oito cenas 08–15 e separação gráfica de J-C01 e D30; a cena 12 inclui contexto amplo com salas parcialmente cortadas pelo enquadramento. A revisão independente das vistas, incluindo as cenas corrigidas 13 e 14, foi concluída sem achado bloqueante. Privacidade da RPA, cortinas e detalhes clínicos não foram resolvidos e exigem projeto.

Na correção final reaberta foram retiradas 51 travessas inferiores de molduras de portas, com zero remanescentes segundo o relatório `VALIDACAO_3D_REABERTO.json`; seis peitoris foram ajustados para a espessura de parede de 0,20 m. As oito imagens do caderno foram refeitas após a correção; áreas e aberturas permanecem inalteradas. A verificação independente das vistas corrigidas 13 e 14 foi concluída.
