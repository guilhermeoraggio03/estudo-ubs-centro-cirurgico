# Aula 10 — divisão de circuitos e pré-dimensionamento

Revisão do material didático fornecido, em 16/11/2026. Fontes: `SAIDA_ESTUDO_UBS_CC/auditoria/aulas/07/texto_integral.txt`, imagens p001–p042; `SAIDA_ESTUDO_UBS_CC/auditoria/LEITURA_AULAS.md`; inventário `SAIDA_REVISAO_AULAS_3_A_7/INVENTARIO_ELETRICO_PRELIMINAR.xlsx`; geometria `SAIDA_3D_FINAL_2026-11-16/programa_geometria_v02.json`. Não certifica atendimento normativo vigente nem projeto executivo.

## O que a aula permite transportar para o estudo

| Evidência | Leitura e aplicação rastreável |
|---|---|
| pp.2–4 | Circuito terminal reúne cargas, condutores e proteção comuns. Dividir para limitar falhas e permitir ensaios/manutenção. A planilha é registro candidato: não declara circuitos fechados. |
| pp.5–7 | QD acessível, visível e seguro; representação inclui proteção, neutro e PE. Proximidade do medidor é recomendação residencial do slide, sujeita à arquitetura elétrica deste estabelecimento. |
| p.8 | Separação iluminação/tomadas e avaliação de cargas exclusivas orientam a organização. Aplicabilidade e exceções precisam de verificação pelo projetista; o exemplo 127V/10A não define tensão deste projeto. |
| p.9 | Restrições explicitamente residenciais, incluindo circuitos por área, não são critério automático da UBS/cirurgia. |
| pp.10–16 | Materiais, isolação, tensão, temperatura e influências externas precisam ser escolhidos. Produtos de catálogo antigo não são especificações atuais. |
| pp.25–31 | Eletrodutos, canaletas, eletrocalhas e leitos são alternativas. A imagem p.29 foi conferida: aberta não perfurada e aberta perfurada sem tampa; não prescreve seu uso em sala clínica. P.26 alerta para líquidos. |
| pp.32–33 | Conferência visual de p.32: seguir a fiação na planta e determinar o maior agrupamento por circuito. Sem trajeto não há fator de agrupamento justificável. |
| p.36 | Corrente e correções térmicas/agrupamento são etapas auxiliares. P/V requer cuidado com W versus VA e fator de potência. A planilha usa S/U e S/(raiz(3)U) somente após definir esquema compatível; não assume FP. |
| pp.37–38 | Conferência visual de p.37: quadro contém sala, dormitórios, chuveiro e torneira, FP didáticos e balanceamento. Não copiar potências, fatores ou recomendação de 10% como comprovação normativa desta unidade. Numerar circuitos e lançá-los na planta após consolidação. |
| pp.39–41 | Demanda e conversão com FP médio 0,95 pertencem ao exemplo residencial. Não estimam demanda, consumo energético, gerador, UPS ou alimentação da UBS. Consumo exige regime/horas e energia; potência instalada não é consumo. |

## Divisão funcional proposta, sujeita à validação

- Normal: iluminação e tomadas de uso geral sem consequência clínica que imponha segurança; confirmar individualmente. Não significa que todo ponto marcado N esteja corretamente atribuído.
- Segurança: cargas cuja interrupção comprometa procedimento/vida e iluminação necessária; definir tempo de comutação, autonomia e fonte a partir da consequência clínica, não só do nome da sala.
- Especial: equipamentos dedicados, HVAC, CME/processamento, cargas com partida e circuitos sujeitos a IT médico, quando aplicável. Especial é organização de projeto, não classe normativa de fonte. IT médico é esquema de isolação/supervisão e pode coexistir com alimentação de segurança.

Grupo clínico, classe de energia e seleção IT permanecem em validação com assistência, biomédica e engenharia elétrica. Sala cirúrgica e RPA merecem avaliação própria; a associação marcador/equipamento está pendente no inventário. Mobiliário sem demanda elétrica não vira carga porque aparece no modelo. Separar por setor/manutenção e não permitir que falha de apoio interrompa circuitos clínicos essenciais; quantidade e seletividade serão determinadas pelo estudo.

## Planilha entregue

`CRITERIOS_CIRCUITOS_E_DADOS_PENDENTES.xlsx` contém 92 registros candidatos, dois por cada um dos 46 ambientes do JSON. São recipientes de levantamento para iluminação e tomadas/equipamentos; podem ser excluídos, agrupados ou desdobrados. Não são 92 circuitos previstos. A fonte original do inventário foi transcrita por aba/linha como JSON para preservar conteúdo e estados sem converter marcadores em carga.

Campos explicitamente pendentes: potência aparente real, tensão/esquema/fases, método de instalação, rota, comprimento real incluindo subidas/desvios, agrupamento máximo por trecho, temperatura e fatores documentados, queda de tensão admissível/verificada, Icc, seção e proteção. Em branco significa desconhecido, nunca zero. A divisão funcional e classificação requerem decisão humana. As fórmulas calculam apenas corrente auxiliar se entradas válidas existirem; corrente corrigida é necessidade térmica de referência, não corrente física acrescida na carga. Nenhuma bitola, disjuntor ou potência foi preenchida por hipótese.

Antes da seleção final, também verificar capacidade de condução nas condições reais, sobrecarga e curto-circuito, suportabilidade térmica, capacidade de interrupção, desligamento automático, seletividade/coordenação, neutro/PE, equipotencialização, influências externas e requisitos dos circuitos médicos. A aula não fornece todos os parâmetros ou tabelas necessários e a planilha deliberadamente não finge esse cálculo final.

## Melhoria de manutenção e coordenação espacial

Propor rotas principais acessíveis por circulação/apoio técnico com tampas removíveis e pontos de inspeção; derivações curtas aos ambientes e identificação por quadro/circuito/função. Preservar acesso aos quadros e caminho de substituição de equipamentos. Compatibilizar separações, suportes e cruzamentos com gases, hidráulica, HVAC e dados; confirmar requisitos de segurança/EMC e alimentação de segurança. Preferir acesso de manutenção sem intervenção sobre paciente ou abertura desnecessária de áreas assistenciais críticas. Não dimensionar largura/altura de eletrocalha nem distância de segregação sem cabos e critérios reais; reserva no forro do JSON é hipótese, não coordenação concluída.

## Verificação

Gerado com Artifact Tool; recálculo e varredura de erros de fórmulas. Teste sintético temporário: 1000VA/200V = 5A e correção por 0,8×0,5 = 12,5A; tensão zero bloqueia saída. As entradas sintéticas foram removidas antes da exportação. Arquivo reaberto pelo mesmo motor, com três abas, e prévias renderizadas. Isso verifica integridade e comportamento no motor disponível; não equivale a ensaio no Excel nativo nem validação de engenharia.
