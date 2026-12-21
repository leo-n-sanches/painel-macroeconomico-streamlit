CREATE TABLE IF NOT EXISTS gold.painel_macro.table_generals

(
    asset STRING,
    last_value DECIMAL(15, 6),
    diff_percent DECIMAL(15, 8),
    date DATE
)

USING DELTA
TBLPROPERTIES ('delta.enableChangeDataFeed' = 'true');

MERGE INTO gold.painel_macro.table_generals AS y

USING
(
    SELECT DISTINCT asset,
        cotacao_venda AS last_value,
        COALESCE((cotacao_venda - LAG(cotacao_venda) OVER(PARTITION BY asset ORDER BY date))/LAG(cotacao_venda) OVER(PARTITION BY asset ORDER BY date), 0)::DECIMAL(15, 8) AS diff_percent,
        date

    FROM silver.painel_macro.ptax

    WHERE is_current = true
    QUALIFY ROW_NUMBER() OVER (PARTITION BY asset ORDER BY date DESC) = 1

    UNION ALL

    SELECT asset,
        rate as last_value,
        COALESCE((rate - LAG(rate) OVER(PARTITION BY asset ORDER BY date))/LAG(rate) OVER(PARTITION BY asset ORDER BY date), 0)::DECIMAL(15, 8) AS diff_percent,
        date

    FROM silver.painel_macro.frankfurther

    WHERE is_current = true
    QUALIFY ROW_NUMBER() OVER (PARTITION BY asset ORDER BY date DESC) = 1

    UNION ALL

    SELECT asset,
        valor as last_value,
        COALESCE((valor - LAG(valor) OVER(PARTITION BY asset ORDER BY date))/LAG(valor) OVER(PARTITION BY asset ORDER BY date), 0)::DECIMAL(15, 8) AS diff_percent,
        date

    FROM silver.painel_macro.bcb

    WHERE is_current = true
    AND asset IN ('ipca', 'selic')
    QUALIFY ROW_NUMBER() OVER (PARTITION BY asset ORDER BY date DESC) = 1

    UNION ALL

    SELECT asset,
        close as last_value,
        COALESCE((close - LAG(close) OVER(PARTITION BY asset ORDER BY date))/LAG(close) OVER(PARTITION BY asset ORDER BY date), 0)::DECIMAL(15, 8) AS diff_percent,
        date

    FROM silver.painel_macro.alphavantage

    WHERE is_current = true
    QUALIFY ROW_NUMBER() OVER (PARTITION BY asset ORDER BY date DESC) = 1

    UNION ALL

    SELECT asset,
        close as last_value,
        COALESCE((close - LAG(close) OVER(PARTITION BY asset ORDER BY date))/LAG(close) OVER(PARTITION BY asset ORDER BY date), 0)::DECIMAL(15, 8) AS diff_percent,
        date

    FROM silver.painel_macro.brapi

    WHERE is_current = true
    QUALIFY ROW_NUMBER() OVER (PARTITION BY asset ORDER BY date DESC) = 1

) AS x

ON y.asset = x.asset

WHEN MATCHED AND (
    x.last_value IS DISTINCT FROM y.last_value OR
    x.diff_percent IS DISTINCT FROM y.diff_percent OR
    x.date IS DISTINCT FROM y.date
    )

    THEN UPDATE SET 
    y.last_value = x.last_value,
    y.diff_percent = x.diff_percent,
    y.date = x.date

WHEN NOT MATCHED 
    THEN INSERT (asset, last_value, diff_percent, date) 
    VALUES (x.asset, x.last_value, x.diff_percent, x.date)