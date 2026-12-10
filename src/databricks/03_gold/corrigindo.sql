-- Databricks notebook source
SELECT * from silver.painel_macro.alphavantage 

WHERE asset = "nvda"
AND date >= "2026-12-01"

-- LIMIT 5

-- COMMAND ----------

SELECT * from bronze.painel_macro.alphavantage 

WHERE asset = "nvda"
AND date = "2026-12-01"
-- LIMIT 5