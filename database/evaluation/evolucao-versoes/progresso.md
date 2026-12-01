# Acompanhamento — avaliação da evolução do assistente

Plano: `/Users/rafa.bertao/Downloads/plano-avaliacao-evolucao.md`
Cópia idêntica no repositório: `plano-avaliacao-evolucao.md`
Início: 2026-11-28
Diretório desta avaliação: `database/evaluation/evolucao-versoes/`
Resultados anteriores preservados em: `database/evaluation/results/`

## Ruling

Este plano é um estudo de avaliação com pontos de parada obrigatórios. Ele prevalece sobre execução contínua de planos de implementação. Não preparar worktrees, não executar versões e não fazer chamadas pagas antes da confirmação pedida nas etapas 2 e 5. Não pedir revisão humana das perguntas.

Referências geradas por modelo pago ficam pendentes até a estimativa da etapa 5. A proposta de perguntas pode registrar comportamento esperado e trechos verificados na base sem chamar API.

## Estado do repositório no início

Branch: `feat/thinking-comparison` em `af481ee5` (`feat: add thinking comparison demo`), rastreando `origin/feat/thinking-comparison`.

Há alterações locais não commitadas. Nenhuma foi descartada, sobrescrita ou incorporada por esta avaliação.

Modificados:

- `README.md`
- `backend/config.ini`
- `backend/database_utility.py`
- `backend/evaluate_ragas.py`
- `backend/main.py`
- `backend/tests/test_testset_logic.py`
- `backend/testset_runner.py`
- `database/index_memory.json`
- `lancedb_obgyn/notas_medicas.lance/_versions/latest_version_hint.json`

Não rastreados:

- `backend/evaluation_diagnostics.py`
- `backend/judge_validation.py`
- `backend/reranking.py`
- `backend/tests/test_evaluate_ragas.py`
- `backend/tests/test_evaluation_diagnostics.py`
- `backend/tests/test_judge_validation.py`
- `backend/tests/test_reranking.py`
- `database/evaluation/results/comparacao_ragas_2026-11-21.md`
- `database/evaluation/results/reranker_retrieval_2026-11-21.json`
- `database/evaluation/results/reranker_retrieval_2026-11-21.md`
- `database/evaluation/results/retrieval_experiment.py`
- `database/evaluation/results/retrieval_experiment_2026-11-21.json`
- `database/evaluation/results/retrieval_experiment_2026-11-21.md`
- `database/evaluation/results/run_reranker_experiment.py`
- `database/evaluation/results/testset_10casos_exploratorio.json`
- `database/evaluation/results/window_10casos_exploratorio.json`
- `database/evaluation/results/window_10casos_ragas_exploratorio.json`
- `database/evaluation/results/window_ragas_local_run.json`
- `database/evaluation/results/window_reused_generation.json`
- `database/evaluation/testset_candidates_pending_review.json`
- `docs/PF2.tex`
- `docs/PF2_Final.bib`
- `docs/PF2_Final.md`
- `docs/PF2_Final.tex`
- `docs/bibliographia.bib`
- `docs/template.tex`
- `plano-avaliacao-evolucao.md`

`main` local está em `80734dc6`, dois commits atrás de `origin/main`.

## Decisões do usuário em 2026-11-28, depois do relatório de histórico

- Versões: os seis commits. Sem rótulo de PF1, porque esse marco não está no Git.
- Provedor: Gemini em toda versão que tem o provedor. As duas primeiras ficam no Ollama original.
- Chunking: janela a partir de `dd949d01`. Parágrafo antes disso. O default do código continua parágrafo; a flag é a decisão confirmada.
- Versão final: só `af481ee5`. Sem snapshot local e sem reranker.

## Ruling — worktrees e conjunto

Worktrees foram criadas com `git worktree add --detach` em `.worktrees/evolucao/`. Não foi criado branch novo. O checkout atual permanece em `feat/thinking-comparison`.

O conjunto congelado é `perguntas-origin-RAGAS.json`, hash acima. 76 de 76 trechos aparecem na base atual depois de colapsar espaço e remover negrito Markdown. q002 e q003 só falham na comparação literal por causa de `**`. O arquivo não foi editado.

