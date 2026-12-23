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
- **Bronze:** desenho aprovado, ainda não implementado ([decisão 0003](docs/decisoes/0003-desenho-bronze.md)).
- **Silver e gold:** próximas etapas.

## Estrutura (prevista)

```
.
├── docs/
│   └── decisoes/      # registros de decisões (ADRs)
└── README.md
```

As pastas do projeto dbt (`models/bronze`, `models/silver`, `models/gold`, `tests/`,
`seeds/`, etc.) serão adicionadas nas próximas etapas.
