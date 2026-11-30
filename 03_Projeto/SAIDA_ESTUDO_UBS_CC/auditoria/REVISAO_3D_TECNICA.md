# Revisão técnica do 3D e das coberturas

Data da revisão: 16/11/2026. Fontes examinadas: `programa_geometria.json`, `MEMORIAL.md`, `QUADRO_AREAS.csv` e `scripts/finalizar_sketchup.rb`. Revisão documental e geométrica das premissas; não foi inspecionado nesta análise o modelo SKP aberto, suas entidades finais nem sua renderização. O programa permanece a hipótese A, com uma sala de cirurgia, duas posições RPA e CME II local hipotética.

## Conferência das áreas

| Componente | Cálculo / valor (m²) | Observação |
|---|---:|---|
| Pavilhões | 13,80 × 29,00 + 18,80 × 29,00 = 945,40 | Concorda com o JSON e memorial. |
| Ambientes, circulação e paredes | 633,38 + 208,80 + 103,22 = 945,40 | Paredes são diferença residual; não são medições independentes dos elementos construtivos. |
| Apoios externos | 2,60 × 3,60 + 4,40 × 3,40 = 24,32 | T01/T02, área bruta geométrica. |
| Área edificada sem marquises | 945,40 + 24,32 = 969,72 | Não inclui plataforma de gases nem expansão. |
| Passarela do jardim | 2,20 × 29,00 = 63,80 | Faixa de cobertura hipotética. |
| Cobertura serviço | 18,80 × 2,20 = 41,36 | Faixa de cobertura hipotética. |
| Cobertura remoção | 3,60 × 7,00 = 25,20 | Faixa de cobertura hipotética. |
| Cobertura total | 969,72 + 63,80 + 41,36 + 25,20 = 1.100,08 | Soma de projeções horizontais hipotéticas, não área desenvolvida de telhas, orçamento ou área construída definida por legislação. |

As sete caixas de cobertura no Ruby indicado correspondem aos dois pavilhões, dois apoios e três faixas acima; seus retângulos em planta não têm sobreposição de área positiva entre si. A soma fecha matematicamente, mas pressupõe que cada apoio tenha projeção coberta igual ao seu envelope e não inclui beirais nem diferenças por inclinação, detalhes, vazios ou estruturas. O resultado não demonstra que o SKP final atual contenha essas sete caixas ou que elas estejam visíveis: o script histórico usa camada `Coberturas_reserva` inicialmente oculta e cenas que a desligam. Verificar o estado real após a finalização. A reserva de gases de 10,00 m² não aparece como cobertura nessa conta; a expansão de 48,00 m² também não está incluída. Terreno 45 × 45 m = 2.025 m² é apenas hipótese.

## Alturas e detalhes a compatibilizar

O JSON indica paredes de 3,00 m, pé-direito livre proposto de 2,80 m e reserva de forro de 1,00 m. O script histórico posiciona o fundo dos planos a 3,80 m, espessura 0,12 m: topo 3,92 m. A diferença de 0,80 m entre topo de parede e fundo de cobertura deve ser esclarecida no 3D final; **não há evidência documental de fechamento perimetral desse intervalo**. O intervalo de 1,00 m é a distância entre 2,80 m e 3,80 m, não prova espaço técnico desobstruído, pé-direito executável ou encontro construtivo. Confirmar alturas dos elementos reais, estrutura, platibanda, vedação e possíveis conflitos com redes. Geometria plana é apenas reserva: inclinação, caimento, condutores, impermeabilização, estrutura, acesso e drenagem não estão dimensionados. A cobertura de remoção não prova abrigo contínuo sobre o percurso real nem manobra de ambulância aprovada.

## Pendências que o 3D não resolve

- Os 118 equipamentos e as 84 reservas de infraestrutura documentadas são indicativos. Sem modelo comercial, potência, circuito, instalação, manutenção e folgas validadas, não asseguram funcionalidade ou ausência de interferências tridimensionais.
- Climatização, forro técnico, dutos, captação e descarga, filtros, pressões e manutenção, bem como elétrica, sistema IT médico e fontes de segurança, seguem sem projeto ou dimensionamento.
- T03 é reserva para gases de 10 m², sem capacidade, proteção e afastamentos validados; T01 é apoio odontológico, sem comprovação de suprimento de gases medicinais. Não deduzir capacidades de dimensões gráficas.
- CME local depende de seleção e capacidade das barreiras de lavagem e esterilização, manutenção e fluxo real. Pass-box e rotas limpo/sujo não são validados pela representação.
- D52 e rota F08 representam remoção hipotética; D45/D61 são indicadas como emergência. Saídas, ferragens, rota de fuga, operação, área de transferência, acessibilidade e atendimento dos órgãos competentes estão pendentes.
- Não há levantamento do terreno nem município/UF confirmados; recuos, cota, drenagem, acesso e exigências locais não foram verificados. Procedimentos, anestesia, retaguarda, licenciamento e enquadramento precisam de validação pela equipe e autoridades.

A revisão não é certificação de conformidade, projeto executivo ou comprovação de licença. Após alterações de geometria 3D, reconciliar os quantitativos, tabelas, memorial e pranchas antes da entrega.

## Retificação V02 — altura das paredes

A hipótese textual antiga de paredes a 3,00 m não representa a malha V02 atual. Os elementos `paredes_blocos` são subdivididos em trechos inferiores e superiores, chegando a 3,80 m. Com forro hipotético a 2,80 m e fundo da cobertura a 3,80 m, a reserva vertical nominal é 1,00 m. Assim, o alerta anterior de um vão de 0,80 m entre topo das paredes e cobertura não se aplica à solução V02 pretendida; a geometria e os encontros efetivos ainda devem ser verificados no modelo final. A altura de 3,00 m no campo `hipoteses` do JSON é informação desatualizada e deve ser corrigida na documentação de entrega, sem alterar aqui a fonte geométrica.
