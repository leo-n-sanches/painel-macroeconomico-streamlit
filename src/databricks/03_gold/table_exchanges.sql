CREATE TABLE IF NOT EXISTS gold.painel_macro.table_exchanges
(
    api STRING,
    asset STRING,
    date DATE,
    value DECIMAL(15, 6),
    diff_percent DECIMAL(15, 8),
    diff DECIMAL(15, 6)
)

USING DELTA
TBLPROPERTIES ('delta.enableChangeDataFeed' = 'true');

MERGE INTO gold.painel_macro.table_exchanges AS y
USING (

WITH teste AS (

    SELECT "ptax"::STRING as api,
        asset,
        date,
        cotacao_venda as value

    from silver.painel_macro.ptax

    WHERE is_current = true

    UNION ALL

    SELECT "frankfurther"::STRING as api,
        asset,
        date,
        rate as value

    from silver.painel_macro.frankfurther

    WHERE is_current = true
)

SELECT *,
    COALESCE((value - LAG(value) OVER(PARTITION BY asset ORDER BY date))/LAG(value) OVER(PARTITION BY asset ORDER BY date), 0)::DECIMAL(15, 8) AS diff_percent,
    COALESCE((value - LAG(value) OVER(PARTITION BY asset ORDER BY date)), 0)::DECIMAL(15, 6) AS diff

FROM teste

) AS x
ON y.date = x.date AND y.asset = x.asset

WHEN MATCHED AND (
    y.diff_percent IS DISTINCT FROM x.diff_percent OR
    y.diff IS DISTINCT FROM x.diff OR
    y.value IS DISTINCT FROM x.value
)
    THEN UPDATE SET 
    y.value = x.value,
    y.diff_percent = x.diff_percent,
    y.diff = x.diff

WHEN NOT MATCHED
    THEN INSERT (api, asset, date, value, diff_percent, diff)
    VALUES (x.api, x.asset, x.date, x.value, x.diff_percent, x.diff)