Referências: a mensagem de `da658696` diz que as perguntas novas foram criadas pelo Gemini. Não há registro de revisão humana.

No baseline, o contexto recuperado não é impresso. Métricas RAGAS que dependem dele ficam indisponíveis nessa versão, em vez de instrumentar o loop. Contexto vazio continua sendo o ramo original "Conversa Geral".

## Decisões do usuário, conjunto de perguntas

- 2026-11-28: as perguntas propostas estão na branch remota `origin/RAGAS`, commit `da658696b704b044c50ec357d9bbda4f39ce21d0` (2026-11-28 19:13:50 -0300, "Mais perguntas", autor victor-rasp-ross). Arquivo: `database/evaluation/testset_reviewed.json`.
- Cópia extraída sem checkout, para não misturar com o working tree: `database/evaluation/evolucao-versoes/perguntas-origin-RAGAS.json`.
- SHA-256: `52ddab9802c2d29172d19f9a74b5b99e3fd7555ac2cb26dbea7891111f9358ac`.
- 37 perguntas (`q001`–`q037`). Categorias no arquivo: simple 11, reasoning 2, multi_step 5, trick_expected_pass 5, adversarial_expected_fail 5, refusal 5, clarification 4.
- O `testset_reviewed.json` da branch atual não foi alterado. Aqui ele tem 5 casos; o conjunto de 37 fica só na cópia da avaliação.
- A geração local de perguntas foi interrompida. Os trechos foram verificados depois: 76 de 76, com a ressalva do negrito em q002 e q003. Ver `conjunto-congelado.md`.

## Ruling — conjunto e avaliador existente

O relatório `02-avaliacao-existente.md` recomenda reaproveitar só q001–q005. Isso fica superado pela decisão do usuário: o conjunto da comparação é o de 37 perguntas em `perguntas-origin-RAGAS.json`. Os cinco casos e as notas antigas (Ollama, window/paragraph, 11/11 e 21/11) não são a linha de base das versões históricas. Custo e commit daquelas gerações estão ausentes.

Os 37 casos têm os campos que `load_cases` exige (`id`, `question`, `reference`, `source_document`, `category`, `supporting_passages` não vazio). Nenhum tem `review_status`, `reviewer` ou `expected_refusal`. No working tree, a ausência de `review_status` não rejeita o arquivo; a rejeição só ocorre se o campo existir e não for `approved`.

`load_samples` em `evaluate_ragas.py` ainda exige cobertura completa e `status` `"ok"`. Adaptação para resultados parciais fica para a etapa 8. Não transformar falha, métrica indisponível ou não aplicável em zero. Contexto capturado vazio é `status` `"ok"` com `retrieved_contexts` `[]`. Contexto não capturado é `status` `"error"` sem essa chave. A chave JSON da relevância da resposta é `response_relevancy`.

## Caminhos dos artefatos

| Artefato | Caminho | Estado |
| --- | --- | --- |
| Progresso | `database/evaluation/evolucao-versoes/progresso.md` | ativo |
| Histórico e candidatos | `database/evaluation/evolucao-versoes/01-historico.md` | concluído; hashes conferidos |
| Avaliação existente | `database/evaluation/evolucao-versoes/02-avaliacao-existente.md` | concluído |
| Perguntas congeladas | `database/evaluation/evolucao-versoes/perguntas-origin-RAGAS.json` | congeladas, 37 casos |
| Nota do conjunto | `database/evaluation/evolucao-versoes/conjunto-congelado.md` | verificação 76/76 |
| Versões e worktrees | `database/evaluation/evolucao-versoes/04-versoes.md` | seis worktrees destacadas |

## Tarefas

Concluídas:

