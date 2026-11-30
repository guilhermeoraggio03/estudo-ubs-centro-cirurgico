ESTADO FINAL: as seis colisões de arcos posteriormente detectadas foram corrigidas por portas de correr e rechecadas. REVISAO_ENTREGA_2D.md contém a auditoria final prevalecente.

AVISO DE REVISÃO POSTERIOR: a conferência final corrigiu a convenção dos arcos verticais e identificou seis colisões. Ver REVISAO_ENTREGA_2D.md, que prevalece quanto aos arcos.

# Revisão independente atualizada - H-A1

## Resultado da segunda conferência

Revisão somente leitura do programa_geometria.json atual e das decisões de escopo. Foram verificados 46 ambientes, 118 registros de mobiliário/equipamentos, 56 aberturas e 15 rotas. As áreas dos polígonos conferem com area_proposta (tolerância 0,01m²), soma 871,22m². C06 tem caixa envolvente 3,60x 4,00m e polígono emL de 8,64m²; usar a área do polígono, não 14,40m².

Os seis conflitos da primeira revisão foram corrigidos: U02 agora é vestíbulo, D01 liga corretamente U02 ao exterior e o balcão foi transferido para U01; F08 passa emy 15 com D52 reposicionada; assentos C01 saíram da entrada; estante e bancada M01 estão separadas; giros sanitários foram reposicionados; chegada F01 ao acolhimento deixou de atravessar cadeira. A janela conflitante da entrada APS foi retirada. Nenhum equipamento físico sobrepõe outro no mesmo ambiente; projeção de foco e subárea sanitária não são tratadas como objetos físicos colidentes.

Os círculos verdadeiros de giroØ1,50m foram testados contra caixas dos equipamentos: nenhuma interseção superior a 0,001m² na versão atual. Isso verifica uma condição geométrica, sem comprovar áreas de transferência, barras, alturas ou acessibilidade normativa integral.

## Portas técnicas - correção verificada

D-T01 e D-T03 foram alteradas para lado=-1, abrindo para o exterior. A segunda execução do script sobre o hash final indicado abaixo não apresenta interseção de arco com T01-CP ou T03-GAS. Os conflitos de varredura de aproximadamente0,341m² e0,549m² detectados na versão anterior foram resolvidos. As condições técnicas específicas dos abrigos permanecem a validar pelo responsável técnico.

Todas as aberturas tocam seus ambientes declarados com tolerância0,101m (meia espessura de parede). D-U17S é relação internaU17-U17 de uma subárea, devendo aparecer com legenda clara. O teste de arcos usa hinge no extremo inferior do vão, folhas iguais em portas duplas e lado como sentido de abertura; é verificação geométrica por convenção, não certificação de ferragens, acessibilidade ou saída de emergência.

## Conferência das quinze rotas

Todas as linhas centrais, exceto a travessia intencional das máquinas em F09, estão livres das caixas físicas de mobiliário/equipamentos. Nenhuma das rotas comuns intercepta parede ao nível do piso. Comprimentos abaixo são da polilinha, não distância efetiva de roda/maca nem tempo assistencial.

| Fluxo | Comprimento | Avaliação atual |
|---|---:|---|
|F01|14.40m|Entrada APS por vestíbulo e acolhimento, sem choque com balcão/cadeira.|
|F02|30.61m|Admissão via C01, CP, C05, CX e CR até cirurgia; entrada livre.|
|F03|7.50m|Cirurgia-RPA curta por CR; testar curva de maca e acompanhante em projeto detalhado.|
|F04|28.55m|Inclui barreira C06 e aproximação à escovação C09. Final ainda em CR; indicar continuação pela D49 à cirurgia como sequência funcional.|
|F05|10.40m|Material esterilizado M01-CR-C10 por circulação controlada.|
|F06|30.90m|Contaminado contido C10-CS-faixa externa norte-M03. Exige acondicionamento e rota externa protegida.|
|F07|15.70m|Resíduos CC via C12/CS para abrigo T02; coleta das demais origens é operação a detalhar.|
|F08|25.20m|Remoção desvia das duas macas pelo espaço livre y 15 e D52.|
|F09|5.70m|Processo material M03-M02-M01 por lavadora/autoclave barreira; não é rota de pessoas.|
|F10|33.20m|Agora começa em U08 e sai por D12, UC e faixa norte para M03.|
|F11|28.80m|Agora parte do pass-box D62 e termina no almoxarifado U21 pela D-ALM; rótulo ainda menciona ponto no jardim, mas destino geométrico está correto.|
|F12|5.30m|Acompanhante fica na espera, entrada sem cadeira no trajeto.|
|F13|13.00m|Manutenção periférica até C14; representa uma rota de exemplo, não todos os serviços técnicos.|
|F14|47.40m|Acrescentada coleta RSS APS com janela operacional; mesmo UC clínico exige contenção e controle temporal.|
|F15|31.81m|Acrescentada alta RPA-CR-CX-C05/troca-CP-espera-exterior após liberação clínica.|

