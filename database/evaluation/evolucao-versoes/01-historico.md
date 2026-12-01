# Histórico do assistente — candidatos de versão

Investigação somente leitura em 2026-11-28. Nenhum checkout, stash, reset, commit, add ou push. O único arquivo gravado por esta investigação é este relatório.

Estado conferido no início:

- Branch `feat/thinking-comparison`, HEAD `af481ee55099f5eff5a3e5151f6a657cbae6457d`, assunto `feat: add thinking comparison demo`. Igual a `origin/feat/thinking-comparison`.
- `main` local `80734dc65b571bb3ceae091e921dc9d374c2e917`, dois commits atrás de `origin/main` (`eb128655e5283aae3912edc42fd561e397a7c049`).
- Árvore de `af481ee55099f5eff5a3e5151f6a657cbae6457d` e de `eb128655e5283aae3912edc42fd561e397a7c049` é a mesma (`4e9950edadbc7bbb18275f557f564803a7a4a551`). O merge não muda o código em relação ao HEAD.
- Há alterações locais não commitadas. Nada foi descartado nem incorporado.

## Método

Comandos de leitura usados:

- `git status`, `git branch -vv`, `git branch -a`, `git rev-parse`
- `git log --all --date=short --pretty=format:'%h %ad %ci %d %s'`
- `git log --all --grep=...` para PF1, PF2, qwen, thinking, chunk, gemini, ollama, embedding, prompt
- `git log -S` em `backend/ollama_interaction.py`, `backend/main.py` e `backend/config.ini` (`think=`, `max_think_tokens`, `--chunking`, `agent_prompt`, `PF1`)
- `git merge-base --is-ancestor` para saber o que está em `origin/main`
- `git show <rev>:<arquivo>` e `git diff <a> <b> --stat` em `backend/config.ini`, `database_utility.py`, `chunking.py`, `ollama_interaction.py`, `gemini_interaction.py`, `providers.py`, `main.py`, `retrieval_logic.py`
- `git ls-tree -r --name-only` para notas `.md`
- `git diff` e `git diff --stat` do working tree, sem imprimir segredos

Datas abaixo são `git show -s --format=%ci`. Hashes são `git rev-parse`.

## Marcos buscados

| Marco | Resultado |
| --- | --- |
| Primeira versão após PF1 | Não localizado. Ver evidência abaixo. |
| Qwen e thinking | Localizado. Primeiro código de thinking na main: `95cb9513` (2026-09-06), ainda sem retrieval. Primeiro com RAG: `68abf1a0` (2026-09-07). Versão recomendada para executar: `23bb8bbb` (2026-10-10), com `POST /chat` e limiar que permaneceu. |
| Gemini | Localizado. Entra na main em `60a6c5af` (2026-10-19) como `gemini-3.8-flash`. O identificador que permanece é `gemini-3.6-flash`, a partir de `c40cb620` (2026-10-22). |
| Depois das melhorias de chunking | Localizado na main em `b9d7f513` (2026-10-23). A estratégia `window` é opcional; o padrão continua `paragraph`. Recomendado o merge seguinte, `dd949d01`, que conserva esse código e amplia a base. |
| Versão final commitada | `af481ee5` / `eb128655` (mesma árvore, 2026-11-21). Teto de thinking 4000 e parâmetros opcionais na requisição. |
| Versão final com working tree | Não é um commit. Snapshot local sobre `af481ee5`. |
| Outros marcos | Teto de thinking 300 → 1000 em `ba3d5c56`, já contido no merge `f01b0917` (2026-10-26). Base de 14 para 16 notas em `dd949d01`. Indexação do arquivo inteiro entre `1faffeb3` (2026-09-14) e `0bade34a` (2026-09-27), revertida. Chunking fixo 500/100 em `17488b6f` (2026-10-05), fora da main. |

### PF1 — não localizado

Busca:

