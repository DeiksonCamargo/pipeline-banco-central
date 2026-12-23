# 0006 — Pesquisa Focus como segunda fonte

- **Data:** 2026-12-23
- **Status:** aceita

## Contexto
Para medir quanto as previsões se aproximam do realizado, falta a previsão. O Banco Central
publica as estatísticas da pesquisa Focus na API Expectativas de Mercado.

## Decisão
- `ExpectativasMercadoAnuais`, indicadores IPCA, Selic e Câmbio, pesquisas desde 2011-01-01.
- `baseCalculo = 0`: respostas dos últimos 30 dias, a mesma base do Relatório Focus.
- `bronze.focus_respostas` segue a decisão 0003: JSON cru, uma linha por indicador e ano de
  pesquisa, só com inclusão de linhas. Lista vazia conta como falha.
- **O câmbio é coletado, mas não é pontuado nem publicado.** Hoje o BC define a projeção anual
  como a média da PTAX de venda nos dias úteis de dezembro
  ([perguntas frequentes](https://www.bcb.gov.br/controleinflacao/faqexpectativa), lidas em
  2026-12-23). A [imprensa](https://agenciabrasil.ebc.com.br/economia/noticia/2021-01/banco-central-anuncia-mudancas-no-boletim-focus)
  noticiou a mudança em janeiro de 2021, mas não encontrei documento do BC com a data, e os
  boletins de [22/01/2021](https://www.bcb.gov.br/content/focus/focus/R20210122.pdf) e
  [26/02/2021](https://www.bcb.gov.br/content/focus/focus/R20210226.pdf) ainda trazem o rótulo
  "fim de período". Sem a data, parte dos anos seria comparada com a medida errada.

## Alternativas consideradas
- **Usar a data da imprensa:** resolve quase todos os anos, mas a regra ficaria apoiada em
  fonte secundária que os boletins não confirmam.
- **`baseCalculo = 1`** (respostas mais recentes): amostra menor e diferente do relatório.

## Consequências e limitações
- Se a data aparecer em documento do BC, basta liberar o câmbio na gold.
- A mediana de 30 dias pode incluir respostas desatualizadas.
- O número de respondentes só existe a partir de 2014.
