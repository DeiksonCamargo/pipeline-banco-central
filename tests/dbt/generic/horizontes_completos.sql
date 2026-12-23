{# Ano fechado tem os 3 horizontes, e a pesquisa usada é de até 10 dias antes do limite. #}
{% test horizontes_completos(model) %}
select indicador, ano_previsto
from {{ model }}
group by indicador, ano_previsto
having (bool_and(ano_fechado) and count(*) <> 3)
    or max(data_limite - data_pesquisa) > 10
{% endtest %}
