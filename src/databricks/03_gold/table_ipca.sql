CREATE TABLE IF NOT EXISTS gold.painel_macro.table_ipca 
(
  asset STRING,
  valor DOUBLE,
  date DATE
)

USING DELTA
TBLPROPERTIES ('delta.enableChangeDataFeed' = 'true');

MERGE INTO gold.painel_macro.table_ipca AS y
USING 

(
SELECT asset, 
     valor, 
     date

FROM silver.painel_macro.bcb
WHERE is_current = true AND asset = 'ipca'
) AS x

ON y.asset = x.asset
AND y.date = x.date

WHEN MATCHED AND y.valor IS DISTINCT FROM x.valor THEN
  UPDATE SET y.valor = x.valor

WHEN NOT MATCHED THEN
  INSERT (asset, valor, date) VALUES (x.asset, x.valor, x.date);