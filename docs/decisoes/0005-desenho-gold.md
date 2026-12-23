# 0005 — Desenho da camada gold

- **Data:** 2026-12-23
- **Status:** aceita (IPCA de 12 meses alterado pela decisão 0007)

## Contexto
A análise cruza séries diárias e mensais para contar a história juros → inflação → crédito.

## Decisão
Uma tabela, `gold.gld_indicadores_mensais`, com uma linha por mês.

| Métrica | Regra |
|---|---|
| Selic do mês | meta vigente no último dia disponível |
| Dólar | média dos dias úteis; variação sobre o mês anterior |
| IPCA 12 meses | variações mensais compostas; nulo sem os 12 meses |
| Juro real | (1 + Selic) / (1 + IPCA 12m) − 1 |
| Spread do crédito | juros do crédito − meta Selic (p.p.) |
| Inadimplência à frente | valor 6 e 12 meses depois |
| `mes_fechado` | falso no mês da carga |

As regras são cobertas por um teste unitário com dados sintéticos.

## Alternativas consideradas
- **Dólar de fim de mês:** mais sensível a um único dia; a média representa melhor o mês.
- **Várias tabelas (fatos e dimensões):** com um único grão mensal, uma tabela basta.

## Consequências e limitações
- O juro real é retrospectivo (usa inflação passada), não a expectativa de mercado.
- O spread compara a taxa média de todo o crédito, inclusive o direcionado, com a Selic.
- As colunas de inadimplência à frente permitem explorar defasagem, mas não provam
  causalidade.
- Os últimos meses têm valores nulos, porque as fontes publicam com atraso.
