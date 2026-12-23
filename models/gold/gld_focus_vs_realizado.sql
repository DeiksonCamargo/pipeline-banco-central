-- Uma linha por indicador, ano previsto e horizonte (decisão 0007).
-- O câmbio fica de fora: falta documento do BC com a data em que a definição anual mudou.
with carga as (
    select (max(ingerido_em) at time zone 'America/Sao_Paulo')::date as dia
    from {{ ref('slv_focus_anual') }}
),

realizado as (
    select 'IPCA' as indicador, extract(year from data_referencia)::int as ano_previsto, valor
    from {{ ref('slv_ipca_12m') }}
    where extract(month from data_referencia) = 12
    union all
    select 'Selic', extract(year from data_referencia)::int, valor
    from {{ ref('slv_meta_selic') }}
    where extract(month from data_referencia) = 12
      and extract(day from data_referencia) = 31
),

horizontes as (
    select
        a.indicador,
        a.ano_previsto,
        h.meses as horizonte_meses,
        make_date(a.ano_previsto + h.ano, h.mes, h.dia) as data_limite
    from (
        select distinct indicador, ano_previsto
        from {{ ref('slv_focus_anual') }}
        where indicador in ('IPCA', 'Selic')
          and ano_previsto >= 2012  -- 2011 não tem a pesquisa de 31/12/2010
    ) as a
    cross join (values (12, -1, 12, 31), (6, 0, 6, 30), (3, 0, 9, 30)) as h(meses, ano, mes, dia)
),

previsto as (
    select h.*, f.data_pesquisa, f.mediana as focus
    from horizontes as h
    join carga as c on h.data_limite <= c.dia
    cross join lateral (
        select data_pesquisa, mediana
        from {{ ref('slv_focus_anual') }} as s
        where s.indicador = h.indicador
          and s.ano_previsto = h.ano_previsto
          and s.data_pesquisa between h.data_limite - 10 and h.data_limite
        order by data_pesquisa desc
        limit 1
    ) as f
),

com_chute as (
    -- "fica como está", só com o que já era conhecido no dia da pesquisa
    select
        p.*,
        case p.indicador
            when 'Selic' then (
                select s.valor
                from {{ ref('slv_meta_selic') }} as s
                where s.data_referencia <= p.data_pesquisa
                order by s.data_referencia desc
                limit 1
            )
            when 'IPCA' then (
                -- o IPCA de um mês sai no mês seguinte
                select i.valor
                from {{ ref('slv_ipca_12m') }} as i
                where i.data_referencia = (date_trunc('month', p.data_pesquisa) - interval '1 month')::date
            )
        end as chute
    from previsto as p
)

select
    c.indicador,
    c.ano_previsto,
    c.horizonte_meses,
    c.data_limite,
    c.data_pesquisa,
    round(c.focus, 2) as focus,
    c.chute,
    r.valor as realizado,
    round(c.focus, 2) - r.valor as erro_focus,
    c.chute - r.valor as erro_chute,
    r.valor is not null as ano_fechado
from com_chute as c
left join realizado as r using (indicador, ano_previsto)
order by c.indicador, c.ano_previsto, c.horizonte_meses desc