- `git log --all --grep=PF1` só encontra a mensagem de `aee3ebd1d20dbde32c22351bc7a1c0af4441349b` (2026-10-27 22:31:09 -0300), `feat(frontend): base the concept descriptions on the PF1 presentation`. É um slide de apresentação. `git grep PF1` nesse commit, em `*.md`, `*.tsx`, `*.ts` e `*.json`, não achou a string no conteúdo.
- `git log --all -S PF1` só casou o objeto de stash `80e5b86f` (2026-10-10), e os caminhos são binários de `backend/.venv` e `frontend/node_modules`, não um marco do assistente.
- Não há tag nem commit cujo assunto diga que o assistente passou a ser a versão pós-PF1.
- Busca por `PF1` em `docs/` do working tree (incluindo `docs/PF2_Final.md` e `docs/PF2.tex`, não rastreados) não achou a string.

O que o histórico mostra, sem rotular de PF1: o assistente de terminal nasce em `97203faa` (2026-06-11) e é ajustado em `93e06036` (2026-06-15) e `70112b1c` (2026-06-21). O próximo conteúdo relevante é a reenvio de agosto (`6bdab662`, 2026-08-22), com `app.py` igual ao de `70112b1c` (`git diff --stat` vazio nesses `.py`). O backend com RAG recomeça em setembro. Sem uma data ou commit de PF1 no repositório, não dá para apontar “a primeira versão depois do PF1”.

## Candidatos recomendados

Ordem cronológica. A versão final com alterações locais não tem hash.

| Ordem | Hash completo | Data | Rótulo | Por que entra |
| --- | --- | --- | --- | --- |
| 1 | `93e0603621a74f1f13423f61fbe63268a622c74a` | 2026-06-15 18:38:31 -0300 | Baseline CLI, Qwen2.5, sem thinking | Primeiro assistente estável na linha da main, anterior ao backend FastAPI. |
| 2 | `23bb8bbb340322de20b0b02050fc38212d33dc92` | 2026-10-10 22:19:33 -0300 | Qwen3.5 com thinking e RAG | Comportamento Qwen+thinking que permanece até o Gemini, já chamável por `POST /chat`. |
| 3 | `c40cb620e7064fd5f388da483f72e81cc9d663cd` | 2026-10-22 12:37:40 -0300 | Gemini 3.6-flash | Identificador Gemini que os commits seguintes mantêm, ainda sem chunking por janela. |
| 4 | `dd949d01db4cc9e3002ce991453cee21be6055ce` | 2026-10-23 10:07:17 -0300 | Chunking por janela disponível e base de 16 notas | Primeiro ponto da main com a melhoria de chunking e com as duas notas que ficam até o HEAD. |
| 5 | `f01b0917a8ddbd2c9020a444cacf1ba844cc1c19` | 2026-10-26 14:35:51 -0300 | Teto de thinking 1000 | Merge na main do aumento de `max_think_tokens` de 300 para 1000. |
| 6 | `af481ee55099f5eff5a3e5151f6a657cbae6457d` | 2026-11-21 08:36:05 -0300 | Final commitada (teto 4000) | HEAD e mesma árvore que `origin/main`. |
| 7 | snapshot local, sem hash | observação em 2026-11-28 | Final com working tree | Código de reranker e índice local marcado como `window`. Não usar no lugar da linha 6 sem dizer que é snapshot. |

`eb128655e5283aae3912edc42fd561e397a7c049` (2026-11-21 08:37:20 -0300, `Merge pull request #46`) é o mesmo código que a linha 6. Serve como ponteiro de `origin/main`, não como versão extra.

### 1. Baseline — `93e0603621a74f1f13423f61fbe63268a622c74a`

Assunto: `Versao menos delirante`. Ancestral de `origin/main`.

O que o código faz:

