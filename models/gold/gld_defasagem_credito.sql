-- Correlação entre a variação mensal da Selic e a variação do crédito k meses depois.
with variacoes as (
    select
        mes,
        selic_meta - lag(selic_meta) over ordem as d_selic,
        juros_credito - lag(juros_credito) over ordem as d_juros_credito,
        inadimplencia - lag(inadimplencia) over ordem as d_inadimplencia
    from {{ ref('gld_indicadores_mensais') }}
    where mes_fechado
    window ordem as (order by mes)
),

credito as (
    select mes, 'juros_credito' as serie, d_juros_credito as variacao from variacoes
    union all
    select mes, 'inadimplencia', d_inadimplencia from variacoes
)

select
    c.serie,
    k as atraso_meses,
    round(corr(c.variacao, s.d_selic)::numeric, 3) as correlacao,
    count(*)::int as pares
from credito as c
cross join generate_series(0, 24) as k
join variacoes as s on s.mes = (c.mes - make_interval(months => k))::date
where c.variacao is not null
  and s.d_selic is not null
group by c.serie, k
having count(*) >= 3  -- com 2 pares a correlação é sempre 1 ou -1
order by c.serie, k
