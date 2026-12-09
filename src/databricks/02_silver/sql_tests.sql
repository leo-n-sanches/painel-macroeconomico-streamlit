-- Databricks notebook source
SELECT
        asset::STRING AS asset,
        to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") AS extract_date,
        to_timestamp(processed_at, "yyyyMMdd'T'HHmmss'Z'") AS processed_at,
        op::STRING AS op,
        adjusted_close::DECIMAL(10,4) as adjusted_close,
        close::DECIMAL(10,4) as close,
        to_timestamp(date)::DATE as date,
        high::DECIMAL(10,4) as high,
        low::DECIMAL(10,4) as low,
        open::DECIMAL(10,4) as open,
        volume::BIGINT as volume

FROM bronze.painel_macro.brapi

-- COMMAND ----------

SELECT
        asset::STRING AS asset,
        to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") AS extract_date,
        to_timestamp(processed_at, "yyyyMMdd'T'HHmmss'Z'") AS processed_at,
        op::STRING AS op,
        cotacao_compra::DECIMAL(10,4) as cotacao_compra,
        cotacao_venda::DECIMAL(10,4) as cotacao_venda,
        to_timestamp(date)::DATE as date,
        paridade_compra::DECIMAL(10,4) as paridade_compra,
        paridade_venda::DECIMAL(10,4) as paridade_venda,
        tipo_boletim::STRING as tipo_boletim

FROM bronze.painel_macro.ptax

-- COMMAND ----------

SELECT
        asset::STRING AS asset,
        to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") AS extract_date,
        to_timestamp(processed_at, "yyyyMMdd'T'HHmmss'Z'") AS processed_at,
        op::STRING AS op,
        to_date(date, "dd/MM/yyyy") as date,
        valor::DECIMAL(8,3) as valor

FROM bronze.painel_macro.bcb

-- COMMAND ----------

SELECT
        asset::STRING AS asset,
        to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") AS extract_date,
        to_timestamp(processed_at, "yyyyMMdd'T'HHmmss'Z'") AS processed_at,
        op::STRING AS op,
        date::DATE as date,
        open::DECIMAL(12,4) as open,
        high::DECIMAL(12,4) as high,
        low::DECIMAL(12,4) as low,
        close::DECIMAL(12,4) as close,
        volume::BIGINT as volume

 FROM bronze.painel_macro.alphavantage

-- COMMAND ----------

SELECT
        asset::STRING AS asset,
        to_timestamp(extract_date, "yyyyMMdd'T'HHmmss'Z'") AS extract_date,
        to_timestamp(processed_at, "yyyyMMdd'T'HHmmss'Z'") AS processed_at,
        op::STRING AS op,
        base::STRING AS base,
        date::DATE as date,
        quote::STRING AS quote,
        rate::DECIMAL(12,5) as rate


 FROM bronze.painel_macro.frankfurther

-- COMMAND ----------

SELECT * FROM silver.painel_macro.brapi