- Não existe `backend/`. O chat é o loop de terminal em `app.py` (`iniciar_terminal`, `input`). Não há `POST /chat` nem WebSocket.
- Modelo: `ollama.chat(model="qwen2.5:7b")` na resposta, na validação de ferramenta, na crítica e no refinamento. Não há parâmetro `think`. Não há `qwen3.5`.
- Há um ciclo de crítica e refinamento quando a resposta é texto.
- Prompt de sistema lido de `config_agente.md`, com fallback curto no código.
- Embeddings em `config.py`: `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, CPU. `DB_PATH = ./lancedb_obgyn`. `NOTES_DIR = ./my_notes`.
- Indexação em `indexador.py`: parágrafos separados por linha em branco.
- Busca em `buscador.py`: híbrida, `limit(3)`, descarta hit com `_distance` acima de `LIMITE_DISTANCIA_MAXIMA = 1.1`.
- Notas indexáveis nesse diretório: `my_notes/diabetes_gestacional.md`, `my_notes/plano_de_parto.md`, `my_notes/pre_eclampsia.md`. `patient_notes/plano_parto.md` existe no commit, mas `NOTES_DIR` não aponta para essa pasta.

Motivo: é a primeira versão da main em que o assistente já não usa o fallback `llama3.2:3b` da versão de 11 de junho e já aperta a distância da busca (0.95 → 1.1). Serve de baseline anterior a Qwen3.5, thinking e FastAPI. Não é “pós-PF1”; esse marco não aparece no Git.

### 2. Qwen e thinking — `23bb8bbb340322de20b0b02050fc38212d33dc92`

Assunto: `feat: reformtar estrutura para usar endpoints idempotentes`. Ancestral de `origin/main`.

O que o código faz:

- Modelo efetivo: `config.get("model", "model_test", fallback="qwen3.5:9b")`. Em `backend/config.ini`: `model_base = qwen2.5:7b`, `model_test = qwen3.5:9b`. O chat usa `model_test`. Não há seção `[gemini]`.
- Thinking: `chat_with_thought_limit(..., MAX_THINK_TOKENS=300)`. A primeira `ollama.chat` manda `num_predict` 300, `presence_penalty` 1.6, `temperature` 0.6, sem argumento `think`. Se o conteúdo volta vazio, uma segunda chamada usa `think=False` e pede a resposta final em inglês (`Based on your reasoning above...`).
- Embeddings ainda fixos em MiniLM dentro de `database_utility.py`. Não há `google_embeddings.py` neste commit.
- Chunking: parágrafos por `\n\n`. `config.ini` não tem `CHUNK_SIZE` nem `CHUNK_OVERLAP`.
- Retrieval: híbrido, `limit(10)`. `SCORE_MINIMO = 0.015` está no código (lido em `database_utility.py` deste commit).
- Base configurada: `DB_PATH = ../lancedb_obgyn`, `NOTES_DIR = ../database/data_files`, `MEMORY_FILE = ../database/index_memory.json`. A contagem de `.md` não foi refeita neste commit. O ancestral `0bade34a` (2026-09-27) e o descendente `60a6c5af` (2026-10-19) têm os mesmos 14 arquivos em `database/data_files`.
- Prompt: `create_payload` lê `config_agent.md` e, se o arquivo falta, cai em `prompt_sistema` do `config.ini`. O blob `backend/config_agent.md` neste período é o mesmo que segue até o HEAD (`7bb74c1c7d9a85f1a81d9e77c4083a7bdf21416d` em `68abf1a0`, em `b9d7f513` e em `af481ee5`).
- Chat: `POST /chat` com `messages` (`sender`, `content`). O histórico são todas menos a última; a última é a pergunta. Também existe `WS /ws/chat`. Não há `--provider`.

Motivo: é a versão Qwen3.5 com thinking e RAG já exposta em HTTP, com o limiar 0.015 que substituiu o 0.02 de 7 de setembro, e ainda sem Gemini e sem janela de chunking. Para uma pergunta isolada, o corpo é uma única mensagem.

### 3. Gemini — `c40cb620e7064fd5f388da483f72e81cc9d663cd`

Assunto: `Update gemini LLM model version in config`. Ancestral de `origin/main`.

O que o código faz:

- `--provider` é obrigatório (`ollama` ou `gemini`), desde `064ba7e8` / merge `60a6c5af`.
- Ollama continua `model_test = qwen3.5:9b`, thinking com teto 300 no código (ainda não existe `max_think_tokens` no `config.ini`).
- Gemini em `config.ini`: `llm_model = gemini-3.6-flash`, `max_output_tokens = 8192`, `thinking_level = low`, `request_timeout_seconds = 60`. `gemini_interaction.py` passa `ThinkingConfig(thinking_level=...)` com essa chave. Não há `stream_thinking_level` ainda.
- Embeddings acompanham o provedor (`providers.py`): `ollama` → `local_embeddings` / MiniLM; `gemini` → `google_embeddings` / `gemini-embedding-001`, `embedding_dimensions = 768`.
- Base e chunking: os mesmos caminhos `../lancedb_obgyn` e `../database/data_files`. Sem `CHUNK_SIZE` no `config.ini`. A indexação segue por parágrafo. Sem `--chunking`.
- Chat: `POST /chat`, `POST /ping`, `WS /ws/chat`.

Motivo: é o commit em que o modelo Gemini passa ao nome que permanece (`gemini-3.6-flash`), três dias depois da entrada do provedor. Para observar Gemini de fato é preciso subir com `--provider gemini`; isso também troca o embedding. Com `--provider ollama` o chat continua no Qwen3.5.

### 4. Chunking e base — `dd949d01db4cc9e3002ce991453cee21be6055ce`

Assunto: `Merge pull request #36 from rafinh-be/feat/codex-port-knowledge`. Ancestral de `origin/main`.

