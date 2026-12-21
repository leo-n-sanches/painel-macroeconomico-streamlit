CREATE TABLE IF NOT EXISTS gold.painel_macro.table_stocks

(
    asset STRING,
    last_value DECIMAL(15, 6),
    diff_percent DECIMAL(15, 8),
    date DATE
)

USING DELTA
TBLPROPERTIES ('delta.enableChangeDataFeed' = 'true');

MERGE INTO gold.painel_macro.table_stocks as y

USING (
         
    SELECT asset,
        close as last_value,
        COALESCE((close - LAG(close) OVER(PARTITION BY asset ORDER BY date))/LAG(close) OVER(PARTITION BY asset ORDER BY date), 0)::DECIMAL(15, 8) AS diff_percent,
        date

    FROM silver.painel_macro.alphavantage

    WHERE is_current = true

    UNION ALL
 
    SELECT asset,
        close as last_value,
        COALESCE((close - LAG(close) OVER(PARTITION BY asset ORDER BY date))/LAG(close) OVER(PARTITION BY asset ORDER BY date), 0)::DECIMAL(15, 8) AS diff_percent,
        date

    FROM silver.painel_macro.brapi

    WHERE is_current = true

) as x

ON y.asset = x.asset AND y.date = x.date

WHEN MATCHED AND (
    y.last_value IS DISTINCT FROM x.last_value OR 
    y.diff_percent IS DISTINCT FROM x.diff_percent
    )

    THEN UPDATE SET 
        y.last_value = x.last_value,
        y.diff_percent = x.diff_percent

WHEN NOT MATCHED
    THEN INSERT (asset, last_value, diff_percent, date)
    VALUES (x.asset, x.last_value, x.diff_percent, x.date);