Os 118 objetos são símbolos preliminares e não incluem todos os insumos, carrinhos e afastamentos operacionais. Linhas livres não comprovam envelope de maca 0,90x 2,10m em curva. F08 tem corredor claro na frente das posições RPA, mas deverá ser simulado saindo de cada leito ocupado com equipamentos e equipe. F02/F15 atravessam preparo de forma coerente; alta é evento posterior à liberação, não atalho para pacientes sem recuperação concluída.

F06/F10/F14 e F11 usam a faixa norte em momentos/recipientes distintos. O estudo não deve apresentar isso como segregação física absoluta. A proposta é transporte contido, volumes protegidos, controle de acesso e temporização. O sanitário de paciente preparado/RPA e os procedimentos de transporte interno precisam ser definidos na operação, sem ampliar o programa a hospital geral.

## Barreiras CME e pass-box: diferença entre interface e porta de pessoas

M03 sujo -> M02 preparo/esterilização -> M01 armazenamento é ordem espacial coerente. Lavadora M03-LAV atravessa a faixa M02/M03 y 26,0..26,2; autoclave M02-AUT atravessa M01/M02 y 23,2..23,4. A atribuição do corpo da máquina a um único ambiente gera área fora do polígono, mas isso é esperado em equipamentos de barreira, não erro de encaixe convencional. F09 cruza as máquinas intencionalmente.

Na decomposição paredes_blocos, a linha F09 ainda intercepta 0,40m de parede ao piso (duas interfaces 0,20m), e F11 intercepta 0,20m na interface D62. Se o modelo representa apenas o bloco de parede e a caixa da máquina/pass-box, a documentação deve deixar explícito que o detalhe de abertura, guarnição/selagem e instalação do equipamento não foi resolvido. Não modelar F09 como passagem humana. D62 é pass-box intertravado para volumes, não entrada direta de pessoal no estéril. Esta condição não impede a leitura conceitual, mas não pode ser descrita como interface executiva pronta.

O acesso de pessoal limpo éCR -> M02/D57 eCR -> M01/D56; sujo entra por D58 externo. D45 e D61 estão agora identificadas SOMENTE SAÍDA DE EMERGÊNCIA, sem entrada cotidiana, reduzindo o bypass da barreira no discurso. Ferragens, alarme e operação permanecem a validar. Entrada/higienização/troca e saída dos operadores CME, sem cruzar sujo para limpo por atalhos, ainda dependem de protocolo e definição técnica. Equipamentos de barreira e a classeII são hipóteses, não confirmação de capacidade/processo sanitário.

## Programa de apoio e matriz das aulas

DMLs estão presentes U20/C13; enfermagem está representada no posto C11; utilidades C12/U08, apoio anestesia C08, coordenação C04 e administração/equipe U16 existem. Não repetir alegação de ausência total de apoios. O mobiliário de DML e utilidades continua genérico: bancada não demonstra tanque, despejo, guarda de carro e separação operacional. Especificar nos próximos detalhamentos sem transplantar lista hospitalar inteira.

A relação C10-C11 viaCR/F03 de 7,50m eCME-C10 via M01/CR/F05 de 10,40m é ligação direta por circulação controlada; não são salas com parede comum. A matriz das aulas admite hall/corredor direto para peso 3: justificar o sentido adotado. Relações de UTI/internação/necrotério continuam inaplicáveis à alternativa A; remoção pactuada não equivale a UTI adjacente. Copa U18 permanece separada do núcleo cirúrgico/CME por pavilhões.

U01 foi corrigida para 8assentos e reserva de cadeira de rodas; C01 contém 8assentos, mas as duas posições para cadeira de rodas declaradas são reserva a dimensionar, não objetos desenhados. U06 conserva símbolo genérico de maca, sem detalhe de biombo/ginecologia. U11 tem mesa sem cadeiras representadas; essas são lacunas de representação e operação, não novos bloqueios geométricos de implantação.

## Limites e reprodutibilidade

Script próprio auditoria/revisar_geometria.py calcula áreas, interseções físicas, círculos de giro, segmentos de portas, colisões de linhas de fluxo e setores convencionais de abertura. Não modifica os dados nem o renderer/modelos. Normas, equipamentos reais, HVAC, gases, esquemas elétricos, capacidade CME, acessibilidade completa e licenciamento ficam com responsáveis técnicos/agente normativo. A aprovação aqui é apenas da coerência preliminar após as correções descritas, com os sentidos das portas técnicas corrigidos e as interfaces claramente marcadas como pendentes.

SHA256 do JSON examinado: 00ed 68e 6655796115ba 0285768469c 140b 9f 8ac 2825f 0f 869f 5fa 281dfee 1f 2b
