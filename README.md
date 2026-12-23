# Pipeline Medalhão com dbt: juros, inflação e crédito no Brasil

Projeto de portfólio que leva dados da API do Banco Central até uma tabela mensal pronta
para análise, em arquitetura medalhão (bronze → silver → gold), com Python, PostgreSQL e dbt.
Usa só dados públicos e não precisa de conta nem de chave de API.

A pergunta por trás dos dados: **como a Selic, a inflação e o câmbio se relacionam com o
custo do crédito e a inadimplência?**

## Arquitetura

```mermaid
flowchart LR
    api["API SGS<br/>Banco Central"] -->|"extrair_sgs.py"| bronze["bronze<br/>sgs_respostas<br/>(JSON cru)"]
    bronze -->|dbt| silver["silver<br/>5 tabelas<br/>(tipadas e sem duplicatas)"]
    silver -->|dbt| gold["gold<br/>gld_indicadores_mensais"]
```

| Camada | O que faz |
|---|---|
| **Bronze** | Uma linha por requisição, com a resposta da API sem transformação e a hora de chegada. Só recebe linhas novas. |
| **Silver** | Uma tabela por série, com data e valor tipados. Para cada data fica a carga mais recente. |
| **Gold** | Uma linha por mês, desde março de 2011, com as métricas abaixo. |

### Séries usadas

| Código SGS | Série | Periodicidade |
|---|---|---|
| 432 | Meta Selic (% a.a.) | diária |
| 433 | IPCA, variação no mês (%) | mensal |
| 1 | Dólar PTAX venda (R$/US$) | dias úteis |
| 20714 | Taxa média de juros do crédito (% a.a.) | mensal |
| 21082 | Inadimplência acima de 90 dias (%) | mensal |

Fonte: Banco Central do Brasil, [Portal de Dados Abertos](https://dadosabertos.bcb.gov.br/)
(licença ODbL).

### Métricas da gold

| Coluna | Regra |
|---|---|
| `selic_meta` | meta vigente no último dia disponível do mês |
| `dolar_medio`, `dolar_variacao_pct` | média dos dias úteis e variação sobre o mês anterior |
| `ipca_mes`, `ipca_12m` | variação do mês e 12 meses compostos |
| `juro_real` | (1 + Selic) / (1 + IPCA 12m) − 1 |
| `juros_credito`, `spread_credito_pp` | taxa do crédito e diferença para a Selic |
| `inadimplencia`, `..._6m_depois`, `..._12m_depois` | valor no mês e adiante, para estudar defasagem |
| `mes_fechado` | falso no mês da carga |

## Qualidade dos dados

- **45 testes de dados** no dbt: unicidade, não nulo, códigos aceitos, faixas plausíveis de
  valor e meses faltando.
- **2 testes unitários** do dbt: a deduplicação da silver e as métricas da gold.
- **9 testes** do script de ingestão: janelas de datas, novas tentativas e gravação do corpo.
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
.\dbt.ps1 build
.\dbt.ps1 source freshness
```

Se o PowerShell bloquear o `dbt.ps1`, libere scripts só na janela atual com
`Set-ExecutionPolicy -Scope Process RemoteSigned`.

Para consultar o resultado:

```powershell
docker compose exec postgres psql -U medalhao -d medalhao -P pager=off -c "select * from gold.gld_indicadores_mensais order by mes desc limit 12"
```

Documentação e linhagem do dbt, no navegador:

```powershell
.\dbt.ps1 docs generate
.\dbt.ps1 docs serve
```

Testes do script de ingestão:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests/ingestao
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

## Limitações

**Da análise**
- O juro real é retrospectivo: usa a inflação passada, não a expectativa.
- O spread compara a média de todo o crédito (inclusive o direcionado) com a meta Selic.
- A defasagem da inadimplência é exploratória e não prova causalidade.
- Os meses mais recentes têm campos vazios, porque as fontes publicam com atraso.

**Da engenharia**
- Cada execução baixa o histórico inteiro de novo (sem carga incremental).
- A ingestão é manual: não há agendamento, orquestração nem CI.
- O `jsonb` preserva o conteúdo da resposta, não o texto byte a byte.
- Se a fonte remover uma data já publicada, ela continua na silver.
- Não há teste de buracos nas séries diárias, o que exigiria um calendário de feriados.
- As faixas dos testes de valor foram escolhidas à mão.
- Roda só localmente, e os comandos foram pensados para Windows (PowerShell).

## Estrutura

```
.
├── docs/decisoes/        # registros de decisões (ADRs)
├── ingestao/             # script, séries e DDL da bronze
├── macros/               # deduplicação e nomes de schema
├── models/               # source bronze, modelos silver e gold
├── tests/                # testes do script e testes genéricos do dbt
├── docker-compose.yml    # PostgreSQL local
└── dbt.ps1               # carrega o .env e chama o dbt
```

## Licença

Código sob a [licença MIT](LICENSE). Os dados são do Banco Central do Brasil e seguem a
licença ODbL.
