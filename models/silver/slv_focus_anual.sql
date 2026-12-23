-- Uma linha por dia de pesquisa, indicador e ano previsto; vale a carga mais recente.
with expectativas as (
    select
        (o ->> 'Data')::date              as data_pesquisa,
        o ->> 'Indicador'                 as indicador,
        (o ->> 'DataReferencia')::int     as ano_previsto,
        (o ->> 'Mediana')::numeric        as mediana,
        (o ->> 'Media')::numeric          as media,
        (o ->> 'numeroRespondentes')::int as respondentes,
        r.id                              as id_resposta,
        r.ingerido_em
    from {{ source('bronze', 'focus_respostas') }} as r
    cross join lateral jsonb_array_elements(r.payload -> 'value') as o
    where r.status_http = 200
      and (o ->> 'baseCalculo')::int = 0
)

select distinct on (indicador, ano_previsto, data_pesquisa)
    data_pesquisa,
    indicador,
    ano_previsto,
    mediana,
    media,
    respondentes,
    id_resposta,
    ingerido_em
from expectativas
order by indicador, ano_previsto, data_pesquisa, ingerido_em desc, id_resposta desc
