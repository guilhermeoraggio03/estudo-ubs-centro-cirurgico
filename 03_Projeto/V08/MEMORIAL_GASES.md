# Gases medicinais · conferência V07 e revisão V08

Na abertura do arquivo V07, o SketchUp identificou 11 terminais cadastrados, cinco em C10 e seis em C11. Havia ainda um marcador avulso de vácuo em C10, fora da pendente e sem código de terminal. Na V08 esse marcador foi retirado. Em U14 foi acrescentada a previsão de oxigênio para uma maca de curativos, sob a hipótese de fornecimento centralizado. A nova contagem, conferida após salvar e reabrir o modelo, é de **12 terminais propostos**. [Conferência nativa](REABERTURA_V08.json)

| Ambiente | O₂ | AM | VAC | Localização e uso |
|---|---:|---:|---:|---|
| C10 · Sala cirúrgica 01 | 2 | 2 | 1 | Pendente sobre o posto de anestesia, cota de estudo 2,35 m. Confirmar suporte, alcances, equipamentos e conectores. |
| C11 · Recuperação pós-anestésica | 2 | 2 | 2 | Duas cabeceiras, cada uma com um terminal de cada serviço, em régua a 1,30 m. |
| U14 · Curativos e procedimentos | 1 | 0 | 0 | PT-U14-M-O2 na parede norte, junto à cabeceira da maca, a 1,30 m. Confirmar centralização e uso previsto. |
| **Total representado** | **5** | **4** | **3** | **12 terminais.** AM corresponde a ar comprimido medicinal e VAC a vácuo clínico. |

O quadro de postos da RDC 50 orientou as previsões da sala cirúrgica, da recuperação e de suturas/curativos. A folha 12B distingue os três serviços por forma, sigla e ID. O cadastro registra coordenadas por terminal. [RDC 50/2002, Parte III, itens 7.3.3, 7.3.4 e quadro do item 7.4](https://bvsms.saude.gov.br/bvs/saudelegis/anvisa/2002/rdc0050_21_02_2002.html) · [Planta de identificação](base_instalacoes/12B_GASES_DETALHE.pdf) · [Dados por ponto](gases.json)

| Demais previsões | Decisão na V08 | Validação necessária |
|---|---|---|
| U15 · Medicação e coleta | Duas poltronas. A planilha do grupo prevê postos por leito em “GASES MEDICINAIS”, B12:E12. | Se a equipe confirmar duas posições equivalentes a leitos sob esse critério, reavaliar 1 O₂ e 2 AM. |
| C05 e C08 · Preparo e apoio à anestesia | O programa situa a indução em C10. | Se houver indução ou assistência com gases nesses outros recintos, rever programa e terminais. |
| M02 e M03 · CME | Secagem de produtos é uma demanda de processo. | Definir equipamento e meio de secagem adequado ao produto. Ver arts. 53 e 69 da [RDC 15/2012](https://bvsms.saude.gov.br/bvs/saudelegis/anvisa/2012/rdc0015_15_03_2012.html). |
| C10 · Outros gases | N₂O e CO₂ constam entre as referências do grupo. | Confirmar perfil anestésico, procedimentos, equipamentos e eventual exaustão de gases anestésicos. |
| T03 · Central | O modelo reserva 10 m² e volume de equipamento. | Definir fonte por serviço, reserva, alimentação elétrica e acesso de manutenção. |

**Estado da rede.** Estão representados os postos de uso e a reserva volumétrica da central. O projeto especializado ainda deve definir traçado, prumadas, diâmetros, vazões, pressões, simultaneidade, válvulas de setor, supervisão e alarmes. Os códigos GM no cadastro vinculam cada posto a um serviço. A folha 13 registra esses vínculos funcionais. As abas **Gases V08**, **Resumo gases** e **Rede e reservas** permitem consultar o estado de cada previsão. [Cadastro de instalações](CADASTRO_INSTALACOES_V08.xlsx)
