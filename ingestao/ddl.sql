create schema if not exists bronze;

create table if not exists bronze.sgs_respostas (
    id              bigserial primary key,
    id_execucao     uuid        not null,
    codigo_serie    int         not null,
    janela_inicio   date        not null,
    janela_fim      date        not null,
    url_requisicao  text        not null,
    status_http     int,          -- nulo quando não houve resposta
    payload         jsonb,
    ingerido_em     timestamptz not null default now()
);

create table if not exists bronze.focus_respostas (
    id              bigserial primary key,
    id_execucao     uuid        not null,
    indicador       text        not null,
    janela_inicio   date        not null,
    janela_fim      date        not null,
    url_requisicao  text        not null,
    status_http     int,          -- nulo quando não houve resposta
    payload         jsonb,
    ingerido_em     timestamptz not null default now()
);
