# 0004 — Desenho da camada silver

- **Data:** 2026-12-23
- **Status:** aceita

## Contexto
A bronze guarda uma linha por requisição, com o JSON cru. A análise precisa de uma linha por
data, com tipos corretos e qualidade verificada.

## Decisão
- **Um modelo por série** no schema `silver`, materializado como tabela, todos gerados pela
  macro `sgs_serie`.
- **Tipagem:** `data` vira `date`, `valor` vira `numeric`; texto vazio vira nulo e é pego pelo
  teste `not_null`.
- **Deduplicação:** para cada data vence a carga mais recente (`ingerido_em`, depois `id`).
- Só entram respostas com status 200, e datas posteriores ao dia da carga são descartadas.
- **Testes:** unicidade e não nulo, faixas plausíveis (`entre`), meses sem buraco nas séries
  mensais (`sem_mes_faltando`) e um teste unitário da deduplicação.
- Os testes genéricos são próprios do projeto, para não depender do pacote `dbt_utils`.

## Alternativas consideradas
- **Uma tabela longa com todas as séries:** menos arquivos, mas faixas e regras de cada série
  ficariam mais difíceis de testar.
- **Modelo incremental:** desnecessário para o volume atual.

## Consequências
- Se o BCB remover uma data já publicada, ela continua na silver, pois a versão antiga
  permanece na bronze.
- As faixas de valor são limites de sanidade escolhidos à mão; um valor real fora delas faz o
  build falhar e pede revisão.
- Não há teste de buraco nas séries diárias (feriados exigiriam um calendário).