O merge anterior imediato, `b9d7f513c60b476871618438c7689b17e3d26e28` (2026-10-23 10:06:44 -0300, PR #35), é o que coloca o chunking novo na main. Entre `b9d7f513` e `dd949d01`, `git diff --stat` em código de chat/chunking/modelo é só `backend/config.ini` (+12 linhas): a seção `[evaluation]` com `TESTSET_PATH` e `prompt_geracao_testset`. Isso não entra no `POST /chat`. O diff de base adiciona:

- `database/data_files/abordagem_pre_natal.md`
- `database/data_files/causas_obito_materno_e_prematuridade.md`

Passa de 14 para 16 notas em `database/data_files`. Essas 16 seguem até `af481ee5`. `my_notes/` e `patient_notes/` continuam no repositório; o código indexa `NOTES_DIR`.

Comportamento de chunking, lido em `b9d7f513` e conferido de novo pelas flags de `dd949d01:backend/main.py` e pelas chaves que `f01b0917` ainda tem:

- `--chunking` aceita `paragraph` ou `window`, padrão `paragraph`.
- `CHUNK_SIZE = 500`, `CHUNK_OVERLAP = 100` em `config.ini` (presentes em `b9d7f513` e em `f01b0917`).
- `chunk_text`: `paragraph` corta em parágrafos e ignora tamanho e overlap. `window` junta parágrafos até o tamanho e, se um parágrafo passa de 500 caracteres, corta com overlap de 100.
- Retrieval: híbrido, limite 10, `MIN_SCORE = 0.015` (`select_chunks` descarta score abaixo disso).
- Gemini e Qwen como na seção 3, com `thinking_level = low`. `max_think_tokens` ainda não está no config; o teto Ollama segue 300 no código até `ba3d5c56`.
- Prompt padrão: `--agent_prompt` default `config_agent.md`. `config_agent_v2.md` existe (clarificação de pergunta ambígua, commits `455c9d9c` e `ec83a6f8`, ancestrais deste merge) e só vale se o processo for iniciado com esse arquivo.
- Chat: `POST /chat` e `WS /ws/chat`. `--provider` obrigatório.

Motivo: um único commit representa a melhoria de chunking já na main e a base que os commits posteriores usam. A melhoria de janela não muda a indexação padrão. Para comparar o efeito é preciso subir com `--chunking window`. Sem a flag, a indexação continua por parágrafo, como em `23bb8bbb`, mais as duas notas e o filtro `MIN_SCORE` configurável.

### 5. Teto de thinking 1000 — `f01b0917a8ddbd2c9020a444cacf1ba844cc1c19`

Assunto: `Merge pull request #39 from rafinh-be/feat/thinking-stream`. Ancestral de `af481ee5` e de `origin/main`.

O aumento do teto está em `ba3d5c56a9ef536c7ab2f259317b22b5e4bf8dab` (2026-10-26 12:23:56 -0300, `fix(backend): raise the Ollama thinking cap and retry an empty final answer`), contido neste merge. O merge ainda altera o retorno do Ollama para um dicionário simples (`plain_answer`); o diff `ba3d5c56..f01b0917` em `ollama_interaction.py` é essa embalagem, não outro modelo.

O que muda em relação à seção 4:

- `config.ini`: `max_think_tokens = 1000`. A função usa esse valor (fallback 300 se a chave faltar).
- A primeira chamada continua sem `think=` explícito, com `num_predict` igual ao teto. A segunda chamada, se o conteúdo vem vazio ou `done_reason != stop`, usa `think=False`. O pedido de continuação passa a ser em português.
- Gemini ganha `stream_thinking_level = medium`, usado em `chat_stream`. O `POST /chat` não-stream segue `thinking_level = low`.
- Nova rota `POST /chat/stream`. `POST /chat` e `WS /ws/chat` continuam.
- Modelos, chunking padrão, `MIN_SCORE`, caminhos da base e prompt padrão iguais aos da seção 4 (`model_test = qwen3.5:9b`, `llm_model = gemini-3.6-flash`, `CHUNK_SIZE = 500`, `CHUNK_OVERLAP = 100`, `MIN_SCORE = 0.015`).

Motivo: o teto de 300 para 1000 muda o quanto a primeira chamada do Qwen3.5 pode gerar, inclusive o thinking. Fica entre o chunking e o teto 4000 da versão final. Não substitui a seção 4, porque aqui o chunking por janela já existe e o que muda é o orçamento de thinking.

### 6. Final commitada — `af481ee55099f5eff5a3e5151f6a657cbae6457d`

Assunto: `feat: add thinking comparison demo`. HEAD. Mesma árvore que `origin/main` `eb128655e5283aae3912edc42fd561e397a7c049`.

`git diff --stat 80734dc6 af481ee5 -- backend/` mostra mudança real de comportamento, não só slide: `config.ini`, `main.py`, `ollama_interaction.py`, `providers.py`.

Em relação a `80734dc6` / à seção 5:

- `max_think_tokens` passa de 1000 para 4000.
- `POST /chat` aceita no corpo, todos opcionais: `provider` (`ollama` ou `gemini`), `think` (bool), `model_variant` (`base` ou ausente), `seed`.
- Se `think` vem ausente, `providers.py` não repassa o argumento. O default da função é `think=None`. Nesse caso a primeira `ollama.chat` recebe `think=None` e `num_predict` 4000, porque o teto só é omitido quando `think is False`. Se `think` é `False` e o modelo ainda devolve thinking, a função levanta `ValueError`.
- `model_variant == "base"` seleciona `model_base` (`qwen2.5:7b`). Sem isso, segue `model_test` (`qwen3.5:9b`).
- O restante confirmado no `config.ini` deste commit: Gemini `gemini-3.6-flash`, `thinking_level = low`, `stream_thinking_level = medium`, embedding Gemini `gemini-embedding-001` / 768, MiniLM local, `CHUNK_SIZE = 500`, `CHUNK_OVERLAP = 100`, `MIN_SCORE = 0.015`, `NOTES_DIR = ../database/data_files`, 16 notas.
- Rotas: `POST /ping`, `GET /documents`, `GET /documents/{document_id}`, `POST /chat`, `POST /chat/stream`, `POST /chat/compare`, `WS /ws/chat`.
- `--chunking` padrão continua `paragraph`. `--provider` da linha de comando continua obrigatório para subir o processo. O `provider` do corpo só troca a chamada daquela mensagem.
- `--reranker` não existe neste commit.

Motivo: é o último commit do assistente. A `main` local (`80734dc6`) ainda está no teto 1000 e sem os campos `think` / `model_variant` / `seed`. Não representa esta versão.

### 7. Working tree — snapshot local

Não há hash. Base: `af481ee5`, mais o que `git status` mostrou em 2026-11-28. Índice Git limpo (`no changes added to commit`).

Diferenças que mudam o processo de chat, lidas com `git diff` (sem valores de chave):

- `backend/main.py`: `--reranker` com escolha `ollama` e `--rerank_candidates` padrão 50, limitado a 10–50. O padrão de `--reranker` é ausente. `retrieve_context` recebe esses argumentos no `POST /chat` e no WebSocket.
- `backend/database_utility.py`: se `reranker == "ollama"`, a busca híbrida pede `rerank_candidates` em vez de 10, e `rerank_results` fica com 10 trechos via `ollama_judge`. Se `reranker` é `None`, continua `select_chunks` com `MIN_SCORE` e limite 10. `from reranking import ollama_judge, rerank_results` é incondicional: o processo não sobe sem o arquivo não rastreado `backend/reranking.py`.
- `backend/reranking.py` (não rastreado): `ollama_judge` chama o Ollama com `think=False`. O modelo vem de `RERANK_MODEL`.
- `backend/config.ini`: acrescenta `prompt_reranking`, `RERANK_MODEL = qwen3.5:9b` e `prompt_safety_evaluation`. Não altera `model_test`, `llm_model`, `max_think_tokens`, `CHUNK_SIZE`, `CHUNK_OVERLAP` nem `MIN_SCORE`.
- `database/index_memory.json`: `chunking.strategy` de `paragraph` para `window`. `size` 500 permanece. Isso não muda o default do código (`--chunking paragraph`). Na partida, `needs_indexing` compara a estratégia. Subir com o padrão `paragraph` não casa com o índice gravado e deve reindexar. Subir com `--chunking window` casa com o que está gravado.
- `lancedb_obgyn/.../latest_version_hint.json`: versão 63 → 66. É estado do índice local, não regra de código.

O restante do status é avaliação, testes, documentos de PF2 e README descrevendo o reranker. Não altera modelo nem prompt de sistema do chat, exceto o import e a flag acima.

Conclusão: o chat padrão do working tree (sem `--reranker`) gera como `af481ee5`, desde que a indexação usada seja a mesma. O disco, hoje, está marcado como janela. O reranker só entra com `--reranker ollama` e, nesse modo, o `MIN_SCORE` não é aplicado.

## Candidatos considerados e rejeitados

| Commit | Data | Motivo da exclusão |
| --- | --- | --- |
| `97203faa399e80518b57afd6b649bf7cacf8e3b5` | 2026-06-11 15:12:28 -0300 | `versao inicial de assistente`. Mesma forma (CLI, Qwen2.5, MiniLM, parágrafos, 3 notas), mas o fallback de ferramenta é `llama3.2:3b` e o corte de distância é 0.95. A versão de 15 de junho substitui isso. |
| `70112b1cbaa71ffac4043cc4e851d6aee4d01038` | 2026-06-21 00:06:12 -0300 | Só aperta o texto da crítica de ancoragem e a condição de parar o refinamento. Mesmo modelo e mesma busca. |
| `6bdab662d147` (hash curto; árvore distinta da de junho) | 2026-08-22 21:50:29 -0300 | Reenvio. `git diff --stat 70112b1c 6bdab662` em `app.py`, `config.py`, `buscador.py`, `indexador.py` e `config_agente.md` é vazio. |
| `95cb9513891f22cb14729f1a9ad1ef54b830041f` | 2026-09-06 22:18:26 -0300 | Primeiro `chat_with_thought_limit` e `model_test = qwen3.5:9b`, mas ainda não existe `database_utility.py`. Thinking sem RAG. |
| `68abf1a05f6718a33c94353fb682cbd0c683b4db` | 2026-09-07 11:19:29 -0300 | Primeiro RAG + Qwen3.5 + thinking. `SCORE_MINIMO = 0.02`, não 0.015. `uvicorn.run` e `websocket.accept` estão comentados; `main` chama `asyncio.run(start_agent(websocket=None))` e `get_message()` lê `input()`. O limiar e a entrada mudam antes do Gemini. Fica de fora para não duplicar `23bb8bbb`. |
| `1faffeb330d2e85aa4dceeb38dfc2d4786b75e82` | 2026-09-14 23:21:20 -0300 | Passa a indexar o arquivo inteiro (`paragrafos = [conteudo_limpo]`). |
| `0bade34a02320745d0b1431f355c5cfe99a16162` | 2026-09-27 10:47:18 -0300 | Desfaz o arquivo inteiro e volta a parágrafos, com `SCORE_MINIMO = 0.015`. É o acerto do limiar, não uma arquitetura nova. `23bb8bbb` já carrega esse limiar e acrescenta `POST /chat`. |
| `17488b6fae74373e1c0f8ab45b5acf82e6bfd012` | 2026-10-05 15:13:37 -0300 | `melhora_no_chuncking` em `origin/mais-arquivos` e `origin/codex`. Não é ancestral de `origin/main` nem de `main` local. Chunking de 500/100 é obrigatório (não é flag), com limpeza de LaTeX. A main recebeu a mesma ideia em 22–23 de outubro como `--chunking window`, padrão ainda `paragraph`. |
| `1f773e1d304f2691bd68bef0027488d7d36c5f10` | 2026-10-10 18:12:40 -0300 | `index-conceitos`, só em `origin/codex`. Não é ancestral da main. Troca o config para um único `llm_model = gemini-3.8-flash` e `thinking_level = low`, sem o par Ollama/Gemini por flag. O caminho que entrou na main é outro. |
| `60a6c5af839ed2419cf381421c7a4551b1a97ef7` | 2026-10-19 21:02:17 -0300 | Primeiro merge Gemini na main (PR #33), modelo `gemini-3.8-flash`. Três dias depois `c40cb620` troca o nome para `gemini-3.6-flash` e é esse nome que fica. O resto do provedor (flag, embeddings por provedor, thinking `low`) já está nos dois. |
| `b9d7f513c60b476871618438c7689b17e3d26e28` | 2026-10-23 10:06:44 -0300 | Merge que introduz `--chunking`. O merge um minuto depois (`dd949d01`) não muda `chunking.py`, `database_utility.py`, `main.py` nem o modelo; só acrescenta a seção de avaliação e duas notas. Comparar os dois misturaria base, não chunking. |
| `ba3d5c56a9ef536c7ab2f259317b22b5e4bf8dab` | 2026-10-26 12:23:56 -0300 | É o commit do teto 1000. Está dentro de `f01b0917`. O merge muda a embalagem do retorno, não o teto. |
| `80734dc65b571bb3ceae091e921dc9d374c2e917` | 2026-11-21 08:25:09 -0300 | `main` local. Ainda `max_think_tokens = 1000` e sem `think` / `model_variant` / `seed` no corpo. Está atrás de `origin/main`. |
| `da658696b704b044c50ec357d9bbda4f39ce21d0` | 2026-11-28 19:13:50 -0300 | Ponta de `origin/RAGAS`, assunto `Mais perguntas`, pai `f44c8836`. Não está em `origin/main`. O diff contra `eb128655` devolve o backend ao formato anterior ao demo de thinking. Não é uma versão mais nova do assistente. |
| `e98a38d8` e commits de deck / frontend | 2026-10-25 em diante | Avaliação RAGAS e slides. O `config.ini` de `e98a38d8` já tem os mesmos modelo, teto 1000, chunk 500/100 e `MIN_SCORE` 0.015 vistos na linha que segue. Não entram como comportamento novo de chat. |
| Prompt v2 (`455c9d9c`, `ec83a6f8`) | 2026-10-22 | Muda `config_agent_v2.md`. O default de `--agent_prompt` continua `config_agent.md` até o HEAD. Não é o comportamento de quem sobe o processo sem flag. |

## Opções para a versão final com mudanças locais

Nenhuma opção abaixo foi executada.

`git stash create` não é leitura do índice. Com o índice limpo, como está agora, ele grava objetos de commit no banco do Git a partir das modificações não staged dos arquivos rastreados, imprime um hash e não move `HEAD`, não atualiza `refs/stash` e não altera a árvore de trabalho. Arquivos não rastreados ficam de fora, salvo com `--include-untracked` (`-u`). `backend/reranking.py` é não rastreado e é importado pelo `database_utility.py` modificado. Um `git stash create` sem `-u` não preserva o código que o working tree precisa para subir. `git stash push` seria diferente: atualizaria `refs/stash` e limparia a árvore. Não usar.

Opções reproduzíveis:

1. Commit existente `af481ee55099f5eff5a3e5151f6a657cbae6457d` (ou `eb128655`, mesma árvore). Não inclui reranker, não inclui `reranking.py` e o `index_memory` commitado está em `paragraph`, não em `window`. É a versão final commitada, não o disco atual.
2. Snapshot local, recomendado se a comparação deve ver o disco de hoje. Não é commit. Preservar sem mudar o repositório: gravar fora do repo a saída de `git diff HEAD` (só rastreados) e uma cópia dos não rastreados de código, no mínimo `backend/reranking.py`, mais `backend/config.ini` já coberto pelo diff. Não copiar `.env`. A execução dessa cópia precisa dizer `--chunking window` para usar o índice marcado no `index_memory` local, e só passa `--reranker ollama` se o objetivo for o reranker. Sem `--reranker`, a recuperação volta ao limite 10 e ao `MIN_SCORE`.
3. Mais tarde, se quiserem um objeto Git sem mover o branch: `git stash create -u` grava também os não rastreados, continua sem atualizar `refs/stash` e sem limpar o diretório, mas escreve no banco de objetos. Não é operação somente leitura. Não foi feita.
4. Um commit novo em outro branch também representaria o estado, e alteraria o repositório. Não fazer sem pedido explícito.

Recomendação: usar a opção 2 para “versão final com alterações locais” e a opção 1 como “versão final commitada”. Na opção 2, registrar na execução se o processo subiu com `--chunking window` e se `--reranker` ficou desligado. O default do código, `paragraph` e sem reranker, não reproduz o índice que está no disco e não exercita o reranker.

## Incertezas

- PF1 não está identificado no Git. Qualquer rótulo “primeira versão após PF1” seria uma suposição. O hiato entre `70112b1c` (2026-06-21) e `6bdab662` (2026-08-22) existe, mas o `app.py` não muda entre `70112b1c` e esse reenvio.
- Não contei os `.md` de `database/data_files` dentro de `23bb8bbb`. Os commits vizinhos de 27 de setembro e 19 de outubro têm 14. Um arquivo acrescentado e removido no meio passaria despercebido.
- `think=None` é passado à biblioteca Ollama na versão `af481ee5`. O código confirma o argumento. Não foi executado o cliente para ver se `None` equivale a omitir o campo.
- Os nomes `gemini-3.8-flash` e `gemini-3.6-flash` estão no `config.ini`. Não foi checado, fora do repositório, se esses identificadores existem na API.
- O working tree muda `index_memory` e o ponteiro de versão do LanceDB. Não foi aberto o conteúdo do índice para descrever os vetores. A estratégia gravada é `window`.
- `my_notes/` e `patient_notes/` continuam no repositório em vários commits. O código do backend indexa `NOTES_DIR` (`../database/data_files` a partir de setembro). Não foi auditado se algum caminho antigo ainda é lido por engano.
- A comparação de respostas depende das flags (`--provider`, `--chunking`, `--agent_prompt`, `--reranker`). O default não ativa janela, prompt v2 nem reranker.
