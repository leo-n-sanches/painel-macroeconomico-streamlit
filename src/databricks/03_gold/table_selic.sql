CREATE TABLE IF NOT EXISTS gold.painel_macro.table_selic (
  asset STRING,
  date DATE,
  selic_annual DOUBLE,
  selic_daily DOUBLE
)
USING DELTA
TBLPROPERTIES (
  'delta.enableChangeDataFeed' = 'true'
);

MERGE INTO gold.painel_macro.table_selic AS y
USING (
  SELECT 
    asset,
    date::DATE AS date,
    valor::DOUBLE AS selic_annual,
    (CASE 
        WHEN DAYOFWEEK(date) BETWEEN 2 AND 6 THEN POWER(1 + valor, 1.0 / 262.0) - 1
        ELSE 0 
      END)::DOUBLE AS selic_daily
      
  FROM silver.painel_macro.bcb
  WHERE is_current = true
    AND asset = 'selic'
) AS x

ON y.asset = x.asset AND y.date = x.date

WHEN MATCHED AND (
  y.selic_annual IS DISTINCT FROM x.selic_annual OR
  y.selic_daily IS DISTINCT FROM x.selic_daily
) 
     THEN UPDATE SET
     y.selic_annual = x.selic_annual,
     y.selic_daily = x.selic_daily

WHEN NOT MATCHED THEN
  INSERT (asset, date, selic_annual, selic_daily)
  VALUES (x.asset, x.date, x.selic_annual, x.selic_daily);