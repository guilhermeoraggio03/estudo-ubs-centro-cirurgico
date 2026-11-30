# Revisão da Aula 7 — introdução aos circuitos elétricos

## Alcance e evidências
A fonte é **ID 05**, `Aula7_1_Introducao_Circuitos_eletricos_3Q_2026_v03.pdf`, páginas físicas 1–54; não é o ID 07, Aula 10 de condutores. Leitura de `auditoria/aulas/05/texto_integral.txt`, inspeção visual das páginas 36 e 49 e cotejo com `auditoria/LEITURA_AULAS.md`, JSON v02 e as planilhas originais. A página 36 vincula a decisão a procedimento, partes aplicadas e consequência da interrupção. A página 49 identifica sua bancada como exemplo e ressalva transitórios, autonomia e proteção: seus resultados não são dados desta unidade.

A planilha entregue relaciona cada equipamento representado no JSON aos marcadores existentes **do mesmo ambiente**, sem afirmar que exista ponto exclusivo, instalação ou alimentação já atribuída. Há marcadores sem equipamento identificado e equipamentos que podem ser passivos; confirmar necessidade, localização e quantidade. `N` é reserva normal, `E` reserva de segurança sujeita à decisão, `IT?` hipótese de sistema IT. A consulta às planilhas originais é fonte de estrutura e exemplos, não evidência de carga ou de circuito deste projeto. O inventário mantém dados técnicos pendentes, incluindo fabricante, modelo, tensão, fases, frequência, W/VA, fator de potência, corrente de partida e manual, além de uso, simultaneidade, consequências de perda e necessidade de continuidade.

## Hipóteses e limites
Grupo clínico depende de procedimento e partes aplicadas; classe de energia depende da consequência da interrupção e tempo de restabelecimento. Ambos estão **não confirmados**, inclusive C10 e C11. IT é uma solução de isolação/supervisão, não sinônimo de energia de segurança ou UPS. A geometria propõe C14 como reserva técnica, não prova capacidade, acesso adequado ou viabilidade de separação das instalações; validar espaço, ventilação, afastamentos, manutenção e conflito HVAC. Nenhuma potência, quantidade de circuitos, bitola, proteção, autonomia ou carga de fabricante foi estabelecida. O conteúdo das aulas é didático; aplicação normativa requer consulta ao texto integral aplicável e validação dos responsáveis técnico e clínico.

## Unifilar conceitual — arquitetura a decidir

```text
Rede / entrada [existência e características a confirmar]
  └── distribuição normal [reserva, sem dimensionamento]
        ├── cargas normais [atribuição pendente]
        └── alimentação de segurança [fonte, transferência e autonomia pendentes]
              ├── cargas de segurança [atribuição e tempo pendentes]
              └── eventual sistema IT médico [seleção, localização e circuitos pendentes]
                    └── cargas específicas [seleção clínica e engenharia pendentes]
```

O diagrama não determina interligação física, esquema de aterramento, proteção ou exclusividade de alimentação; a arquitetura final pode exigir caminhos distintos. Reservas de espaço para quadros e rotas técnicas não constituem quadros ou cabos instalados.

## Modelo e encaminhamento
`scripts/infra_v03.rb` oferece `InfraV03.adicionar(model)` para incorporar ao modelo ativo, sem salvar/reabrir. Acrescenta grupo independente de linhas no nível 3,05 m e textos identificados como hipótese; aplica coordenadas locais do JSON transladadas +5 m em X e +7 m em Y. Linhas e legendas não ocupam piso nem integram a contagem de equipamentos; posição em forro, interferências, altura livre, acessibilidade e manutenção exigem compatibilização, não são aprovadas pela representação. As linhas não são eletrocalhas dimensionadas. A área de manutenção é uma anotação de reserva sem polígono executável; dimensões e localização devem ser definidas após coordenação. Evitar considerar os rótulos de C14 prova de existência de quadros ou sistema IT.

Para fechar o projeto: assistência define procedimentos e risco de interrupção; engenharia clínica fornece inventário e manuais; elétrica estabelece pontos, distribuição, suprimento, esquema e proteção; arquitetura/HVAC coordena espaço e acesso; equipe valida operação e manutenção. Registrar fonte e responsável de cada decisão na planilha antes de dimensionar.
