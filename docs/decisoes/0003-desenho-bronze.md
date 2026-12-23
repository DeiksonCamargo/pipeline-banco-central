# 0003 — Desenho da camada bronze

- **Data:** 2026-12-23
- **Status:** aceita

## Contexto
A bronze precisa guardar o dado exatamente como veio da API do SGS e registrar quando ele
chegou, para que qualquer transformação posterior seja auditável e reprocessável.

## Como a API responde
```
GET https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados?formato=json&dataInicial=dd/MM/aaaa&dataFinal=dd/MM/aaaa
```
```json
[{"data":"01/03/2011","valor":"11.75"}, {"data":"02/03/2011","valor":"11.75"}]
```
A data vem em `dd/MM/aaaa` e o valor vem como texto. Séries diárias aceitam no máximo
10 anos por requisição.

## Decisão
**Ingestão:** o script `ingestao/extrair_sgs.py` (Python, com `requests` e `psycopg`) lê as
séries e o período de `ingestao/series.yml`. Ele quebra o período em **janelas anuais** e
faz um GET por série e janela, com timeout e retry com backoff para erros 429 e 5xx.

**Tabela `bronze.sgs_respostas`**, append-only, com uma linha por requisição:

| Coluna | Tipo | Conteúdo |
|---|---|---|
| `id` | bigserial | chave técnica |
| `id_execucao` | uuid | agrupa as linhas de uma mesma execução |
| `codigo_serie` | int | código SGS |
| `janela_inicio`, `janela_fim` | date | parâmetros pedidos |
| `url_requisicao` | text | URL exata chamada |
| `status_http` | int | código de retorno |
| `payload` | jsonb | corpo da resposta exatamente como veio |
| `ingerido_em` | timestamptz | quando o dado chegou |

Regras:
- **Nada é transformado na bronze:** sem desaninhar o payload e sem converter tipos.
- **Append-only:** cada execução acrescenta linhas, e nada é atualizado ou apagado.
- **Erros também são gravados** (status ≠ 200), para auditoria.
- No dbt, a tabela é declarada como `source`, com teste de *freshness* em `ingerido_em`.

## Alternativas consideradas
- **Upsert por (série, data):** mais enxuto, mas perde o histórico de revisões. O BCB
  revisa séries de crédito retroativamente.
- **Uma linha por observação já na bronze:** facilitaria a silver, mas seria uma
  transformação (desaninhar e interpretar o JSON) antes da camada de qualidade.
- **Arquivos JSON em disco:** simples, mas tira a bronze do alcance do dbt e dos testes de
  freshness.

## Consequências
- A silver precisa desaninhar o `payload`, converter data e valor, e deduplicar pegando a
  versão mais recente (`ingerido_em`) de cada par (série, data).
- Cada execução completa grava de novo todo o histórico. O volume é pequeno, então isso é
  aceitável. A carga incremental fica como melhoria futura.

## Notas da implementação (2026-12-23)
- `jsonb` preserva os valores, mas pode reorganizar espaços e ordem de chaves. O "exatamente
  como veio" vale para o conteúdo, não para os bytes.
- Resposta que não é JSON (ex.: página HTML de erro) é guardada como string JSON.
- Se não houver resposta alguma, a linha é gravada com `status_http` e `payload` nulos.
- Primeira carga: 80 requisições, todas com status 200.
