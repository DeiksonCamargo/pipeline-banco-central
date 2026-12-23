# 0001 — Fonte de dados: API SGS do Banco Central

- **Data:** 2026-12-23
- **Status:** aceita (código 433 ainda pendente de conferência)

## Contexto
O projeto precisa de uma fonte pública, sem dados de empresa nem dados pessoais, que
permita demonstrar ingestão real via API e que renda métricas de negócio na camada gold.

## Decisão
Usar o **Sistema Gerenciador de Séries Temporais (SGS)** do Banco Central do Brasil, via
API pública `api.bcb.gov.br`, que não exige chave nem credencial.

Séries escolhidas:

| Código | Série | Periodicidade | Por que entra |
|---|---|---|---|
| 432 | Meta Selic definida pelo Copom (% a.a.) | diária | A causa: o preço do dinheiro. |
| 433 | IPCA, variação mensal (%) | mensal | O alvo da Selic; base do IPCA 12m e do juro real. |
| 1 | Dólar comercial, venda (R$/US$) | diária (dias úteis) | Canal externo da inflação; traz os desafios de série diária. |
| 20714 | Taxa média de juros das operações de crédito, total (% a.a.) | mensal | Transmissão da Selic para a ponta; base do spread. |
| 21082 | Inadimplência da carteira de crédito, total (%) | mensal | O efeito final, com defasagem. |

Período: de **01/03/2011** (início das séries de crédito na metodologia atual) até hoje.

**A história:** o Copom sobe a Selic para conter o IPCA, que é pressionado pelo câmbio. O
juro do crédito sobe, com spread. Meses depois, a inadimplência reage.

## Alternativas consideradas
- **Olist (Kaggle):** bom para modelagem dimensional, mas muito usado em portfólios e sem
  ingestão via API.
- **NYC Taxi (TLC):** volume interessante, mas é download de arquivo, não API, e não tem
  contexto brasileiro.
- **Portal da Transparência:** API exige chave cadastrada, o que adiciona credencial ao
  projeto.

## Consequências
- O volume é pequeno (milhares de linhas). O foco do projeto passa a ser a qualidade da
  ingestão e da modelagem, não a escala.
- Séries com periodicidades diferentes (diária e mensal) exigem uma decisão explícita de
  agregação na gold.
- Os códigos foram definidos de memória e depois conferidos (ver abaixo).

## Conferência dos códigos (2026-12-23)
Conferidos no Portal de Dados Abertos do BCB (dadosabertos.bcb.gov.br):

| Código | Resultado |
|---|---|
| 432 | ✅ "Taxa de juros - Meta Selic definida pelo Copom", % a.a., diária. |
| 1 | ✅ "Taxa de câmbio - Livre - Dólar americano (venda) - diário" (PTAX), desde 1984. |
| 20714 | ✅ Taxa média de juros das novas operações de crédito, total (livre + direcionado), % a.a., mensal, desde mar/2011. |
| 21082 | ✅ Percentual da carteira com atraso superior a 90 dias, total (livre + direcionado), mensal, desde mar/2011. |
| 433 | ⚠️ Não encontrado no catálogo de dados abertos. Precisa ser conferido no portal SGS ou na primeira chamada à API, antes de entrar na bronze. |

O portal também informa que, desde 26/03/2025, consultas a séries diárias têm o volume
limitado: no máximo 10 anos entre `dataInicial` e `dataFinal`. Isso confirma a decisão de
quebrar o período em janelas.
