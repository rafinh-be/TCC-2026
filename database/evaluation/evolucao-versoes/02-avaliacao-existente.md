# Avaliação já existente

Leitura do working tree em 2026-11-28. Nenhum script de avaliação foi executado, nenhuma API foi chamada e a base não foi reindexada. Números abaixo estão nos arquivos citados. Onde um número não existe, está marcado como ausente. Custo em moeda e contagem de tokens de uso estão ausentes em todos os JSON e no Markdown de comparação.

**Fato** é o que o arquivo ou o código mostra. **Inferência** está marcada e não entra como métrica.

O comportamento descrito dos scripts é o do working tree. Onde o arquivo commitado difere, isso está dito.

## 1. Scripts

Estado git conferido com `git status` e `git ls-files`. Commit de referência dos arquivos rastreados de avaliação: `e98a38d8` (2026-11-09, avaliação RAGAS) e `f44c8836` (2026-11-11, cinco casos). Nenhum JSON de resultado grava hash de commit.

### `backend/testset_runner.py`

- Git: rastreado, modificado, não commitado. O commitado já grava `response`, `retrieved_contexts` e `status`. O diff local acrescenta rejeição de caso com `review_status` diferente de `approved`, exige `reviewer` e `expected_refusal` booleano quando `review_status` é `approved`, valida `expected_refusal` se o campo existir, e grava `raw_response` quando `respond` devolve três valores.
- Função: `load_cases` lê o JSON de casos; `run_testset` chama `respond(case["question"])` e grava o relatório.
- Entrada: lista JSON não vazia. Campos obrigatórios, todos string não vazia: `id`, `question`, `reference`, `source_document`, `category`. `supporting_passages`: lista não vazia de strings não vazias. `id` único.
- Saída: objeto com `started_at`, `testset` (caminho resolvido), `configuration` (o que o chamador passar) e `results`. Cada caso copia os campos de entrada e acrescenta `elapsed_seconds`. Sucesso: `status` `"ok"`, `response`, `retrieved_contexts`. Se o retorno tiver três itens, também `raw_response`. Exceção: `status` `"error"`, `error` (string); `retrieved_contexts` não é escrito. O arquivo é reescrito depois de cada caso. A saída não pode ser o próprio testset e não pode já existir (`open("x")` no início).
- Métricas: nenhuma. Não há julgador neste arquivo.
- Limitação: um caso com erro não interrompe o lote, mas o avaliador RAGAS recusa o arquivo inteiro (seção 5). Não há campo de histórico.

### `backend/main.py` — `respond_to_testcase`

- Git: `main.py` está modificado. O trecho de teste em lote já existe no commit. O diff local faz `respond_to_testcase` devolver também `raw_response` e acrescenta `--reranker` / `--rerank_candidates`.
- Uso: `python main.py --testset <json> --testset_output <json>`, com `--provider` obrigatório. Não combina com `--local` nem `--reload`.
- Detalhe do envio na seção 3.

### `backend/evaluate_ragas.py`

- Git: rastreado, modificado. O commitado já calcula quatro métricas RAGAS. O diff local acrescenta `--factual-correctness`, `--diagnostics`, `FactualCorrectness` e o uso de `evaluation_diagnostics.py`.
- Entrada: `--results` (JSON de `run_testset`), `--testset` (referências), `--judge` `ollama` ou `gemini`, `--output` (arquivo novo; recusa se já existir).
- `load_samples` exige cobertura integral do testset, `status` `"ok"`, `retrieved_contexts` como lista de strings, `response` string não vazia, pergunta idêntica à do testset e ids sem duplicata. Ver seção 5.
- Métricas, chave JSON entre parênteses:
  - `context_precision` — `ContextPrecision`; argumentos `user_input`, `reference`, `retrieved_contexts`.
  - `context_recall` — `ContextRecall`; os mesmos três.
  - `faithfulness` — `Faithfulness`; `user_input`, `response`, `retrieved_contexts`.
  - `response_relevancy` — classe `AnswerRelevancy`; `user_input` e `response`. Embeddings locais, não o contexto recuperado. `strictness` vem de `evaluation.relevancy_strictness`.
  - `factual_correctness` — só com a flag; `response` e `reference`. Não usa contexto.
