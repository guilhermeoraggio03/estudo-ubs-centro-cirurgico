# Revisão independente da entrega 2D e planilha

## Escopo e método

Inspeção das cinco páginas de pranchas/CADERNO_PRANCHAS.pdf, dos PDFs individuais e dos cinco PNGs atuais. Renderizações próprias reduzidas e ampliações objetivas estão em auditoria/entrega_2d: caderno_1..5.png, P03_C06.png, P03_C10.png, P01_LEGENDA.png, P04_TABELA.png e png_contato.png. Nenhuma fonte foi alterada. Modelo nativo/exports nativos ficam expressamente fora desta conferência.

Os PDFs individuais P01_IMPLANTACAO, P02_FLUXOS_A, P02_FLUXOS_B, P03_CC_CME e P04_PARTIDOS_ADJACENCIAS têm texto e raster a 0,2x idênticos às respectivas páginas do caderno. P02_FLUXOS.pdf reúne as duas páginas de fluxos. Não foram encontrados arquivos vazios, PNGs corrompidos ou páginas faltantes no conjunto 2D.

## Achados visuais e coerência

P01 é A1 paisagem, escala 1:100; P03 A1 retrato, escala 1:50. Conferido no gerador:1m corresponde a 10mm e 20mm, respectivamente. A escala depende da impressão em 100%, sem ajustar à folha. PDFs de fluxos são diagramas declarados sem escala operacional; P04 é sem escala. Os PNGs de 2384x 1684 e 1684x 2384 são prévias aproximadamente 72dpi: servem para tela e leitura ampliada, não impressão técnica substituindo os PDFs vetoriais.

C06 está desenhada emL com recorte para C07 e legenda 8,64m² posicionada na faixa livre; não há falsa área de 14,40m². A parede entre vestiário e preparo é contínua, exceto aberturas previstas. C07 aparece com 4,84m². Ampliação P03_C06 confirma desenho e rótulos sem sobreposição impeditiva. C10 tem cotas principais 5,80x 6,00m e área 34,80m²; C11 área 47,12m²; CR2,40m eCS2,00m. Cotas e áreas conferem com JSON. P01 mantém 13,80m APS,18,80m CC,29,00m longitudinal e terreno 45x 45m hipotético. Os nomes e áreas das etiquetas são derivados dos ambientes do JSON.

A legenda P01 distingue pavilhões 945,40m², área edificada com apoios 969,72m², cobertura hipotética 1100,08m² e terreno 2025m². Não confundir soma dos polígonos 871,22m² com área construída: aquela inclui reserva de gases e áreas úteis externas, esta inclui paredes dos pavilhões/apoios. P04 declaraP2 não modelado e ensaio simplificado, com remoção 33,50m versus F08 de 25,20m; não apresenta a alternativa hipotética como projeto executado. A comparação possui limites explícitos.

Os símbolos de mobiliário são caixas simplificadas e os rótulos de ambientes têm fontes pequenas, especialmente P01/P04 vistos reduzidos. A ampliação vetorial permite leitura; não há afirmação de detalhes executivos de equipamentos ou acessibilidade. Portas, janelas e paredes são extraídas do mesmoJSON, porém a conferência de arcos revelou o bloqueio abaixo.

## Portas: achado corrigido e verificado

A revisão final corrigiu a convenção de arco vertical do checker para reproduzir scripts/pranchas.py. Foram identificadas seis interferências: D12/U08-BC, D20/U12-L, D22/U14-L, D26/U18-BC, D29/U20-TQ e D55/C13-TQ. O autor alterou as seis portas para slide. Rerun sobre JSON final retorna zero conflitos de arco, equipamento e círculo de giro. Portas técnicas D-T01/D-T03 continuam abrindo para fora.

Após regeneração, as cinco páginas finais foram novamente renderizadas e inspecionadas (final_1..5.png); final_D55.png amplia a porta de correr junto ao tanque do DML CC. PDFs individuais continuam raster-idênticos às páginas do caderno. O problema de varredura está resolvido e não é bloqueio atual. PNGs finais abrem normalmente. Não foi alterada a fonte desta subtarefa.

## Planilha - conferência somente leitura

PROGRAMA_E_RASTREABILIDADE.xlsx abre com openpyxl em modo fórmula e data_only. Há 8abas: Programa, Areas, Portas, Equipamentos, Adjacencias, Infra, Pendencias e Fontes. Programa contém 46fórmulas; Areas contém 5; total 51fórmulas. Todas possuem cache numérico não nulo; nenhuma célula de qualquer aba contém erro do Excel (tipo e, como #REF!,#VALUE!,#DIV/0!,#NAME?). Não foi feito recálculo nesta revisão, pois outro agente realizou COM.

As 46linhas de Programa têm nomes e áreas calculadas idênticos aos 46ambientesJSON, tolerância 0,001m². Incluindo C06: fator de área irregular produz 8,64m². As 56linhas de Portas têm De/Para/vão/tipo consistentes com JSON. Equipamentos tem 118registros; Infra 84pontos. Totais cacheados conferem com JSON: úteis 633,38; circulação 208,80; paredes 103,22; bruta pavilhões 945,40; apoios externos 24,32; edificada 969,72; plataforma gases 10; coberturas 63,80+41,36+25,20; cobertura total 1100,08; terreno 2025; expansão 48m². Fórmulas/cache estão coerentes, sem prova de adequação sanitária ou elétrica das hipóteses.

## Condição de entrega

O conjunto 2D é completo, legível em PDF e coerente com a geometria nas áreas, cotas principais, revisão C06 e seis portas corrigidas. Não há bloqueio geométrico novo nesta revisão. Persistem os limites assumidos do estudo preliminar: manobras de maca, áreas de transferência, barreiras de processamento, HVAC, gases, projeto elétrico, dados de fabricantes e aprovação técnica. Esta revisão não equivale a aprovação normativa nem avalia o estado do modelo nativo.

## Identificação final dos arquivos inspecionados

- programa_geometria.json: SHA256 d9efb5b60f12d81d7873e6e64961cb34b6ae69dc94b64913f6ed8c62f2603c8a
- PROGRAMA_E_RASTREABILIDADE.xlsx: SHA256 69c8f70e615eedf0e7d0858af9295d463afa14a9bae66e3ab5354d794f8d9925
- CADERNO_PRANCHAS.pdf: SHA256 a488cfad3e9bf8341fedfa2b191d52396f07ad045f41b1cfedebd65c25ce37b2
- P01_IMPLANTACAO.pdf: SHA256 fd9a6c4a6a539158f4f5e9a64b0d5ef05de31c0421afea929e7a8e4fa85d9889
- P02_FLUXOS.pdf: SHA256 d79bd5746fd1c5dc665370c1dbc228a2af103a87ffd01b5eeadab53981fc2006
- P02_FLUXOS_A.pdf: SHA256 ae2e45e3cbb2081c2380986dcac35295b8a84676e7404d15171e89a9e7e50476
- P02_FLUXOS_B.pdf: SHA256 cf5479a4fb379138c287d4e28bf267e8dff9dde2815e684de9f9f9681d768ce7
- P03_CC_CME.pdf: SHA256 3c595ca398d73370d9b4b9876d815b156d8ae72dff059239697368094b97b763
- P04_PARTIDOS_ADJACENCIAS.pdf: SHA256 d0e534e1c8ad024f101ce4231c5f2a113e612447a59df31d026a57f64df359e5
