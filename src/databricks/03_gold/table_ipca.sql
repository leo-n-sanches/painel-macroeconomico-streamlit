CREATE TABLE IF NOT EXISTS gold.painel_macro.table_ipca 
(
  asset STRING,
  value DECIMAL(8, 4),
  date DATE
)

USING DELTA
TBLPROPERTIES ('delta.enableChangeDataFeed' = 'true');

MERGE INTO gold.painel_macro.table_ipca AS y
USING 

(
SELECT asset, 
     valor as value, 
     date

FROM silver.painel_macro.bcb
WHERE is_current = true AND asset = 'ipca'
) AS x

ON y.asset = x.asset
AND y.date = x.date

WHEN MATCHED AND y.value IS DISTINCT FROM x.value THEN
  UPDATE SET y.value = x.value

WHEN NOT MATCHED THEN
  INSERT (asset, value, date) VALUES (x.asset, x.value, x.date);