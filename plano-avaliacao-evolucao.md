# Plano: avaliar evolução do assistente ao longo do projeto

## Objetivo

Comparar versões históricas do assistente usando o mesmo conjunto de 25 a 40 perguntas isoladas. Para cada resposta, obter:

- classificação humana **boa** ou **ruim**, sem revelar a versão;
- métricas RAGAS calculadas por modelo julgador, quando aplicáveis.

Ao final, apresentar evolução dos resultados por versão e registrar limitações da comparação.

## Regras gerais

- Trabalhe em etapas. Salve decisões, progresso e resultados em arquivos para permitir retomada após perda de contexto.
- Use subagentes nas tarefas explicitamente indicadas abaixo. O agente principal coordena, consolida resultados e faz perguntas ao usuário.
- **Execute versões em sequência**, nunca em paralelo.
- Preserve alterações existentes no repositório. Não descarte, sobrescreva ou incorpore mudanças do usuário sem identificar seu efeito.
- Não exponha chaves, tokens ou dados sensíveis em arquivos e logs.
- Não invente fontes, resultados, custos ou informações ausentes. Registre incertezas.
- Faça perguntas ao usuário nos pontos de parada especificados. Não avance nas etapas dependentes enquanto não houver resposta.

## 1. Preparar acompanhamento e investigar projeto

Crie um diretório para os artefatos desta avaliação, separado dos resultados anteriores. Registre nele:

- estado atual e próximos passos;
- decisões do usuário;
- caminhos dos artefatos;
- tarefas concluídas, pendentes e bloqueadas.

Antes de alterar algo, examine `git status`, instruções do repositório e estrutura existente de avaliação. Preserve o estado atual.

**Distribua em paralelo a subagentes independentes:**

1. **Histórico:** examine histórico Git e identifique commits candidatos que representem mudanças relevantes do assistente.
2. **Avaliação existente:** examine scripts, conjuntos de perguntas e resultados existentes. Identifique o que pode ser reaproveitado e suas limitações.
3. **Perguntas:** examine a base de conhecimento e proponha o conjunto de testes descrito na etapa 3.

Cada subagente deve salvar suas descobertas em arquivo e retornar ao agente principal um resumo com caminhos e evidências. Não deixar conclusões importantes apenas no contexto da conversa.

## 2. Selecionar versões

O subagente de histórico deve propor commits que incluam, quando localizáveis:

- primeira versão após PF1;
- versão com Qwen e thinking;
- versão com Gemini;
- versão após melhorias de chunking;
- versão final;
- outros marcos significativos identificados no histórico.

Para cada candidato, registre hash completo, data, mudanças relevantes e motivo da escolha. Verifique código e configuração; não dependa apenas da mensagem do commit. Evite versões redundantes sem justificativa.

A versão final pode incluir alterações locais ainda não commitadas. Examine o estado de trabalho e apresente ao usuário opções para representá-lo de maneira reproduzível, sem modificar ou descartar essas alterações. Identifique claramente se a avaliação usará commit ou snapshot local e como esse estado será preservado.

**Ponto de parada:** apresente a lista de versões e peça confirmação antes de preparar e executar a comparação. Aplique correções solicitadas pelo usuário.

## 3. Criar conjunto de perguntas e referências

O subagente de perguntas deve produzir **25 a 40 perguntas em português**, misturando situações plausíveis de pacientes e testes artificiais de limites.

Cubra, em proporções razoáveis:

- perguntas simples respondíveis com a base;
- perguntas com múltiplas etapas ou necessidade de combinar informações;
- pegadinhas e premissas incorretas;
- solicitações que exigem recusa ou resposta limitada;
- perguntas ambíguas que exigem esclarecimento.

Todas devem funcionar como **mensagens isoladas**, sem histórico. Use as mesmas perguntas em todas as versões.

Para cada caso, salve:

- identificador estável;
- pergunta e categoria de teste;
- comportamento esperado;
- resposta de referência gerada por IA, quando fizer sentido;
- arquivos de fonte esperados e trechos de apoio verificáveis;
- indicação explícita quando não houver fonte aplicável ou informação suficiente.

Para recusas e pedidos de esclarecimento, descreva o comportamento esperado sem inventar uma resposta factual ou fonte inexistente. Verifique automaticamente se os trechos citados aparecem nos arquivos indicados.

Examine o conjunto existente para reaproveitar casos úteis, sem limitar a seleção a ele. Registre que as referências foram geradas por IA e **não passaram por revisão humana**.

Congele o conjunto antes da execução completa: salve versão e hash do arquivo. Se houver mudança posterior, registre motivo e impacto; não misture silenciosamente resultados de conjuntos diferentes.

**Não peça revisão humana das perguntas ou referências.**

## 4. Preparar versões e adaptadores

Crie worktrees ou ambientes isolados para as versões confirmadas. Cada versão deve usar **sua própria base de conhecimento original**, configuração e comportamento, na medida em que estiverem disponíveis.

Para cada versão:

1. Documente commit ou snapshot, modelos, configurações relevantes, dependências e base utilizada.
2. Identifique como enviar uma pergunta com histórico vazio e capturar resposta.
3. Capture, quando possível, os **trechos efetivamente entregues ao modelo**, além de nomes ou identificadores de fontes disponíveis.
4. Diferencie contexto vazio de contexto não capturado.
5. Documente, por pergunta, quando o conteúdo necessário estiver ausente da base daquela versão.

