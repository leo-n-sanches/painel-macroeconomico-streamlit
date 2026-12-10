-- Databricks notebook source
-- MAGIC %md
-- MAGIC # Moedas

-- COMMAND ----------

SELECT * from silver.painel_macro.ptax LIMIT 5

-- COMMAND ----------

SELECT asset,
       date,
       cotacao_compra,
       cotacao_venda

from silver.painel_macro.ptax

WHERE is_current = true
AND asset = "euro"

LIMIT 5

-- COMMAND ----------

SELECT * from silver.painel_macro.frankfurther LIMIT 5

-- COMMAND ----------

SELECT asset,
       date,
       rate

from silver.painel_macro.frankfurther

WHERE is_current = true

LIMIT 5

-- COMMAND ----------

-- MAGIC %md
-- MAGIC # Taxas

-- COMMAND ----------

SELECT * from silver.painel_macro.bcb LIMIT 5

-- COMMAND ----------

SELECT asset,
       date,
       valor

from silver.painel_macro.bcb

WHERE is_current = true

LIMIT 5

-- COMMAND ----------

-- MAGIC %md
-- MAGIC # Ações e cripto

-- COMMAND ----------

SELECT * from silver.painel_macro.brapi 

where asset = "btc"
AND date >= "2026-12-01" 

LIMIT 20

-- COMMAND ----------

SELECT asset,
       date

from silver.painel_macro.brapi

WHERE is_current = true

LIMIT 5

-- COMMAND ----------

SELECT * from silver.painel_macro.alphavantage 

WHERE asset = "aapl"
AND date >= "2026-12-01"

-- LIMIT 5

-- COMMAND ----------

SELECT asset,
       date

from silver.painel_macro.alphavantage

WHERE is_current = true

LIMIT 5