# Versões confirmadas

Confirmação do usuário em 2026-11-28:

- Os seis commits abaixo.
- Gemini em toda versão que tem o provedor. `93e06036` e `23bb8bbb` não têm provedor Gemini; rodam o modelo local original.
- `--chunking window` a partir de `dd949d01`. Antes disso o código só indexa por parágrafo.
- Só a final commitada. Sem snapshot do working tree e sem `--reranker`.

O padrão do código, de `dd949d01` em diante, continua `paragraph`. A janela entra porque foi a opção confirmada, não porque seja o default. Cada execução registra as flags de fato.

Worktrees destacadas, sem branch novo. O checkout `feat/thinking-comparison` não foi movido. Diretório ignorado por `.worktrees/`.

Índice: cada worktree usa o `DB_PATH` do próprio checkout (`./lancedb_obgyn` no baseline; `../lancedb_obgyn` a partir do backend nas outras). Não reutilizar `lancedb_obgyn/` do repositório principal.

## Como cada uma responde

| Versão | Worktree | Envio com histórico vazio | Contexto entregue ao modelo |
| --- | --- | --- | --- |
| `93e06036` | `.worktrees/evolucao/01-baseline-93e06036` | stdin do loop em `app.py`: uma pergunta e depois `/sair`. Não há HTTP. | Não sai no stdout. Métricas que dependem do contexto ficam indisponíveis. Contexto vazio é o ramo que imprime "Conversa Geral"; isso é comportamento original, não um adaptador. |
| `23bb8bbb` | `.worktrees/evolucao/02-qwen-thinking-23bb8bbb` | `POST /chat` com uma mensagem `sender=user`. Sem `--provider`. | A resposta traz `context` (texto que entrou no payload) e `sources`. String vazia é contexto capturado vazio. Erro de requisição é contexto não capturado. |
| `c40cb620` | `.worktrees/evolucao/03-gemini-c40cb620` | Processo com `--provider gemini`. Uma mensagem em `POST /chat`. | A rota devolve a resposta e as fontes depois da montagem da resposta, não a lista de trechos do prompt. Um chamador externo pode usar as mesmas funções da rota e gravar os trechos antes do retorno. Não editar o código da versão. Se isso não for possível sem mudar o prompt, as métricas de contexto ficam indisponíveis. |
| `dd949d01` | `.worktrees/evolucao/04-chunking-dd949d01` | `--provider gemini --chunking window`. Uma mensagem em `POST /chat`. | Igual à linha anterior: a rota não devolve os trechos do prompt. |
| `f01b0917` | `.worktrees/evolucao/05-thinking-1000-f01b0917` | `--provider gemini --chunking window`. Uma mensagem em `POST /chat`. Não usar `/chat/stream`. | Igual à linha anterior. |
| `af481ee5` | `.worktrees/evolucao/06-final-af481ee5` | `python main.py --provider gemini --chunking window --testset <congelado> --testset_output <json>`. O runner manda uma mensagem e histórico vazio. | `retrieved_contexts` é a lista `chunk["text"]` que entrou no prompt. `status` `ok` com `[]` é contexto vazio. `status` `error` sem a chave é contexto não capturado. |

Nenhuma dessas worktrees tem o `testset_runner.py`, exceto `af481ee5`. Nas outras, o lote não existe no commit. O envio é o caminho de chat da própria versão.

## Configuração conferida no relatório de histórico

| Versão | Modelo da resposta | Thinking | Chunking nesta comparação | Base indexada |
| --- | --- | --- | --- | --- |
| `93e06036` | Ollama `qwen2.5:7b` | não | parágrafo | 3 notas |
| `23bb8bbb` | Ollama `qwen3.5:9b` | teto 300 | parágrafo | 14 notas |
| `c40cb620` | Gemini `gemini-3.6-flash` | `thinking_level = low` | parágrafo | 14 notas |
| `dd949d01` | Gemini `gemini-3.6-flash` | `thinking_level = low` | window 500/100 | 16 notas |
| `f01b0917` | Gemini `gemini-3.6-flash`; Ollama, se fosse usado, teto 1000 | `low` no `POST /chat` | window 500/100 | 16 notas |
| `af481ee5` | Gemini `gemini-3.6-flash`; Ollama, se fosse usado, teto 4000 | `low` no `POST /chat` | window 500/100 | 16 notas |

Embeddings: MiniLM local nas versões 1 e 2, e no provedor Ollama das demais. Com `--provider gemini`, o embedding é `gemini-embedding-001`, 768 dimensões. Isso é chamada paga na primeira indexação de cada worktree Gemini.

Parágrafos contados nos Markdown indexados, sem simular a janela: baseline 46 em 3 arquivos; versões de 14 notas, 189 parágrafos e 46799 caracteres; versões de 16 notas, 222 parágrafos e 51550 caracteres. O número de chunks da janela não foi simulado.
