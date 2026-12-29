# Pipeline Banco Central: juros, inflação e crédito no Brasil

Projeto de portfólio que leva dados da API do Banco Central até uma tabela mensal pronta
para análise, em arquitetura medalhão (bronze → silver → gold), com Python, PostgreSQL e dbt.
Usa só dados públicos e não precisa de conta nem de chave de API.

**[Abrir a página](https://deiksoncamargo.github.io/pipeline-banco-central/)** · **[Dicionário de dados e linhagem](https://deiksoncamargo.github.io/pipeline-banco-central/docs/)** (dbt docs)

A pergunta por trás dos dados: **como a Selic, a inflação e o câmbio se relacionam com o
custo do crédito e a inadimplência?** E, desde a segunda fase: **quanto as previsões do
mercado chegam perto do que acontece?**

![Desenho do pipeline: as APIs SGS e Focus do Banco Central são lidas por scripts Python, que gravam o JSON cru na camada bronze do PostgreSQL em Docker. O dbt cria as camadas silver e gold e testa os dados. A gold vira arquivos JSON que alimentam a página web.](docs/desenho.webp)

## Resultado: quanto o Focus chega perto

Erro médio (sem o sinal, em pontos percentuais) nos 14 anos de 2012 a 2025, contra o chute
simples de que tudo "fica como está":

| | Focus | Chute | Focus mais perto | Chute mais perto | Empate |
|---|---|---|---|---|---|
| IPCA, 12 meses antes | 1,38 | 2,10 | 8 anos | 5 | 1 |
| IPCA, 6 meses antes | 1,16 | 1,56 | 9 anos | 4 | 1 |
| IPCA, 3 meses antes | 0,68 | 0,96 | 7 anos | 5 | 2 |
| Selic, 12 meses antes | 2,19 | 2,86 | 9 anos | 3 | 2 |
| Selic, 6 meses antes | 0,70 | 1,41 | 9 anos | 0 | 5 |
| Selic, 3 meses antes | 0,21 | 0,73 | 7 anos | 0 | 7 |

O Focus ganha na média e melhora conforme o ano avança, mas não ganha todo ano. São poucos
anos, então diferenças pequenas podem ser acaso. A página em [`site/`](site/) mostra os
gráficos.

## Arquitetura

```mermaid
flowchart LR
    sgs["API SGS<br/>Banco Central"] -->|"extrair_sgs.py"| bronze["bronze<br/>2 tabelas<br/>(JSON cru)"]
    focus["API Expectativas (Focus)<br/>Banco Central"] -->|"extrair_focus.py"| bronze
    bronze -->|dbt| silver["silver<br/>7 tabelas<br/>(tipadas e sem duplicatas)"]
    silver -->|dbt| gold["gold<br/>3 tabelas"]
    gold -->|"gerar_json.py"| pagina["página estática<br/>site/"]
```

| Camada | O que faz |
|---|---|
| **Bronze** | Uma linha por requisição, com a resposta da API sem transformação e a hora de chegada. Só recebe linhas novas. |
| **Silver** | Uma tabela por série e uma para o Focus, tipadas. Para cada data fica a carga mais recente. |
| **Gold** | `gld_indicadores_mensais` (uma linha por mês, desde março de 2011), `gld_focus_vs_realizado` (previsão e resultado por ano e antecedência) e `gld_defasagem_credito`. |

### Séries usadas

| Código SGS | Série | Periodicidade |
|---|---|---|
| 432 | Meta Selic (% a.a.) | diária |
| 433 | IPCA, variação no mês (%) | mensal |
| 13522 | IPCA acumulado em 12 meses (%) | mensal |
| 1 | Dólar PTAX venda (R$/US$) | dias úteis |
| 20714 | Taxa média de juros do crédito (% a.a.) | mensal |
| 21082 | Inadimplência acima de 90 dias (%) | mensal |

Fonte: Banco Central do Brasil, [Portal de Dados Abertos](https://dadosabertos.bcb.gov.br/)
(licença ODbL).

Da pesquisa Focus, a API [Expectativas de Mercado](https://dadosabertos.bcb.gov.br/dataset/expectativas-mercado):
previsões anuais de IPCA, Selic e câmbio desde 2011.

### Métricas da tabela mensal

| Coluna | Regra |
|---|---|
| `selic_meta` | meta vigente no último dia disponível do mês |
| `dolar_medio`, `dolar_variacao_pct` | média dos dias úteis e variação sobre o mês anterior |
| `ipca_mes`, `ipca_12m` | variação do mês e acumulado oficial de 12 meses |
| `juro_real` | (1 + Selic) / (1 + IPCA 12m) − 1 |
| `juros_credito`, `spread_credito_pp` | taxa do crédito e diferença para a Selic |
| `inadimplencia`, `..._6m_depois`, `..._12m_depois` | valor no mês e adiante, para estudar defasagem |
| `mes_fechado` | falso no mês da carga |

## Qualidade dos dados

- **84 testes de dados** no dbt: unicidade, não nulo, valores aceitos, faixas plausíveis,
  meses faltando e os três horizontes de cada ano fechado.
- **5 testes unitários** do dbt: deduplicação da silver, métricas da gold, comparação do Focus
  sem olhar o futuro e defasagem do crédito.
- **27 testes em Python**: ingestão, exportador e página. Dois deles comparam os dados publicados
  com o IPCA oficial e com um boletim Focus em PDF.
- **Freshness** da bronze: aviso após 7 dias sem carga e erro após 35.

## Como rodar

Pré-requisitos: Git, Python 3.13 e Docker Desktop aberto. Comandos em PowerShell, na raiz
do projeto. A porta 5432 precisa estar livre; se não estiver, troque `POSTGRES_PORT` no `.env`
antes de subir o banco.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
python ingestao\criar_env.py
docker compose up -d --wait
.\.venv\Scripts\python.exe ingestao\extrair_sgs.py
.\.venv\Scripts\python.exe ingestao\extrair_focus.py
.\dbt.ps1 build
.\dbt.ps1 source freshness
```

Se o PowerShell bloquear o `dbt.ps1`, libere scripts só na janela atual com
`Set-ExecutionPolicy -Scope Process RemoteSigned`.

Para consultar o resultado:

```powershell
docker compose exec postgres psql -U banco_central -d banco_central -P pager=off -c "select * from gold.gld_indicadores_mensais order by mes desc limit 12"
```

Documentação e linhagem do dbt, no navegador:

```powershell
.\dbt.ps1 docs generate
.\dbt.ps1 docs serve
```

Testes em Python:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests/ingestao
.\.venv\Scripts\python.exe -m unittest discover -s tests/exportar
.\.venv\Scripts\python.exe -m unittest discover -s tests/site
```

Para atualizar os dados da página e vê-la localmente (o estilo vem do repositório
`DeiksonCamargo.github.io`, que precisa estar na pasta ao lado):

```powershell
.\.venv\Scripts\python.exe exportar\gerar_json.py
.\.venv\Scripts\python.exe servir.py
```

Para desligar o banco, mantendo os dados: `docker compose stop`.

## Decisões

Cada escolha tem um registro com contexto e alternativas em [`docs/decisoes/`](docs/decisoes/).

| Decisão | Resumo |
|---|---|
| [0001 — Fonte](docs/decisoes/0001-fonte-sgs-bcb.md) | API do Banco Central, para ter ingestão real em vez de um arquivo pronto. |
| [0002 — Banco](docs/decisoes/0002-postgres-docker.md) | PostgreSQL em Docker, com senha só no `.env`. |
| [0003 — Bronze](docs/decisoes/0003-desenho-bronze.md) | JSON cru, só com inclusão de linhas, para preservar revisões. |
| [0004 — Silver](docs/decisoes/0004-desenho-silver.md) | Uma tabela por série, com a mesma macro de deduplicação. |
| [0005 — Gold](docs/decisoes/0005-desenho-gold.md) | Um único grão mensal. |
| [0006 — Focus](docs/decisoes/0006-fonte-focus.md) | Segunda fonte, e por que o câmbio não é pontuado. |
| [0007 — Focus x realizado](docs/decisoes/0007-gold-focus.md) | Horizontes, chute simples e IPCA de 12 meses oficial. |

## Limitações

**Da análise**
- O juro real é retrospectivo: usa a inflação passada, não a expectativa.
- O spread compara a média de todo o crédito (inclusive o direcionado) com a meta Selic.
- A defasagem da inadimplência é exploratória e não prova causalidade.
- As previsões de câmbio ficam de fora: falta documento do BC com a data em que a definição mudou.
- A comparação do Focus tem só 14 anos, e choques como 2015 e 2021 pesam muito na média.
- A 3 meses do fim do ano, o Focus já conhece boa parte da inflação do ano; o chute não usa isso.
- Os meses mais recentes têm campos vazios, porque as fontes publicam com atraso.

**Da engenharia**
- Cada execução baixa o histórico inteiro de novo (sem carga incremental).
- A ingestão é manual: não há agendamento nem orquestração. O CI roda os testes em Python e
  publica a página, mas não o dbt.
- O `jsonb` preserva o conteúdo da resposta, não o texto byte a byte.
- Se a fonte remover uma data já publicada, ela continua na silver.
- Não há teste de buracos nas séries diárias, o que exigiria um calendário de feriados.
- As faixas dos testes de valor foram escolhidas à mão.
- O pipeline roda só localmente, e os comandos foram pensados para Windows (PowerShell).

## Estrutura

```
.
├── docs/decisoes/        # registros de decisões (ADRs)
├── exportar/             # gera os JSON da página
├── ingestao/             # scripts, séries e DDL da bronze
├── macros/               # deduplicação e nomes de schema
├── models/               # source bronze, modelos silver e gold
├── site/                 # página estática e seus dados
├── tests/                # testes em Python e testes genéricos do dbt
├── docker-compose.yml    # PostgreSQL local
├── servir.py             # mostra a página localmente
└── dbt.ps1               # carrega o .env e chama o dbt
```

## Licença

Código sob a [licença MIT](LICENSE). Os dados são do Banco Central do Brasil e seguem a
licença ODbL.
