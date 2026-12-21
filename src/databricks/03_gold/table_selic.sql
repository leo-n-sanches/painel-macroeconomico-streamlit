CREATE TABLE IF NOT EXISTS gold.painel_macro.table_selic (
  asset STRING,
  date DATE,
  selic_annual DECIMAL(8, 4),
  selic_daily DECIMAL(15, 12)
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
    valor::DECIMAL(8, 4) AS selic_annual,
    (CASE 
        WHEN DAYOFWEEK(date) BETWEEN 2 AND 6 THEN POWER(1 + (valor/100), 1.0 / 261) - 1
        ELSE 0 
      END)::DECIMAL(15, 12) AS selic_daily
      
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