# Estudo arquitetônico — atenção primária e bloco cirúrgico complementar

Projeto em desenvolvimento, com modelo editável para SketchUp 2017, pranchas, programa de ambientes, rastreabilidade e revisões das aulas. A versão mais recente deste envio é a **V04**, de 16/11/2026. Ainda há melhorias e validações pendentes.

## Comece pela V04

- [Modelo SketchUp 2017](SAIDA_REVISAO_AULAS_8_A_10/modelo/UNIDADE_SAUDE_HA1_REVISAO_V04_2017.skp)
- [Memorial e vistas 3D](SAIDA_REVISAO_AULAS_8_A_10/MEMORIAL_E_VISTAS_3D_V04.pdf)
- [Caderno de pranchas](SAIDA_REVISAO_AULAS_8_A_10/pranchas/CADERNO_PRANCHAS.pdf)
- [Pacote ZIP V04](ENTREGA_REVISAO_AULAS_8_A_10_V04.zip)
- [Leia-me da entrega](SAIDA_REVISAO_AULAS_8_A_10/LEIA-ME_ENTREGA_V04.md)
- [Auditoria visual](SAIDA_REVISAO_AULAS_8_A_10/AUDITORIA_VISUAL_FINAL_V04.md)
- [Validação de reabertura](SAIDA_REVISAO_AULAS_8_A_10/VALIDACAO_REABERTURA_V04.json)
- [Programa e áreas](SAIDA_REVISAO_AULAS_8_A_10/RESUMO_PROGRAMA_V04.csv)

![Prévia da planta mobiliada V04](SAIDA_REVISAO_AULAS_8_A_10/PREVIA_PLANTA_MOBILIADA.png)

## Organização

- `🏥 Instalações Hospitalares/`: material de referência fornecido, aulas e programas.
- `SAIDA_ESTUDO_UBS_CC/`: estudo inicial, decisões de escopo, programa mestre, fontes e scripts.
- `SAIDA_3D_FINAL_2026-11-16/`: etapa de desenvolvimento 3D anterior às revisões.
- `SAIDA_REVISAO_AULAS_3_A_7/`: revisão V03.
- `SAIDA_REVISAO_AULAS_8_A_10/`: revisão V04, mobiliário, instalações preliminares e verificações.

## Situação e limites

Adota-se como hipótese revisável um núcleo de atenção primária com bloco cirúrgico complementar de uma sala. Não corresponde à UBS Porte I padrão nem representa enquadramento sanitário aprovado. Não é projeto executivo ou autorização para obra. Revisão clínica, sanitária e de profissionais habilitados permanece necessária. As tabelas elétricas registram critérios e lacunas; não constituem dimensionamento final de cargas, circuitos ou proteções.

As verificações e os registros de reabertura foram produzidos durante a elaboração local e estão preservados. Este envio ao GitHub verifica integridade e completude dos arquivos versionados, sem nova revisão arquitetônica ou reabertura do modelo.

Os scripts registram o processo e podem conter caminhos absolutos do ambiente original. Revise dependências e caminhos antes de executá-los. Alguns scripts alteram o modelo aberto no SketchUp; trabalhe em cópia.

## Arquivamento

O repositório é privado. Inclui entregas, versões anteriores e referências da pasta. Dependências `node_modules`, caches, backups automáticos `.skb`, temporários, logs de inspeção e o instalador de antivírus foram excluídos do versionamento; os arquivos locais foram preservados. Os arquivos ZIP de entregas existentes são mantidos como pacotes históricos.

## Direitos

Nenhuma licença de redistribuição pública é concedida por este repositório. Materiais didáticos, normas, plugins e referências de terceiros permanecem sujeitos aos direitos e licenças de seus respectivos titulares. Consulte [LICENSE](LICENSE).
