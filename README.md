# Estudo arquitetônico — atenção primária e bloco cirúrgico complementar

Projeto em desenvolvimento, com modelo editável para SketchUp 2017, pranchas, programa de ambientes e revisões das aulas. A versão mais recente é a **V08**, de 30/11/2026.

## V08 · Acessos da equipe, classificação elétrica e gases

A nova D77 liga a sala técnica C14 à circulação lateral. O mapa e o modelo mostram os dois percursos de equipe até a sala cirúrgica. O cadastro reúne as potências rastreadas, a classificação por atividade e função e os 12 terminais de gases representados.

- [Pacote completo V08](ENTREGA_UBS_CC_V08.zip) e [guia de abertura e revisão](V08/LEIA-ME.md)
- [SketchUp 2017](V08/UBS_CC_V08_2017.skp), [mapa interativo](V08/MAPA_DOS_FLUXOS.html) e [caderno de pranchas](V08/pranchas/CADERNO_PRANCHAS_V08.pdf)
- [Cadastro de instalações V08](V08/CADASTRO_INSTALACOES_V08.xlsx)

## V07 · Fluxos por porta, ambiente e perfil de acesso

O mapa interativo permite escolher um dos 26 percursos, percorrê-lo nos dois sentidos pelo controle de posição e localizar os encontros com outros fluxos. O modelo SketchUp oferece uma cena própria para cada percurso. O atlas reúne portas, origem, destino, sentido e condições de uso em cada folha.

- [Pacote completo da V07](ENTREGA_UBS_CC_V07.zip)
- [Modelo para SketchUp 2017](V07/UBS_CC_V07_2017.skp)
- [Mapa interativo para abrir no navegador após extrair o ZIP](V07/MAPA_DOS_FLUXOS.html)
- [Atlas de fluxos](V07/pranchas/ATLAS_FLUXOS_V07.pdf) e [caderno completo](V07/pranchas/CADERNO_PRANCHAS_V07.pdf)
- [Guia da versão](V07/LEIA-ME.md) e [resultados dos ensaios e controles de cruzamento](V07/AUDITORIA_FLUXOS_V07.md)

## Revisão V06 do centro cirúrgico e das instalações

A divisória entre o preparo de pacientes e a escovação organiza duas entradas independentes na sala cirúrgica. As pranchas mostram a alta e a transferência assistida a partir da recuperação. O modelo, as pranchas e a planilha compartilham os identificadores de 120 pontos elétricos e 11 terminais de gases propostos.

- [Baixar a entrega V06 completa](ENTREGA_UBS_CC_V06.zip)
- [Abrir o modelo no SketchUp 2017](V06/UBS_CC_V06_2017.skp)
- [Consultar as 17 pranchas](V06/pranchas/CADERNO_PRANCHAS_V06.pdf)
- [Ler o memorial ilustrado](V06/MEMORIAL_E_VISTAS_3D_V06.pdf)
- [Consultar a planilha de pontos, circuitos e equipamentos](V06/CADASTRO_INSTALACOES_V06.xlsx)
- [Abrir o guia de arquivos e verificações](V06/LEIA-ME.md)

## Revisão V05 de acessos e fluxos

A vacinação ocupa a primeira porta clínica. O preparo e a antecâmara conduzem à cirurgia no fundo do pavilhão. A equipe dispõe de entrada e vestiário próprios ao norte, e o embarque assistido ocupa a lateral leste. O jardim entre pavilhões permanece contemplativo.

- [Modelo V05 para SketchUp 2017](V05/UBS_CC_V05_2017.skp)
- [Caderno das sete pranchas](V05/pranchas/CADERNO_PRANCHAS_V05.pdf)
- [Memorial de decisões e pendências](V05/MEMORIAL.md)
- [Programa dos ambientes](V05/PROGRAMA_V05.csv)
- [Verificação geométrica](V05/VERIFICACAO_GEOMETRICA_PRANCHAS.json)
- [Vistoria dos 48 ambientes](V05/VISTORIA_48_AMBIENTES.csv)
- [Verificação das louças no modelo reaberto](V05/LOUCAS_REABERTAS.json)

## Versão anterior V04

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