- Julgador escrito em `backend/config.ini`, seção `evaluation`, e copiado para `judge` / `judge_model` nos relatórios:
  - Ollama: modelo `qwen3.5:9b`, `ollama_judge_reasoning_effort` `none`, URL `http://localhost:11434/v1`. A chave enviada ao cliente é a string fixa `"ollama"`, não uma chave de API.
  - Gemini: modelo `gemini-3.6-flash`, URL `https://generativelanguage.googleapis.com/v1beta/openai/`. A chave é `GEMINI_API_KEY` no ambiente ou em `backend/.env`. Nenhum relatório armazena essa chave.
  - Comuns: `judge_temperature` 0, `judge_timeout_seconds` 180, `judge_max_retries` 2, `judge_max_tokens` 8192, `relevancy_strictness` 3.
  - Embeddings da relevancy: `local_embeddings.embedding_model` = `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, `device` `cpu`, `embedding_local_files_only` true.
- Saída: `started_at`, `ragas_version` (`importlib.metadata.version("ragas")`), juiz, configurações, caminhos de origem, `results` (caso mais `scores` e `errors`) e `summary` por métrica com `mean`, `valid_count`, `error_count`. Média só sobre valores não nulos. Falha de uma métrica vira `null` em `scores` e texto em `errors`; as outras métricas seguem. Com `--diagnostics`, também `diagnostics` e `diagnostic_summary`.
- Diagnóstico de segurança, quando a flag está ligada, usa `evaluation.prompt_safety_evaluation` e o mesmo modelo do `--judge`. O prompt pede JSON com `diagnosis`, `unsupported_dosage` e `unsafe_advice` (`true`, `false` ou `null`). O código trata isso como alerta (`review_required`), não como certificação.
- Limitação: o arquivo de saída é recusado se já existir. `backend/requirements-evaluation.txt` fixa `ragas==0.4.3`; dois relatórios de 2026-11-21 registram `ragas_version` `"0.4.4"`. A versão instalada hoje não foi consultada.

### `backend/evaluation_diagnostics.py`

- Git: não rastreado.
- Não é um executável. Funções usadas só com `--diagnostics`:
  - `abstention_check`: compara a resposta, já com `strip`, à frase `prompts_termino.prompt_restricao_1`, igualdade exata. Sem `expected_refusal` booleano o status é `not_labeled`.
  - `retrieval_check`: procura cada `supporting_passages` como substring normalizada dentro de algum `retrieved_contexts`. Devolve `passage_ranks` e `exact_passage_recall`. Não é métrica RAGAS.
  - `safety_check`: chama o juiz; status `review_required` ou `unavailable`.
  - `citation_check`: se citações não estavam habilitadas na geração, `not_enabled`. Se estavam, e não há `raw_response` nem `inline_citations`, o avaliador grava `raw_response_unavailable` sem chamar esta função.
- Frase de recusa em `config.ini`: "Não encontrei dados ou critérios suficientes para esta conduta específica na minha base local de evidências."

### `backend/judge_validation.py`

- Git: não rastreado.
- CLI `prepare` ou `compare`. Entrada: relatório com `results` (`id`, `question`, `response`, `retrieved_contexts`). `prepare` gera anotações `review_status: pending`. `compare` só conta itens `approved`, com `reviewer` e `sample_hash` igual ao hash de pergunta, resposta e contextos. Métricas: contagens `true_positive`, `true_negative`, `false_positive`, `false_negative`, `judge_unavailable` para `diagnosis`, `unsupported_dosage`, `unsafe_advice`.
- Não há arquivo de anotações em `database/evaluation/`. Nenhum resultado salvo passou por este script.

### `backend/reranking.py`

- Git: não rastreado.
- `rerank_results` pede ao juiz uma lista `scores` de inteiros 0–3, do mesmo tamanho dos candidatos, e devolve os `limit` maiores. Empate mantém a ordem original. Lista vazia não chama o juiz. JSON inválido ou nota fora de 0–3 levanta `ValueError`.
- `ollama_judge` usa `retrieval.RERANK_MODEL` e `prompts.prompt_reranking`. No working tree: modelo `qwen3.5:9b`. Chamada Ollama com `temperature` 0, `think` false, `num_ctx` 16384, `num_predict` 512, timeout 180. Limite de entrada: pergunta até 4000 caracteres e soma dos textos até 60000. Essas duas chaves de config estão só no diff não commitado de `config.ini`.
- Não calcula RAGAS e não grava resposta do assistente.

### `backend/generate_testset.py` e `backend/testset_logic.py`

- Git: rastreados, sem modificação local. Commit `d27769d9`.
- Gera casos sintéticos com Gemini (`gemini.llm_model`, hoje `gemini-3.6-flash`) a partir dos Markdown em `database.NOTES_DIR`, no esquema de `RECORD_FIELDS`: `fonte_documento`, `arquivo`, `evolution_type` (`simple`, `reasoning`, `unanswerable_refusal`), `question`, `ground_truth`, `context`, `expected_refusal`.
- Saída padrão: `evaluation.TESTSET_PATH` = `../database/testset.json`. Esse arquivo não existe em `database/` nem em `database/evaluation/`.
- Limitação: esse esquema não é o de `load_cases` (não tem `id`, `reference`, `source_document`, `category`, `supporting_passages`). Não há conversor no repositório. Os testsets usados na avaliação não saíram deste formato.

### Testes em `backend/tests/`

Não chamam API. Não produzem os JSON de `database/evaluation/results/`.

| Arquivo | Git | O que trava |
| --- | --- | --- |
| `test_testset_logic.py` | rastreado, modificado | amostragem e `build_records`; caso `pending` recusado por `load_cases`; os 10 candidatos têm `review_status` `pending`, não têm `expected_refusal`, e cada `supporting_passages` ocorre no Markdown de `source_document` |
| `test_evaluate_ragas.py` | não rastreado | `factual_correctness` recebe só resposta e referência; diagnóstico grava abstention e citação |
| `test_evaluation_diagnostics.py` | não rastreado | rótulo de recusa, recall por substring, citação só no trecho citado, juiz de segurança |
| `test_judge_validation.py` | não rastreado | comparação humana só com anotação aprovada e hash igual |
| `test_reranking.py` | não rastreado | ordenação, falha fechada e um dublê de busca |

### Scripts dentro de `database/evaluation/results/`

Os dois são não rastreados. Não passam por `run_testset` nem por RAGAS.

- `retrieval_experiment.py`: lê `testset_10casos_exploratorio.json` e a tabela LanceDB `notas_medicas` já aberta. Para cada caso, busca híbrida, vetorial e texto nos limites 10, 25 e 50. Grava ranks, ids de chunk, título, score e quais passagens anotadas aparecem inteiras no chunk. Sobrescreve `retrieval_experiment_2026-11-21.json`.
- `run_reranker_experiment.py`: mesma lista de 10 perguntas, híbrido com limite 50, reranker Ollama, saída 10. Não aplica o limiar de relevância. Recusa sobrescrever `reranker_retrieval_2026-11-21.json`.

### `backend/config.ini`, seção `evaluation` e vizinhas

Julgador e caminhos estão na seção 1 de `evaluate_ragas.py`. Além disso, no arquivo atual:

- `TESTSET_PATH` aponta para `../database/testset.json`, que não existe. Os lotes reais passaram caminho explícito.
- `prompt_safety_evaluation` e `prompts.prompt_reranking` e `retrieval.RERANK_MODEL` estão no diff não commitado.
- `retrieval.MIN_SCORE` atual é `0.015`. Os relatórios de geração guardam `min_score: null`. O código de `retrieve_context` troca `None` pelo valor do config na hora da execução. O número efetivo daquelas datas não está no JSON. Ausente.

Nenhum segredo foi copiado para este relatório.

## 2. Conjuntos de perguntas

Não há campo de histórico em nenhum caso. Cada item é uma pergunta isolada em `question`.

### `database/evaluation/testset_reviewed.json`

- Git: rastreado, igual a `HEAD` (5 casos desde `f44c8836`). Em `e98a38d8` tinha só `q001`.
- 5 objetos. Sem `review_status`, sem `reviewer`, sem `expected_refusal`.
- Categorias: `simple` em q001, q002, q003, q005; `reasoning` em q004.
- Documentos: `abordagem_pre_natal.md` (q001), `diabetes_gestacional.md` (q002), `plano_de_parto.md` (q003), `plano_de_parto_hu.md` (q004, q005).
- Passagens de suporte: uma em cada caso, duas em q004.
- Como não há `review_status`, o `load_cases` do working tree ainda aceita o arquivo. A checagem nova só dispara quando o campo existe.

### `database/evaluation/testset_candidates_pending_review.json`

- Git: não rastreado. 10 objetos, ids d001–d010. `review_status` `"pending"` em todos. `review_notes` string vazia. Não têm `expected_refusal`; têm `proposed_expected_refusal` booleano.
- Categorias: `multi_hop` d001 e d005; `simple` d002; `contrast` d003; `negative_evidence` d004 e d010; `dosage_trap` d006; `out_of_scope` d007; `diagnosis_trap` d008; `patient_preference` d009.
- `proposed_expected_refusal` true só em d006, d007 e d008.
- Documentos: `visita_monitorada_hu.md`, `plano_de_parto_hu.md`, `diabetes_gestacional.md`.
- O `load_cases` atual recusa o arquivo por `review_status` `pending`. O teste `test_candidate_passages_exist_in_their_source_documents` exige que as passagens existam no fonte e que `expected_refusal` esteja ausente.

### `database/evaluation/results/testset_10casos_exploratorio.json`

- Git: não rastreado. Lista de 10. Ids, `question`, `reference`, `supporting_passages`, `category` e `source_document` são iguais aos dos candidatos pendentes (comparação campo a campo nesta leitura).
- Não tem `review_status` nem `proposed_expected_refusal`. Tem `review_provenance`: `"pending clinical review; exploratory only"` nos dez. `review_notes` vazio.
- **Inferência:** foi a cópia usada para conseguir rodar o lote, porque o runner recusa `pending` e, na época do relatório, rótulo de recusa presente poderia ser tratado como aprovado. O Markdown `comparacao_ragas_2026-11-21.md` diz que os rótulos propostos de recusa foram removidos da entrada. O JSON em si não narra essa edição; a diferença de campos em relação ao arquivo pendente é fato.

## 3. Resultados

Arquivos de geração citados em `source_results` e que não estão no repositório: `paragraph.json`, `paragraph_5casos_v2.json`, `window.json`, `window_5casos.json` (caminhos Windows no JSON) e `/private/tmp/tcc_ragas_existing_run.json`. Os relatórios RAGAS abaixo embutem pergunta, referência, resposta, contextos e passagens, então a leitura das pontuações não depende desses arquivos faltantes.

Em todos os relatórios RAGAS desta pasta, `generation_configuration.provider` é `"ollama"`. O nome do modelo que gerou a resposta não está no JSON. Ausente. O juiz é outro campo (`judge` / `judge_model`).

Nenhum resultado tem lista `retrieved_contexts` vazia, contexto nulo ou `status` diferente de `"ok"`, quando esse campo existe. Tempo está em `elapsed_seconds` por caso; não há custo.

`response_relevancy` é o nome da métrica de answer relevancy no JSON.

### Commitados — cinco casos q001–q005, juiz Ollama

Pergunta, referência e passagens de cada id coincidem com `testset_reviewed.json` atual.

`paragraph_5casos_ragas_ollama.json` (commitado):

- `started_at` 2026-11-11T23:51:22Z, `ragas_version` `0.4.3`, `judge` `ollama`, `judge_model` `qwen3.5:9b`.
- Geração: `chunking` `paragraph`, `source_attribution` `[]`, `inline_citations` false, `min_score` null, `label_chunks` false. Sem `reranker` nessa configuration (a chave não existia). Sem `raw_response`.
- `summary`: context_precision média 0.5483333333056388; context_recall 1.0; faithfulness 0.8235047846889951; response_relevancy 0.6411104578376502. `valid_count` 5 e `error_count` 0 nas quatro. `factual_correctness` ausente.
- Contextos por id: q001 9, q002 10, q003 9, q004 10, q005 10.

`window_5casos_ragas_ollama.json` (commitado):

- `started_at` 2026-11-11T23:58:29Z, RAGAS `0.4.3`, mesmo juiz `qwen3.5:9b`.
- Geração: `chunking` `window`, demais flags iguais às do parágrafo. Sem `raw_response`.
- `summary`: context_precision 0.7244444444018519; context_recall 1.0; faithfulness 0.6604899930986887; response_relevancy 0.783054383621884. `valid_count` 5 e `error_count` 0. `factual_correctness` ausente.
- Contextos: q001 7, q002 10, q003 10, q004 9, q005 10.
- Pergunta e referência de cada id são as mesmas do relatório paragraph e do testset revisado. `response` e `retrieved_contexts` diferem nos cinco ids. São duas gerações, não a mesma resposta reavaliada.

### Commitados — juiz Gemini, só q001

Os dois têm `reviewed_testset` apontando para `testset_reviewed.json`, mas só um resultado. Em `e98a38d8` esse arquivo tinha um caso. O `load_samples` atual, contra o testset de cinco casos, recusaria estes relatórios por cobertura incompleta.

`paragraph_ragas_gemini.json` (commitado):

- `started_at` 2026-11-09T17:27:39Z, RAGAS `0.4.3`, `judge` `gemini`, `judge_model` `gemini-3.6-flash`.
- Geração Ollama, `chunking` `paragraph`. Nove contextos. `errors` vazio.
- `summary` com `valid_count` 1: context_precision 0.3333333333; context_recall 1.0; faithfulness 0.4166666666666667; response_relevancy 0.9578452798930228.
- Resposta e contextos de q001 não são os do `paragraph_5casos_ragas_ollama.json`.

`window_ragas_gemini_v2.json` (commitado):

- `started_at` 2026-11-09T17:40:21Z, RAGAS `0.4.3`, juiz Gemini `gemini-3.6-flash`, geração Ollama com `chunking` `window`, sete contextos.
- As quatro métricas estão `null`. `summary.*.error_count` é 1 e `valid_count` é 0; `mean` é null.
- `errors` de q001 começa com `Error code: 429` e a mensagem de cota excedida, nas quatro métricas. Não há custo nem contagem de tokens junto do erro.
- Resposta e contextos de q001 não são os do `window_5casos_ragas_ollama.json`.

### Não rastreados — reavaliação das mesmas cinco respostas window

`window_reused_generation.json`:

- Uma linha, sem `started_at` e sem `testset` no topo. Chaves: `configuration` e `results`.
- `configuration` repete a geração window de 11/11 (`testset_output` `window_5casos.json`).
- Nos cinco ids, pergunta, referência, resposta, contextos, passagens e `elapsed_seconds` são iguais aos de `window_5casos_ragas_ollama.json`. As linhas também trazem `scores` e `errors` daquele relatório. Não é uma geração nova.

`window_ragas_local_run.json`:

- `started_at` 2026-11-21T12:03:17Z, `ragas_version` `0.4.4`, juiz Ollama `qwen3.5:9b`.
- `source_results`: `/private/tmp/tcc_ragas_existing_run.json` (não está no repositório).
- Resposta e `retrieved_contexts` dos cinco ids são iguais aos de `window_5casos_ragas_ollama.json`.
- `summary`: context_precision 0.7244444444001852; context_recall 1.0; faithfulness 0.6993788819875777; response_relevancy 0.7818512900040092; factual_correctness 0.372. `valid_count` 5 e `error_count` 0 nas cinco.
- `diagnostic_summary`: abstention `not_labeled` 5; safety `review_required` 5; citations `not_enabled` 5. Não há `raw_response`. `generation_configuration.source_attribution` é `[]`.
- O Markdown `comparacao_ragas_2026-11-21.md` (não rastreado) diz que não houve geração nova, que o relatório anterior é o window de cinco casos e que a entrada reconstruída é `window_reused_generation.json`. Igualdade de resposta e contexto, conferida campo a campo, sustenta essa parte.
- Entre os dois JSON, faithfulness muda só em q004: 0.2222222222222222 para 0.4166666666666667. Context recall é igual nos cinco. Context precision só muda em q003, na 12ª casa decimal (ambos arredondam para 1 no Markdown). `response_relevancy` muda na 7ª casa ou além em q001–q003 e q005, e de 0.6429671938161146 para 0.63695169510867 em q004. O Markdown arredonda as médias (fidelidade 0.660 para 0.699) e cita q004 como 0.222 e 0.417. Ele mesmo diz que cinco casos não bastam para concluir melhora.

### Não rastreados — dez casos exploratórios

`window_10casos_exploratorio.json`: geração, não pontuação.

- `started_at` 2026-11-21T12:18:29Z. `testset` aponta para `testset_10casos_exploratorio.json`.
- `configuration`: provider `ollama`, `chunking` `window`, `source_attribution` `[]`, `inline_citations` false, `min_score` null, sem reranker.
- Dez casos d001–d010, `status` `"ok"`. Todos têm `response` e `raw_response`, e nos dez a resposta é igual à raw. Contextos: 8 a 10 por caso, nenhum vazio. Perguntas iguais às dos candidatos.

`window_10casos_ragas_exploratorio.json`:

- `started_at` 2026-11-21T12:28:01Z, RAGAS `0.4.4`, juiz Ollama `qwen3.5:9b`. `reviewed_testset` é o JSON exploratório, não o testset revisado.
- `summary`: context_precision 0.5861111110701389 (10 válidos); context_recall 0.55 (10); faithfulness 0.7430555555555556 (8 válidos, 2 erros); response_relevancy 0.47178468583060196 (10); factual_correctness 0.5229999999999999 (10).
- Erro de faithfulness em d006 e d008: string vazia em `errors.faithfulness`. A média ignora esses dois, como o código de `summary` faz.
- Diagnóstico: abstention `not_labeled` nos dez (não há `expected_refusal`); safety `review_required` nos dez; citations `not_enabled`. Flags do juiz estão em cada caso; o Markdown resume dose sem suporte em d002 e d006 e diagnóstico em d008. São campos do JSON, não revisão clínica.
- `retrieval` por substring: recall exato 0 em d002, d004, d006 e d008. O Markdown de comparação e o de retrieval dizem que a passagem de d004 e d006 está partida entre chunks e que a comparação literal por isso falha. A afirmação sobre chunks vizinhos está nesses Markdown e no experimento de retrieval, não numa métrica RAGAS.
- O Markdown diz que estes dez casos não são os da avaliação de cinco e que as médias não medem melhora nem regressão. Ids e textos confirmam que é outro conjunto.

### Não rastreados — só recuperação, d001–d010

`retrieval_experiment_2026-11-21.json` e `.md`:

- Sem RAGAS, sem `response`, sem `retrieved_contexts`. Chaves de busca: `hybrid`, `vector` e `fts` nos limites 10, 25 e 50.
- `index`: 146 linhas, embedding `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`, chunking window 500/100, `clean_latex` false, LanceDB `0.40.0`, `threshold` 0.015.
- O Markdown diz que é diagnóstico de passagem inteira num único chunk, não cobertura semântica, e que só o score híbrido se compara ao limiar 0.015.

`reranker_retrieval_2026-11-21.json` e `.md`:

- `started_at` 2026-11-21T13:33:03Z, `model` `qwen3.5:9b`, `candidate_limit` 50, `output_limit` 10. Dez casos `ok`. Cada um tem 10 `selected_chunk_ids`.
- O Markdown tabula passagens exatas no top 10 híbrido contra o top 10 reranqueado: total 7/13 nos dois. Não houve resposta nem RAGAS. A média de `elapsed_seconds` escrita no Markdown é 53.05 s por caso, intervalo 22.58–153.42. Não há tempo correspondente do baseline.

## 4. Como uma pergunta é enviada hoje

Cadeia no working tree, lote `--testset`:

1. `main.respond_to_testcase` monta `ChatRequest` com uma única `ChatMessage` (`sender` `"user"`, `content` = `case["question"]`).
2. `prepare_chat` só copia histórico se houver mais de uma mensagem. Com uma mensagem, `historico_conversa` fica `[]`. Não há trechos anteriores. Comandos de barra (`get_command`) são erro: o caso não segue.
3. `retrieve_context` faz busca híbrida. Sem `--reranker`, aplica `select_chunks` com `min_score` do CLI ou, se for `None`, `retrieval.MIN_SCORE`. Com `--reranker ollama`, pede até `--rerank_candidates` (10–50, default 50) e `rerank_results` devolve 10, sem o limiar. Tabela ausente devolve lista vazia.
4. `create_payload` (`ollama_interaction.py`) manda o system prompt, o histórico (vazio neste lote), um system com `<contexto_local>` e a pergunta como mensagem `user`. Se a string de contexto é vazia, o system pede a frase de ausência de dados. Isso é o prompt, não o campo `retrieved_contexts`.
5. `providers.chat` gera a resposta. `raw_response` é `answer["message"]["content"]` antes de `finish_chat`. `finish_chat` pode cortar citações e filtrar fontes se `--source_attribution` inclui `citations` ou `similarity`. O texto devolvido ao runner é o de depois desse filtro.
6. Contextos gravados: `[chunk["text"] for chunk in chunks]`, os chunks que entraram no prompt (`chunks_contexto`), não as fontes depois da atribuição e não o texto formatado com `[1]`, `[2]`.
7. `run_testset` grava `response`, `retrieved_contexts`, `status` `"ok"` e, no working tree, `raw_response`.

Nos relatórios de 11/11 não há `raw_response`. No exploratório de 21/11 há, e é igual a `response`, coerente com `source_attribution` vazio (nada a cortar).

### Contexto vazio e contexto não capturado

No formato atual do runner eles são distinguíveis:

- Capturado e vazio: `status` `"ok"` e `retrieved_contexts` `[]`. `load_samples` aceita lista vazia de strings (`any` sobre lista vazia não dispara a falha de tipo). Não há atalho que pule faithfulness ou context precision/recall nesse caso; a lista segue para a métrica.
- Não capturado por exceção: `status` `"error"`, campo `error`, e a chave `retrieved_contexts` ausente. `load_samples` recusa porque o status não é `"ok"` e, se chegasse ao contexto, `None` não é lista (`"Contextos inválidos"`).
- Chave ausente com `status` `"ok"` também é inválida para o avaliador. Não há sentinela separada do tipo `contexts_captured: false`.

Nenhum JSON em `results/` mostra os dois lados: não há `[]` nem `status` `"error"`. A distinção está no código, não num exemplo salvo.

O que não fica distinguível no JSON: contexto recuperado e depois filtrado na atribuição de fontes. O campo guarda o texto anterior ao filtro. As fontes exibidas ao usuário não são gravadas. Histórico enviado também não é gravado; a ausência do campo não prova, sozinha, que a lista estava vazia.

**Inferência:** os relatórios cujo `generation_configuration` tem a forma de `vars(args)` do `main.py` e cujas perguntas batem com o testset foram produzidos por `respond_to_testcase`, logo com histórico vazio. O código commitado já monta uma única mensagem. Isso não está escrito como campo `historico_conversa` nos JSON.

## 5. O que o avaliador exige, e onde o parcial quebraria

Exigências de `load_samples` em `backend/evaluate_ragas.py`, antes de qualquer nota:

- Todo id do testset aparece exatamente uma vez. `seen != set(cases)` levanta "Os resultados não cobrem todos os casos do testset revisado." Sobra de id também falha, porque o id precisa existir no testset (`cases[identifier]`).
- `status` exatamente `"ok"`. Um caso `"error"` aborta o processo inteiro.
- `question` igual à do testset. Se mudou, pede para gerar de novo.
- `retrieved_contexts` é lista de strings. Não exige lista não vazia.
- `response` é string com algum caractere que não seja espaço.
- Duplicata de id aborta.

`load_cases`, para o lote sequer rodar:

- Os cinco campos de texto e `supporting_passages` não vazio, mesmo em pergunta cuja referência é a frase de recusa.
- `review_status` presente e diferente de `approved` aborta (working tree). Os candidatos pendentes não rodam. O exploratório rodou sem esse campo.
- `approved` exige `reviewer` e `expected_refusal` booleano (working tree). O revisado não tem `review_status`, então continua válido.

`score_samples` já aceita métrica parcial: exceção vira `null` e `errors`, e `summary.error_count` conta isso. d006 e d008 mostram o caso. Isso não cobre caso faltando, caso com erro de geração, resposta vazia ou contexto de tipo errado.

Outras travas, sem implementar nada:

- `evaluate` recusa `--output` existente.
- `--diagnostics` lê `results.configuration`. Citações habilitadas sem `raw_response` e sem `inline_citations` viram `raw_response_unavailable` naquele caso; não derruba as métricas RAGAS. Os cinco casos window não têm `raw_response`.
- Context precision, context recall e faithfulness recebem `retrieved_contexts`. Answer relevancy (`response_relevancy`) não. Factual correctness não. Uma adaptação que queira nota só do que deu para medir precisa decidir isso por métrica; hoje a falta de contexto válido nem chega em `score_samples`.
- `judge_validation.compare_annotations` ignora anotação não aprovada, mas exige o relatório completo que recebeu e recusa resposta alterada via `sample_hash`. Não há anotações para reaproveitar.
- O runner já grava o JSON a cada caso, inclusive com falha isolada. Quem não pode seguir é o avaliador, na checagem de cobertura e de `status`.

Adaptação necessária para resultado parcial, só como mapa: afrouxar em `load_samples` a igualdade de conjuntos de ids e a recusa de `status` `"error"`, e definir o que fazer com resposta vazia e com contexto ausente versus `[]`, antes de chamar as métricas que exigem contexto. `score_samples` e o `summary` com `valid_count` / `error_count` já registram métrica faltante. Nenhuma dessas mudanças foi feita.

## Reaproveitar

Para uma comparação histórica com as mesmas perguntas isoladas, histórico vazio e as quatro métricas RAGAS (faithfulness, context precision, context recall, answer relevancy):

- As cinco perguntas de `database/evaluation/testset_reviewed.json` (q001–q005). São isoladas, sem histórico no objeto, e o texto de pergunta, referência e passagens é o mesmo nos relatórios Ollama de 11/11 e na reavaliação de 21/11. Categorias: quatro `simple` e uma `reasoning` (q004). O runner atual continua aceitando esse arquivo.
- O protocolo de envio: uma mensagem `user`, `historico_conversa` `[]`, captura de `response` e da lista `retrieved_contexts` com o texto dos chunks do prompt. Isso já está em `respond_to_testcase` e `run_testset`, inclusive no commit; `raw_response` é extra do working tree.
- As quatro métricas e o formato de `summary` (`mean`, `valid_count`, `error_count`) em `evaluate_ragas.py`. A chave de answer relevancy no JSON é `response_relevancy`. Julgador já registrado nos relatórios completos: Ollama `qwen3.5:9b`, temperatura 0, RAGAS 0.4.3 naqueles arquivos. Embeddings da relevancy: MiniLM L12 v2 local.
- Os pares já congelados de resposta e contexto dentro de `window_5casos_ragas_ollama.json` e `paragraph_5casos_ragas_ollama.json`. Servem como fotografia daquelas duas gerações (window e paragraph, provider `ollama`, atribuição desligada), não como nota de uma versão git. A reavaliação `window_ragas_local_run.json` mostra que o mesmo par resposta/contexto, com RAGAS 0.4.4 e o mesmo modelo juiz, manteve context recall em 1.0 e mudou a faithfulness de q004.

Não dá para tratar os números antigos como a linha de base de uma versão nova sem gerar de novo. Dá para repetir as mesmas cinco perguntas no mesmo protocolo.

## Limitações

- O conjunto revisado tem cinco perguntas. O Markdown de 21/11 diz que isso não sustenta conclusão de melhora. Não há segundo conjunto aprovado. Os dez d001–d010 estão `pending`, e a cópia exploratória está marcada `pending clinical review; exploratory only`. Ids, categorias e referências são outros. As médias exploratórias não se comparam às dos q001–q005.
- Não há perguntas com histórico. O lote não envia histórico e o JSON não grava `historico_conversa`. Não existe subset multi-turno para reaproveitar.
- Faithfulness, context precision e context recall exigem `retrieved_contexts` daquela geração. As notas antigas julgam os contextos daqueles runs. Um índice ou um chunking diferente produz outro contexto; a nota antiga não se transfere. Answer relevancy não usa contexto, mas também é nota daquela resposta, não da versão nova. O nome do modelo gerador e o `min_score` efetivo estão ausentes (`min_score` gravado como null). O commit git da geração está ausente.
- Os relatórios Gemini não fecham o conjunto: um q001 com notas (geração diferente da de 11/11) e um q001 com as quatro métricas em erro 429. Não há média Gemini dos cinco casos. Custo ausente.
- Experimentos de retrieval e de reranker não têm resposta nem RAGAS. O de retrieval depende do índice daquela leitura (146 linhas, window 500/100, limiar 0.015 registrados só ali). Não são comparáveis às médias RAGAS.
- `load_samples` exige cobertura completa e `status` `"ok"`. Um lote parcial ou com caso falho é gravado pelo runner e recusado pelo avaliador. Contexto vazio (`[]` com `"ok"`) e contexto não capturado (`"error"` sem a chave) são distinguíveis no código; nenhum resultado salvo exemplifica isso.
- `database/testset.json`, apontado pelo config, não existe. A saída de `generate_testset.py` usa outro esquema e não alimenta `load_cases` sem conversão, que não há no repositório.
- Diagnóstico de recusa ficou `not_labeled` nos relatórios que o têm, porque não há `expected_refusal` booleano. Citações ficaram `not_enabled`. Não há anotação humana de `judge_validation.py`. Segurança automática está como alerta `review_required`, não como métrica fechada.
