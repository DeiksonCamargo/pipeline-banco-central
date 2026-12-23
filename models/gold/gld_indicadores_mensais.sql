with selic as (
    -- meta vigente no último dia disponível de cada mês; define o calendário
    select distinct on (date_trunc('month', data_referencia))
        date_trunc('month', data_referencia)::date as mes,
        valor as selic_meta
    from {{ ref('slv_meta_selic') }}
    order by date_trunc('month', data_referencia), data_referencia desc
),

dolar as (
    select
        date_trunc('month', data_referencia)::date as mes,
        avg(valor) as dolar_medio
    from {{ ref('slv_dolar_venda') }}
    group by 1
),

carga as (
    select (max(ingerido_em) at time zone 'America/Sao_Paulo')::date as dia
    from {{ ref('slv_dolar_venda') }}
),

ipca as (
    -- 12 meses compostos; nulo enquanto não houver os 12
    select
        data_referencia as mes,
        valor as ipca_mes,
        case when count(*) over janela = 12
             then (exp(sum(ln(1 + valor / 100)) over janela) - 1) * 100
        end as ipca_12m
    from {{ ref('slv_ipca_mensal') }}
    window janela as (order by data_referencia rows between 11 preceding and current row)
),

mensal as (
    select
        s.mes,
        s.selic_meta,
        d.dolar_medio,
        (d.dolar_medio / lag(d.dolar_medio) over ordem - 1) * 100 as dolar_variacao_pct,
        i.ipca_mes,
        i.ipca_12m,
        j.valor as juros_credito,
        n.valor as inadimplencia,
        lead(n.valor, 6) over ordem as inadimplencia_6m_depois,
        lead(n.valor, 12) over ordem as inadimplencia_12m_depois
    from selic as s
    left join dolar as d using (mes)
    left join ipca as i using (mes)
    left join {{ ref('slv_juros_credito') }} as j on j.data_referencia = s.mes
    left join {{ ref('slv_inadimplencia') }} as n on n.data_referencia = s.mes
    window ordem as (order by s.mes)
)

select
    m.mes,
    m.selic_meta,
    round(m.dolar_medio, 4) as dolar_medio,
    round(m.dolar_variacao_pct, 2) as dolar_variacao_pct,
    m.ipca_mes,
    round(m.ipca_12m, 2) as ipca_12m,
    round(((1 + m.selic_meta / 100) / (1 + m.ipca_12m / 100) - 1) * 100, 2) as juro_real,
    m.juros_credito,
    m.juros_credito - m.selic_meta as spread_credito_pp,
    m.inadimplencia,
    m.inadimplencia_6m_depois,
    m.inadimplencia_12m_depois,
    m.mes < date_trunc('month', c.dia) as mes_fechado
from mensal as m
cross join carga as c
order by m.mes
