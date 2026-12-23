# Pipeline Medalhão com dbt

Projeto de portfólio que demonstra um pipeline de dados em **arquitetura medalhão**
(bronze → silver → gold) construído com **dbt**, usando exclusivamente **dados públicos**.

## Objetivo

Mostrar, de ponta a ponta, como dados brutos de uma fonte pública viram tabelas
analíticas confiáveis:

| Camada     | Papel                                                                     |
|------------|---------------------------------------------------------------------------|
| **Bronze** | Dados como chegam da fonte, sem transformação, só com metadados de carga. |
| **Silver** | Dados limpos, tipados, deduplicados e padronizados.                       |
| **Gold**   | Modelos de negócio prontos para análise (fatos, dimensões, métricas).     |

O projeto também mostra:

- **Testes de qualidade de dados**: testes do dbt (unicidade, não nulo, integridade
  referencial, valores aceitos) e testes customizados onde fizer sentido.
- **Documentação das decisões**: cada escolha relevante de modelagem e de ferramenta
  fica registrada em [`docs/decisoes/`](docs/decisoes/), com contexto e alternativas
  consideradas.
- **Documentação do dbt**: descrições de modelos e colunas, e linhagem gerada pelo
  `dbt docs`.

## Princípios

- **Só dados públicos.** Nenhum dado de empresa, nenhum dado pessoal identificável.
- **Nada de credencial no código.** Configurações sensíveis ficam em variáveis de
  ambiente ou em `profiles.yml` local, que não vai para o repositório.
- **Reprodutível.** Qualquer pessoa deve conseguir clonar o repositório e rodar o
  pipeline seguindo este README.

## Status

🚧 Em construção.

- **Fonte:** API pública SGS do Banco Central do Brasil. São 5 séries: Meta Selic, IPCA,
  dólar, juros médios do crédito e inadimplência ([decisão 0001](docs/decisoes/0001-fonte-sgs-bcb.md)).
- **Banco:** PostgreSQL via Docker, com `dbt-postgres` ([decisão 0002](docs/decisoes/0002-postgres-docker.md)).
- **Bronze:** implementada ([decisão 0003](docs/decisoes/0003-desenho-bronze.md)).
- **Silver:** implementada ([decisão 0004](docs/decisoes/0004-desenho-silver.md)).
- **Gold:** tabela mensal de indicadores ([decisão 0005](docs/decisoes/0005-desenho-gold.md)).

## Como rodar

Pré-requisitos: Python 3.13 e Docker Desktop aberto. Comandos em PowerShell, na raiz do projeto.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
python ingestao\criar_env.py
docker compose up -d --wait
.\.venv\Scripts\python.exe ingestao\extrair_sgs.py
.\dbt.ps1 build
.\dbt.ps1 source freshness
```

Testes do script de ingestão:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests/ingestao
```

## Limitações conhecidas
- Cada execução baixa o histórico inteiro de novo (sem carga incremental).
- A ingestão é manual, sem agendamento.
- O `jsonb` preserva o conteúdo da resposta, não o texto byte a byte.
- Datas removidas pela fonte continuam na silver; não há teste de buracos nas séries diárias.

## Estrutura

```
.
├── docs/decisoes/        # registros de decisões (ADRs)
├── ingestao/             # script, séries e DDL da bronze
├── macros/               # regra de deduplicação e nomes de schema
├── models/               # source bronze, modelos silver e gold
├── tests/dbt/            # testes genéricos do dbt
├── tests/ingestao/       # testes do script
├── docker-compose.yml    # PostgreSQL local
└── dbt.ps1               # carrega o .env e chama o dbt
```