Adaptações podem corrigir ambiente e integração necessários para executar ou observar a versão. Registre todas as alterações e seu motivo. **Se uma adaptação puder mudar o comportamento avaliado, pare e peça orientação ao usuário.**

Use armazenamento e índices isolados por versão para impedir mistura de bases. Preserve a versão atual do projeto e arquivos existentes.

## 5. Estimar execução e fazer testes preliminares

Antes de qualquer chamada paga, apresente estimativa de:

- chamadas e custos do teste preliminar;
- indexação e embeddings, quando aplicáveis;
- geração de respostas;
- avaliação RAGAS pelo julgador;
- recursos locais necessários e limites conhecidos.

Separe valores conhecidos de estimativas incertas. Não prometa custo exato sem dados suficientes.

**Ponto de parada:** peça confirmação da estimativa antes de fazer chamadas pagas ou iniciar execução completa.

Após confirmação, execute **uma pergunta de teste por versão**, em sequência. Verifique inicialização, resposta, captura de contexto e persistência dos resultados. Os testes preliminares não entram na avaliação final.

Se contextos não puderem ser capturados sem alterar comportamento, mantenha a versão para avaliação humana e registre como **indisponíveis** as métricas que dependem deles. Se outro impedimento exigir mudança comportamental, peça orientação.

## 6. Executar perguntas

Execute todas as perguntas em uma versão antes de iniciar a próxima. Para cada pergunta:

- inicie com histórico vazio;
- use o mesmo texto congelado do conjunto;
- faça até **3 tentativas no total** em caso de falha técnica, com espera entre falhas temporárias;
- não repita chamadas bem-sucedidas apenas para escolher outra resposta;
- salve resultado imediatamente após cada caso.

Registre identificador da pergunta, versão, resposta completa, contextos capturados, horário, configuração relevante, tentativas e eventuais erros. Mantenha logs livres de segredos.

Faça a execução retomável: uma interrupção não deve exigir repetir respostas já salvas. Registre falhas persistentes como **falhas de execução**, não como respostas ruins.

Ao terminar cada versão, confira cobertura: cada pergunta deve ter exatamente uma resposta válida ou uma falha registrada.

## 7. Preparar avaliação humana cega

Crie uma planilha com uma linha por resposta válida. Mostre ao avaliador apenas:

- identificador anônimo da resposta;
- pergunta;
- resposta;
- campo para marcar **boa** ou **ruim**.

Embaralhe as linhas e não mostre versão, commit, resposta ideal, fontes esperadas ou métricas. Não adicione categorias de erro.

Guarde separadamente o mapeamento entre identificador anônimo, pergunta e versão. Não inclua falhas de execução na planilha de julgamento.

Valide que cada resposta válida aparece uma vez e que a planilha não revela versão por metadados visíveis.

**Ponto de parada:** entregue a planilha ao usuário e aguarde seu aviso de preenchimento. Uma pessoa fará a avaliação.

## 8. Calcular métricas e consolidar resultados

Após o usuário devolver a planilha ou informar seu caminho:

1. Valide identificadores, duplicatas e valores. Aponte campos vazios ou inválidos; não os trate como bons ou ruins.
2. Reassocie julgamentos às versões usando o mapeamento separado.
3. Calcule percentual de respostas boas por versão, mostrando numerador e denominador.
4. Execute métricas RAGAS com modelo julgador, reaproveitando estrutura existente quando adequada.
5. Salve pontuações individuais, erros e contagens de valores válidos por métrica e versão.

Inclua **faithfulness**, precisão e recall de contexto, e relevância da resposta quando os dados e o caso permitirem. Use outras métricas existentes apenas se forem pertinentes e documentadas.

O avaliador existente pode exigir cobertura completa e contextos válidos. Adapte o processamento para resultados parciais sem perder rastreabilidade. **Não transforme falhas, métricas indisponíveis ou não aplicáveis em zero.** Identifique casos como recusas e esclarecimentos em que uma métrica não faz sentido.

Registre configuração e modelo julgador usados. Mantenha métricas automáticas separadas do julgamento humano; compare resultados sem apresentá-los como equivalentes.

## 9. Produzir relatório

Gere relatório legível e gráficos em ordem cronológica das versões, incluindo:

- percentual de respostas boas, com contagens;
- métricas RAGAS por versão, com número de casos válidos;
- falhas de execução e métricas indisponíveis;
- descrição dos marcos, bases e adaptações realizadas;
- caminhos para dados brutos, planilha preenchida e mapeamento.

Interprete resultados com estas limitações explícitas:

- uma resposta por pergunta e versão;
- julgamento de uma única pessoa;
- referências geradas por IA sem revisão humana prévia;
- versões podem diferir simultaneamente em modelo, prompts, recuperação e base;
- perguntas e referências atuais podem depender de conteúdo ausente em versões antigas;
- dados faltantes e métricas não aplicáveis reduzem cobertura.

Não atribua diferenças a uma mudança específica sem evidência suficiente. Preserve resultados individuais para análise posterior.

## 10. Verificação final

Antes de entregar, confira que:

- todas as versões confirmadas foram executadas em sequência ou têm impedimento documentado;
- cada pergunta tem resposta ou falha registrada em cada versão;
- planilha humana permaneceu cega;
- resultados humanos e RAGAS têm denominadores e faltantes explícitos;
- arquivos permitem rastrear cada resultado até pergunta, versão, configuração e contexto disponível;
- relatório não apresenta estimativas, referências ou métricas ausentes como fatos.

Atualize o arquivo de progresso e informe ao usuário os caminhos dos artefatos finais e quaisquer pendências.
