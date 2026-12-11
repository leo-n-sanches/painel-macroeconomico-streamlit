SELECT "ptax"::STRING as api,
       asset,
       date,
       cotacao_venda

from silver.painel_macro.ptax

WHERE is_current = true

UNION ALL

SELECT "frankfurther"::STRING as api,
       asset,
       date,
       rate

from silver.painel_macro.frankfurther

WHERE is_current = true