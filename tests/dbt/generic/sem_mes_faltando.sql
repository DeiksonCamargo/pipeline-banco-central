{# Série mensal não pode ter buraco entre o primeiro e o último mês. #}
{% test sem_mes_faltando(model, column_name) %}
select esperado.mes
from (
    select generate_series(min({{ column_name }}), max({{ column_name }}), interval '1 month')::date as mes
    from {{ model }}
) as esperado
left join {{ model }} as m on m.{{ column_name }} = esperado.mes
where m.{{ column_name }} is null
{% endtest %}
