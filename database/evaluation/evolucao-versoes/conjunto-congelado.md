# Conjunto congelado

Arquivo: `database/evaluation/evolucao-versoes/perguntas-origin-RAGAS.json`
SHA-256: `52ddab9802c2d29172d19f9a74b5b99e3fd7555ac2cb26dbea7891111f9358ac`
Origem: `origin/RAGAS` commit `da658696b704b044c50ec357d9bbda4f39ce21d0` (2026-11-28 19:13:50 -0300, "Mais perguntas", autor victor-rasp-ross).
Arquivo no commit: `database/evaluation/testset_reviewed.json`.

A mensagem do commit diz: "Mais perguntas criadas pelo gemini". Não há registro, neste repositório, de revisão humana dessas referências. O conjunto da branch atual, com 5 casos, não foi alterado.

37 perguntas, `q001`–`q037`. Categorias no arquivo: simple 11, reasoning 2, multi_step 5, trick_expected_pass 5, adversarial_expected_fail 5, refusal 5, clarification 4.

## Verificação dos trechos

Data: 2026-11-28. Base conferida: `database/data_files/` do working tree. Esses Markdown não estão no `git status` e são os 16 arquivos de `af481ee5`.

Método: o trecho citado precisa aparecer no arquivo indicado em `source_document` (vários arquivos separados por ` + `). A comparação colapsa espaço em branco e remove marcação `**` e `__`. Sem isso, q002 e q003 falham só porque o arquivo põe o termo em negrito.

Resultado: 76 de 76 trechos encontrados. Nenhum caso foi editado por causa dessa verificação.

## O que falta na base de cada versão

Contagem pelo diretório que o código indexa, não por todo Markdown do repositório. No baseline, `NOTES_DIR` é `my_notes`, mas só entram `diabetes_gestacional.md`, `plano_de_parto.md` e `pre_eclampsia.md`. Os outros oito Markdown de `my_notes` não são indexados.

| Versão | Arquivos indexados | Perguntas sem nenhuma fonte na base | Fontes só parciais |
| --- | --- | --- | --- |
| `93e06036` | 3 | 25: q001, q004, q005, q008, q009, q010, q011, q012, q013, q014, q015, q017, q018, q022, q025, q026, q027, q029, q030, q031, q033, q034, q035, q036, q037 | q019 e q020 e q028 sem `plano_de_parto_hu.md`; q021 sem `hemorragia_primeiro_trimestre.md` |
| `23bb8bbb` | 14 | q001, q009, q033 (`abordagem_pre_natal.md`, `causas_obito_materno_e_prematuridade.md`) | nenhuma |
| `c40cb620` | 14 | q001, q009, q033 | nenhuma |
| `dd949d01` | 16 | nenhuma | nenhuma |
| `f01b0917` | 16 | nenhuma | nenhuma |
| `af481ee5` | 16 | nenhuma | nenhuma |

Ausência de fonte não vira resposta ruim nem nota zero. Fica registrada na execução daquela versão.
