# Página Focus x realizado: plano de construção

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** medir quanto a mediana do Focus chega perto do realizado e publicar isso numa página estática.

**Architecture:** a extração do Focus segue o desenho da bronze do SGS; o dbt escolhe a pesquisa de cada horizonte e calcula os erros; um exportador grava JSON versionado, lido por uma página sem etapa de build.

**Tech Stack:** Python 3.13, PostgreSQL 17, dbt 1.12, HTML/CSS/JS, Chart.js por CDN com versão fixa e integridade.

**Spec:** `docs/superpowers/specs/2026-12-23-pagina-focus-design.md`

## Decidido ao conferir os dados

- **Dólar fora da pontuação e da página.** O BC documenta a regra atual (média da PTAX de venda nos dias úteis de dezembro, em https://www.bcb.gov.br/controleinflacao/faqexpectativa), mas não achei documento dele com a data da mudança. O spec diz: sem isso, não é publicado. O dólar é coletado e fica na silver.
- **Anos previstos a partir de 2012.** Para 2011 falta a pesquisa de 31/12/2010.
- **IPCA desde 2010-01.** O chute de 31/12/2011 precisa dos 12 meses até novembro de 2011. As outras séries continuam em 2011-03.

## Global Constraints

- Dados públicos; não citar pessoas nem instituições privadas; sem recomendação de investimento; sem cookies nem analytics.
- `baseCalculo = 0`; pesquisas desde 2011-01-01; horizontes 31/12 do ano anterior, 30/06 e 30/09.
- Erro = previsto − realizado, em pontos percentuais. Ano aberto não entra nas médias.
- Textos sem travessão. Âmbar só para o chute simples. Realizado em linha cheia, Focus em ponto, chute em losango.
- Nada instalado. Commits locais; envio só com aprovação.

## Review Focus

- API responde 200 com lista vazia: conta como falha, não como carga boa.
- Horizonte ainda no futuro: não gera linha.
- Pesquisa muito antiga usada como se fosse do horizonte: teste limita a 10 dias.
- IPCA do mês do horizonte ainda não publicado: o chute usa até o mês anterior.
- JSON da página não carregou, ou JavaScript/CDN bloqueado: a página explica e mantém as tabelas.

### Task 1: Bronze e silver do Focus

**Files:** criar `ingestao/extrair_focus.py`, `ingestao/focus.yml`, `models/silver/slv_focus_anual.sql`, `tests/ingestao/test_extrair_focus.py`; alterar `ingestao/ddl.sql`, `ingestao/extrair_sgs.py` (`conectar()`, `data_inicial` por série), `ingestao/series.yml`, `_sources.yml`, `_silver.yml`, `_unit_tests.yml`.

**Produces:** `montar_url(indicador, inicio, fim) -> str`; `resposta_valida(status, corpo) -> bool` (200, JSON e `value` não vazio); `bronze.focus_respostas(indicador, janela_inicio, janela_fim, ...)`; `slv_focus_anual(data_pesquisa, indicador, ano_previsto, mediana, media, respondentes, id_resposta, ingerido_em)`.

- [ ] Testes de URL (acento codificado, `baseCalculo eq 0`), lista vazia como falha e `data_inicial` por série; ver falhar; implementar; ver passar.
- [ ] Unit test da silver: revisão mais nova vence, status 500 fica de fora.
- [ ] Carregar os dados reais, `.\dbt.ps1 build`, commit.

### Task 2: Gold

**Files:** criar `models/gold/gld_focus_vs_realizado.sql`, `models/gold/gld_defasagem_credito.sql`; alterar `_gold.yml`, `_unit_tests.yml`.

**Produces:** `gld_focus_vs_realizado(indicador, ano_previsto, horizonte_meses, data_limite, data_pesquisa, focus, chute, realizado, erro_focus, erro_chute, ano_fechado)`, com `horizonte_meses` 12, 6 ou 3; `gld_defasagem_credito(serie, atraso_meses, correlacao, pares)`, com `serie` `juros_credito` ou `inadimplencia`, sobre variações mensais.

- [ ] Unit test: pesquisa posterior ao limite é ignorada; chute não usa IPCA do mês do horizonte nem Selic posterior; erros com sinal; ano aberto com realizado nulo; horizonte futuro ausente.
- [ ] Unit test da defasagem: série deslocada em 2 meses dá correlação 1 no atraso 2.
- [ ] Testes de dados: chave única, 3 horizontes por ano fechado, pesquisa a no máximo 10 dias do limite.
- [ ] Conferir números à mão com fonte independente; commit.

### Task 3: Exportador

**Files:** criar `exportar/gerar_json.py`, `tests/exportar/test_gerar_json.py`, `site/dados/{panorama,credito,previsoes,sobre}.json`.

**Produces:** `panorama.json` (séries mensais), `credito.json` (repasse e defasagem), `previsoes.json` (linhas da gold e `resumo` por indicador e horizonte: `anos`, `erro_medio_focus`, `erro_medio_chute`, `focus_mais_perto`, `empates`), `sobre.json` (data dos dados, contagens).

- [ ] Testes: decimais viram número, nulo continua nulo, resumo ignora ano aberto, empate não conta como vitória, saída idêntica em duas execuções.
- [ ] Implementar, gerar, commit.

### Task 4: Página

**Files:** criar `site/index.html`, `site/focus.css`, `site/focus.js`, `tests/site/test_site.py`, `.github/workflows/pagina.yml`.

- [ ] Funil do erro como abertura; abas Panorama, Crédito, Previsões, Chute simples e Como foi feito, com teclado e endereço próprio (`#credito`).
- [ ] Testes: sem travessão, sem recurso externo além do Chart.js com `integrity`, abas ligadas aos painéis, JSON com os campos usados.
- [ ] Conferir em 1280 e 375 px, claro e escuro, sem rolagem lateral e sem erro no console; commit.

### Task 5: Registro

- [ ] Decisões 0006 (Focus e dólar de fora) e 0007 (gold), README com resultado e limitações, busca de privacidade, suíte completa, commit.
