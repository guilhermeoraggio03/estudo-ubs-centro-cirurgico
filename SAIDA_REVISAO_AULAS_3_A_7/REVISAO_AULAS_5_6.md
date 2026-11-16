# Custos, geometria e percursos — revisão Aulas 5 e 6

Data: 16/11/2026. Base quantitativa: `../SAIDA_3D_FINAL_2026-11-16/programa_geometria_v02.json`, versão H-A1 revisável. Nenhuma alteração de Ruby, SKP ou JSON foi realizada nesta análise. Os números são extração da geometria paramétrica, não medição independente das faces do SKP.

## Resultado e critérios

A alternativa A (manter os dois pavilhões e melhorar logística, controle e acesso técnico) é a opção de desenvolvimento imediato. A alternativa B (recompor o CC com a mesma área bruta em retângulo menos alongado) oferece ganho de fachada pequeno, insuficiente para justificar por si só o retrabalho de todo o núcleo crítico. B é teste de partido, ainda sem prova de equivalência funcional: não deve substituir a planta corrente sem redimensionar cada ambiente, layout, portas e trajetos. Não se propõe diminuir ambientes clínicos ou estreitar corredores.

Fontes: Aula5 pp.6–9 (CCV), pp.18–29 (área, perímetro, compacidade e limites); Aula6 pp.31–39 (circulação, percursos, flexibilidade, manutenção), pp.40–42 (equivalência assistencial). Páginas aqui são posições físicas dos PDFs, conforme `SAIDA_ESTUDO_UBS_CC/auditoria/LEITURA_AULAS.md`; os números impressos dos slides da Aula6 divergem.

## Geometria calculada

Ic = 100 × 2√(πA) / P. A = projeção horizontal bruta do envelope fechado; P = contorno externo desse envelope. Não se somam perímetros dos ambientes internos. Nos edifícios separados, somam-se áreas e os dois contornos, e então se calcula Ic do conjunto; não se faz a média dos índices. Este índice de conjunto evidencia fragmentação e não é diretamente comparável ao de uma única planta contínua.

| Objeto | Dimensões m | Área m² | Perímetro m | Ic % |
|---|---:|---:|---:|---:|
| UBS | 13,80 × 29,00 | 400,20 | 85,60 | 82,85 |
| CC + CME | 18,80 × 29,00 | 545,20 | 95,60 | 86,58 |
| A: conjunto disjunto | soma de envelopes | 945,40 | 181,20 | 60,15 |
| B: CC recomposto | 22,00 × 24,7818 | 545,20 | 93,56 | 88,47 |
| B: UBS + novo CC disjuntos | soma | 945,40 | 179,16 | 60,84 |

B reduz apenas 2,04m de perímetro do conjunto (1,12%), ou 7,74m² de fachada bruta na altura hipotética de 3,80m. O efeito de iluminação, insolação, HVAC, recuos, estrutura, acessos e instalações permanece pendente. Não é 1,12% de economia de obra. A forma quadrada do CC, limite retangular, teria lado √545,2 ≈23,35m; a pequena diferença para o retângulo corrente confirma que a envoltória do CC já é relativamente compacta.

T01 e T02 externos somam 24,32m² brutos; total edificado fechado indicado no JSON =969,72m². Eles ficam fora do índice principal por serem apoios separados, mas devem integrar orçamento e implantação. A reserva de gases de10m² não é automaticamente área fechada construída. As coberturas de jardim/passarela63,80m², serviço41,36m² e remoção25,20m² também exigem orçamento próprio; cobertura hipotética total1100,08m² não é área útil ou área bruta fechada. O retângulo envolvente de34,8×29=1009,2m² inclui63,8m² de vazio entre pavilhões e não representa área edificada fechada.

## Circulação e aproveitamento

| Indicador | UBS | CC+CME | Conjunto |
|---|---:|---:|---:|
| Circulação explícita m² | 56,16 | 152,64 | 208,80 |
| Circulação / área bruta | 14,03% | 28,00% | 22,09% |

