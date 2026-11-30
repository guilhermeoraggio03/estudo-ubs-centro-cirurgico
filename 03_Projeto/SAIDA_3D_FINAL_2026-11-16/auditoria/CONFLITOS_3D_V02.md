# Auditoria de conflitos 3D V02

Leitura numérica de `programa_geometria_v02.json` e das coordenadas em `scripts/finalizar_3d.rb`; coordenadas locais em metros, translação da raiz não aplicada. Foi checada a interseção de vãos coplanares e de eixos dos 15 fluxos com as projeções dos pilares, troncos, copas e canteiros. Não constitui teste de passagem de volume, manobra, acessibilidade ou incêndio.

## Aberturas

Nenhuma janela e porta coplanar com sobreposição horizontal e vertical foi encontrada pelos dados de vão. J-C01 agora é x 22,10 e largura 2,00 (21,10–23,10), enquanto D30 é x 19,70 e vão 1,60 (18,90–20,50), ambas em y 0,10: distância de 0,60 m entre vãos nominais. Revisar caixilhos, paredes e operação também no modelo visual.

## Marquises e rotas

Os quatro pilares da marquise de serviço norte estão nos pontos (17, 31,05), (23, 31,05), (29, 31,05), (34, 31,05), com seção 0,10 × 0,10 m. Os dois da baia estão em (13,12, −6,80) e (16,55, −6,80), também com seção 0,10 m. Nenhum eixo de fluxo interceptou os retângulos dos pilares. Porém o eixo F07 aproxima-se aproximadamente 0,55–0,56 m do pilar x 34; F06 e F10 aproximam-se 0,95 m dos pilares norte. Essas distâncias são ao eixo da polilinha, não à borda de carro ou pessoa: verificar largura, giro, obstáculo e eventual conflito de operação, especialmente F07.

Os pilares da baia deixam aproximadamente 3,33 m entre faces internas (16,55 − 13,22); não foi demonstrada a manobra de ambulância nem a continuidade de rota livre. As mãos francesas da passarela estão a z 3,12–3,30 m, e a cobertura a 3,42 m: não interceptam geometricamente o plano de circulação, mas devem ser compatibilizadas com altura de veículos, estrutura, drenagem e equipamentos. A altura e geometria do veículo não foram fornecidas.

## Paisagismo e reserva

Não foram detectadas interseções dos eixos dos fluxos com canteiros, troncos ou projeções de copas previstos no Ruby. A reserva de expansão hipotética x 0–12, y 32–36 não é interceptada pelos retângulos dos canteiros nem pelas projeções das copas. Esses resultados não consideram margens operacionais, crescimento vegetal, esquinas cegas, manutenção ou acessibilidade; validar em projeto.

## Limites

O teste de interseção de eixos não é teste de varredura de portas, envelope de maca/carro ou rota acessível. A verificação usa coordenadas declaradas no Ruby e JSON, sem reconstruir toda geometria de grupos e transformações do arquivo SKP; a inspeção no aplicativo e a compatibilização especializada permanecem necessárias.
