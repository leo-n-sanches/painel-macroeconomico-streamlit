-- Databricks notebook source
-- MAGIC %md
-- MAGIC # Moedas

-- COMMAND ----------

SELECT * from silver.painel_macro.ptax LIMIT 5

-- COMMAND ----------

SELECT "ptax"::STRING as api,
       asset,
       date,
       cotacao_venda

from silver.painel_macro.ptax

WHERE is_current = true

LIMIT 5

-- COMMAND ----------

SELECT * from silver.painel_macro.frankfurther LIMIT 5

-- COMMAND ----------

SELECT "frankfurther"::STRING as api,
       asset,
       date,
       rate

from silver.painel_macro.frankfurther

WHERE is_current = true

LIMIT 5

-- COMMAND ----------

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

-- COMMAND ----------

-- MAGIC %md
-- MAGIC # Taxas

-- COMMAND ----------

SELECT * from silver.painel_macro.bcb LIMIT 5

-- COMMAND ----------

SELECT "bcb"::STRING as api,
       asset,
       date,
       valor

from silver.painel_macro.bcb

WHERE is_current = true
AND asset = "selic"

-- COMMAND ----------

SELECT "bcb"::STRING as api,
       asset,
       date,
       valor

from silver.painel_macro.bcb

WHERE is_current = true
AND asset = "ipca"

-- COMMAND ----------

-- MAGIC %md
-- MAGIC # Ações e cripto

-- COMMAND ----------

SELECT * from silver.painel_macro.brapi 

where asset = "btc"
AND date >= "2026-12-01" 

LIMIT 5

-- COMMAND ----------

SELECT "brapi"::STRING as api,
       asset,
       date,
       close,
       open

from silver.painel_macro.brapi

WHERE is_current = true

-- LIMIT 5

-- COMMAND ----------

SELECT * from silver.painel_macro.alphavantage 

WHERE asset = "aapl"
AND date >= "2026-12-01"

LIMIT 5

-- COMMAND ----------

SELECT "alphavantage"::STRING as api,
       asset,
       date,
       open,
       close

from silver.painel_macro.alphavantage

WHERE is_current = true

-- LIMIT 5

-- COMMAND ----------

SELECT date,
       cotacao_venda

from silver.painel_macro.ptax

WHERE is_current = true
AND asset = "dolar"

LIMIT 5