No conjunto, áreas úteis dos ambientes internos633,38m² (67,00%) + circulação208,80m² (22,09%) + paredes/resíduos geométricos103,22m² (10,92%) =945,40m². A razão circulação/útil é32,97%. Percentuais usam denominadores distintos e não podem ser misturados. O resíduo não é quantitativo de alvenaria: inclui o que resta após subtrair polígonos do envelope. É preciso verificar sobreposições e extrair faces antes de orçar materiais.

O CC possui CP44,16 + CX15,20 + CR50,88 + CS42,40m². CS representa27,78% da circulação do CC e7,78% da área bruta do CC. Esse dado indica onde estudar o partido, mas não autoriza apagar o corredor de contaminados: isso obrigaria comprovar contenção, transporte, horários, portas, conflitos com pacientes e operação da CME. Aula6 p33 adverte que estreitar corredor não resolve dispersão. A redução de100 para81m² da Aula5 pp18–20 é exemplo didático, não meta para estas salas.

## Percursos e demanda

Os15 fluxos do JSON foram recalculados por soma euclidiana dos segmentos consecutivos. A planilha confronta os comprimentos fornecidos com esse recálculo; diferenças pequenas refletem arredondamento. São comprimentos de eixos ilustrativos de ida. Eles não são percursos mínimos por um grafo de portas e não incluem retorno, esperas, manobras, abertura de portas ou desvios por equipamentos. Somar os15 comprimentos e chamar o resultado de distância operacional seria incorreto.

| Fluxo | Eixo de ida m | Leitura operacional |
|---|---:|---|
| F01 paciente APS | 14,40 | caso ilustrativo de acesso a um destino; não média de todas as consultas |
| F02 paciente cirúrgico/maca | 30,61 | validar giro e barreiras com maca real |
| F03 cirurgia → RPA | 7,50 | ligação curta a preservar |
| F04 equipe/barreira/escovação | 28,55 | investigar inflexões; sem atalhos que eliminem barreira |
| F05 esterilizado CME → cirurgia | 10,40 | preservar abastecimento limpo controlado |
| F06 contaminado contido → CME | 30,90 | percurso mais longo; não deslocar recebimento sujo para área limpa |
| F07 resíduos CC | 15,70 | transporte fechado, armazenamento e retirada definidos |
| F08 remoção/intercorrência | 25,20 | validar acesso de veículo e privacidade; não frequência de óbito presumida |
| F09 CME sujo → limpo | 5,70 | esquema de processamento; não acesso livre atravessando setores |
| F10 instrumental APS contaminado | 33,20 | longa ligação intersetorial; medir produção e frequência |
| F11 esterilizado para APS | 28,80 | ponto controlado do jardim e proteção climática pendentes |
| F12 acompanhante | 5,30 | permanece em espera; não acesso livre à RPA |
| F13 manutenção periférica | 13,00 | não cobre cada filtro, válvula ou quadro |
| F14 resíduos APS | 47,40 | maior eixo; prioridade para reduzir viagens por logística validada |
| F15 alta após liberação | 31,81 | comprovar troca, liberação e saída sem conflito |

Para cada fluxo: distância/turno = comprimento × viagens de ida; minutos/turno = distância/velocidade medida. Registrar retorno como viagem própria ou acrescentar percurso de retorno explicitamente. Frequências e velocidades estão **PENDENTES**, evitando fabricar economia de horas ou equipe. Aula6 pp34–35 exige distância e frequência e não conclui redução automática de pessoal.

Na planilha, demanda baixa/base/alta usa fatores paramétricos0,5/1/1,5 sobre uma demanda real ainda PENDENTE. Esses fatores são sensibilidade escolhida para investigação, não previsão assistencial. Ocupação sala = procedimentos × tempo total por procedimento / (salas × minutos disponíveis); ocupação média RPA = procedimentos × permanência / (posições × janela disponível). Uma sala e duas posições são do programa corrente. Média inferior a100% não prova adequação a picos, variabilidade, recuperação prolongada, emergência ou escala da equipe. A janela da RPA precisa ser informada separadamente se diferir da janela cirúrgica usada na aproximação.

