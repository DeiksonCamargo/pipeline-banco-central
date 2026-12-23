# 0007 — Focus x realizado na gold

- **Data:** 2026-12-23
- **Status:** aceita (altera a regra do IPCA de 12 meses da decisão 0005)

## Contexto
A página precisa comparar a previsão com o resultado sem usar informação do futuro.

## Decisão
**`gld_focus_vs_realizado`**, uma linha por indicador, ano previsto e horizonte.

| Item | Regra |
|---|---|
| Horizontes | última pesquisa até 31/12 do ano anterior, 30/06 e 30/09, com no máximo 10 dias de folga |
| Realizado | IPCA acumulado no ano; meta Selic em 31/12 |
| Chute simples | Selic do dia da pesquisa; IPCA de 12 meses até o mês anterior ao da pesquisa |
| Erro | previsto − realizado, em pontos percentuais |
| Ano aberto | aparece sem realizado e não entra nas médias |
| Primeiro ano | 2012, porque a pesquisa de 31/12/2010 não é coletada |

**`gld_defasagem_credito`**: correlação entre a variação mensal da Selic e a dos juros do
crédito e da inadimplência, com atraso de 0 a 24 meses.

**IPCA de 12 meses oficial (SGS 13522)**, em toda a gold. Compor as variações mensais já
arredondadas diferia do oficial em 0,01 ponto em 5 meses. Em 2022, dava 5,78 e o oficial é 5,79.

## Alternativas consideradas
- **Média das pesquisas do mês** em vez da última: suaviza, mas dilui a informação da data.
- **Chute do IPCA com o acumulado do próprio ano:** mais forte perto do fim do ano, mas deixa
  de ser "fica como está".

## Consequências e limitações
- São 14 anos por horizonte: um choque como 2021 pesa muito na média.
- A 3 meses do fim do ano, o Focus já conhece boa parte da inflação do ano e o chute não usa
  isso, o que favorece o Focus.
- A correlação da defasagem é exploratória e não prova causa.