- Conferir que o plano em Downloads é idêntico ao do repositório.
- Registrar o estado Git antes de qualquer alteração de código.
- Criar este diretório, separado de `database/evaluation/results/`.
- Extrair as 37 perguntas de `origin/RAGAS` sem alterar o working tree.
- Registrar o relatório da avaliação existente e a decisão de não reduzir o conjunto aos cinco casos antigos.
- Conferir os seis hashes candidatos com `git rev-parse` e `git merge-base --is-ancestor` contra `origin/main`. `af481ee5` e `eb128655` têm a mesma árvore `4e9950edadbc7bbb18275f557f564803a7a4a551`.
- Confirmar as seis versões, Gemini onde existe, janela a partir de 23 out, e final só commitada.
- Congelar o conjunto e verificar os 76 trechos.
- Criar as seis worktrees destacadas.
- Confirmar a estimativa e iniciar a execução. A chave fica só no ambiente do processo; os logs passam por redação.
- Lote encerrado em 2026-11-29. Cada uma das 222 combinações tem uma resposta ok ou uma falha registrada. Sucessos não serão repetidos.

| Versão | Ok | Falha |
| --- | --- | --- |
| `93e06036` | 35 | 2 (`q014`, `q016`: o cliente atual do Ollama devolve `ToolCall`, e o `json.dumps` de junho quebra. O código antigo não foi alterado.) |
| `23bb8bbb` | 37 | 0 |
| `c40cb620` | 25 | 12, cota diária free tier de `gemini-3.6-flash`, 20 pedidos/dia, após 3 tentativas |
| `dd949d01` | 2 | 35, mesma cota |
| `f01b0917` | 0 | 37, mesma cota |
| `af481ee5` | 0 | 37, mesma cota |

A mensagem da API, na falha de `af481ee5` às 04:00 UTC, pedia espera de cerca de 4 horas. O limite informado é 20 pedidos de geração por dia no free tier de `gemini-3.6-flash`. Restam 121 falhas de cota, então um reset não fecha o lote.

- Nova tentativa em 2026-11-30. `c40cb620` fechou 37/37. `dd949d01` chegou a 4 respostas e parou de novo na cota diária em `q003`. `f01b0917` e `af481ee5` seguem sem resposta. O baseline tinha falhado porque o Ollama estava parado; com o servidor no ar, `q014` e `q016` passaram. `93e06036` e `23bb8bbb` também estão 37/37. Total: 115 ok, 107 falhas de cota. Sucessos não foram repetidos.

Pendentes:

- Repetir as 107 falhas Gemini restantes só depois de outro reset da cota. O teto diário continua 20 gerações.
- Planilha cega, RAGAS e relatório, quando houver decisão de fechar o lote ou quando as versões Gemini estiverem cobertas.

Bloqueadas:

- RAGAS e planilha humana, até o lote de respostas existir.

## Candidatos apresentados em 2026-11-28

PF1 não está no Git. A lista abaixo não inclui uma “primeira versão após PF1”.

| Ordem | Hash | Data | Rótulo |
| --- | --- | --- | --- |
| 1 | `93e0603621a74f1f13423f61fbe63268a622c74a` | 2026-06-15 | Baseline CLI, Qwen2.5, sem thinking, 3 notas |
| 2 | `23bb8bbb340322de20b0b02050fc38212d33dc92` | 2026-10-10 | Qwen3.5, thinking teto 300, RAG, `POST /chat` |
| 3 | `c40cb620e7064fd5f388da483f72e81cc9d663cd` | 2026-10-22 | Gemini `gemini-3.6-flash`, chunking por parágrafo |
| 4 | `dd949d01db4cc9e3002ce991453cee21be6055ce` | 2026-10-23 | `--chunking window` disponível; padrão continua `paragraph`; 16 notas |
| 5 | `f01b0917a8ddbd2c9020a444cacf1ba844cc1c19` | 2026-10-26 | Teto de thinking 1000 |
| 6 | `af481ee55099f5eff5a3e5151f6a657cbae6457d` | 2026-11-21 | Final commitada, teto 4000; mesma árvore que `origin/main` |
A linha de snapshot local ficou de fora por decisão do usuário.

Worktrees em `.worktrees/evolucao/`, HEAD destacado no commit de cada linha.

## Próximos passos

1. Esperar outro reset da cota e repetir só as 107 falhas Gemini, parando de novo no primeiro limite diário.