## Comparação operacional implementável

| Critério | A: preservar geometria atual | B: CC menos alongado, mesma área |
|---|---|---|
| Programa/capacidade | mantém a referência atual | alvo igual; equivalência ainda não demonstrada |
| Envoltória |181,20m no conjunto |179,16m; ganho geométrico pequeno |
| Circulação |208,80m² explícitos |PENDENTE; não transportar automaticamente os208,80m² |
| Fluxos |15 eixos já definidos, ainda a validar fisicamente |todos os trajetos precisam ser medidos novamente |
| Instalações |revisar acessos por serviço e forro técnico |novo arranjo de HVAC, elétrica, gases e CME |
| Investimento e CCV |PENDENTES |PENDENTES; não se presume custo menor |
| Escolha preliminar |desenvolver agora |manter como comparação condicionada |

Ações imediatas em A: conservar F03 curto; testar F04 com equipe para remover voltas artificiais mantendo a sequência barreira–escovação; definir reposição em lotes e janelas para F10/F11/F14, com estoque e acondicionamento dimensionados por demanda; manter faixa livre de corredores, sem transformar circulação em depósito; colocar controles/manutenção acessíveis pelo serviço sem ingressar em cirurgia; reservar rota de retirada de equipamentos de HVAC e painéis removíveis. A redução do número de viagens só pode ser computada depois de validar capacidade de armazenamento e critérios sanitários.

## CCV: cálculo preparado, resultado pendente

CCV = C0 + Σ Ct/(1+r)^t − VR/(1+r)^N. A planilha tem entradas separadas de energia, manutenção, outros OPEX e reposição por ano e alternativa, horizonte1–30anos, taxa real, investimento e residual. Campos ausentes são texto PENDENTE, e o resultado permanece PENDENTE; preencher0 apenas quando houver decisão documentada de custo nulo. Usar preços constantes de uma mesma data e taxa real compatível. Se escolher preços nominais, reformular coerentemente taxa e escalonamento.

Não incluir reposição simultaneamente em manutenção e substituições; não duplicar aquisição em C0 e em ano de operação; não somar custos financeiros já incorporados à abordagem de desconto sem definir o método. O&M pode incluir energia ou excluir: aqui energia tem linha própria, logo manutenção/outros devem excluí-la. Aula5 pp11–16 e Aula6 pp8–13 trazem participações históricas que não foram aplicadas como preços atuais. Os milhões fictícios da Aula6 p41 não foram transferidos para a unidade.

Para B ser preferível financeiramente, o valor presente das economias líquidas de operação/manutenção e residual deve superar seu investimento incremental e reposições adicionais. Sem preços/cargas, não há payback ou vencedor monetário verificável.

## Inspeção visual e entrega

Foram visualizados diretamente `08/p021.png` (curva histórica ambiente/custo), `09/p026.png` (foto e cortes de sheds), `09/p033.png` (gráfico de custo dos corredores), `09/p037.png` (corte de pavimento técnico), além da leitura dos textos integrais de08 e09. Os gráficos não fornecem preços2026. Os sheds ilustram envoltória/iluminação, sem autorizar ventilação natural de sala cirúrgica. O corte intersticial informa acesso técnico, sem impor outro pavimento à pequena unidade; validar a reserva de forro de1m com equipamentos e manutenção reais.

Arquivo `ANALISE_CUSTOS_E_PERCURSOS.xlsx`: seis abas, fórmulas e entradas pendentes explícitas; script reproduzível `gerar_analise_custos_percursos.mjs`. Executar com Node e `@oai/artifact-tool` disponível no node_modules adjacente. O script lê somente o JSON v02 e cria novamente a planilha. Inspeção de fórmulas/exportação deve confirmar ausência de erros; não foi realizada certificação de recálculo no Excel ou verificação normativa atual. A análise é didática/de estudo preliminar baseada nas aulas fornecidas.
