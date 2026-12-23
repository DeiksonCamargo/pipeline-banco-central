# 0002 — Banco de dados: PostgreSQL via Docker

- **Data:** 2026-12-23
- **Status:** aceita

## Contexto
O dbt precisa de um banco para materializar as camadas bronze, silver e gold. O projeto
deve ser reprodutível por qualquer pessoa e não pode ter credenciais no código.

## Decisão
Usar **PostgreSQL rodando em container Docker** (via `docker compose`), com o adapter
`dbt-postgres`. As camadas são separadas em schemas: `bronze`, `silver` e `gold`.

A senha do banco fica no arquivo `.env`, que é ignorado pelo git. O repositório só leva um
`.env.example` com nomes de variáveis e valores de exemplo. O `profiles.yml` do dbt lê as
credenciais com `env_var()`.

## Alternativas consideradas
- **DuckDB local:** mais simples (um arquivo, sem servidor), mas menos próximo de um
  ambiente de produção.
- **Data warehouse em nuvem (BigQuery, Snowflake):** exigiria conta e credenciais, o que
  dificulta a reprodução por terceiros.

## Consequências
- Para rodar o projeto é preciso ter o Docker instalado.
- O tipo `jsonb` do Postgres permite guardar a resposta da API sem transformar nada na
  bronze e desaninhar com SQL na silver.
- Mesmo sendo local, existe uma senha: o `.env` e o `profiles.yml` nunca entram no repositório.
