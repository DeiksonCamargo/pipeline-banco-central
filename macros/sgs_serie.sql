{#
  Desaninha e tipa uma série do SGS. Fica só a versão mais recente de cada data
  e descarta datas posteriores ao dia da carga.
#}
{% macro sgs_serie(codigo) %}
with observacoes as (
    select
        to_date(o ->> 'data', 'DD/MM/YYYY') as data_referencia,
        nullif(o ->> 'valor', '')::numeric  as valor,
        r.id                                as id_resposta,
        r.ingerido_em
    from {{ source('bronze', 'sgs_respostas') }} as r
    cross join lateral jsonb_array_elements(r.payload) as o
    where r.codigo_serie = {{ codigo }}
      and r.status_http = 200
)

select distinct on (data_referencia)
    data_referencia,
    valor,
    id_resposta,
    ingerido_em
from observacoes
where data_referencia <= (ingerido_em at time zone 'America/Sao_Paulo')::date
order by data_referencia, ingerido_em desc, id_resposta desc
{% endmacro %}
