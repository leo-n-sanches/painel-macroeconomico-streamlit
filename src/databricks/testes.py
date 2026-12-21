# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %sql
# MAGIC SHOW TABLES FROM bronze.painel_macro

# COMMAND ----------

# MAGIC %sql
# MAGIC SHOW TABLES FROM silver.painel_macro

# COMMAND ----------

# MAGIC %sql
# MAGIC SHOW TABLES FROM gold.painel_macro

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM bronze.painel_macro.brapi

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM silver.painel_macro.bcb
# MAGIC WHERE is_current IS TRUE

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM gold.painel_macro.table_ipca;
# MAGIC -- SELECT * FROM gold.painel_macro.table_exchanges;
# MAGIC -- SELECT * FROM gold.painel_macro.table_stocks WHERE asset = "btc" ORDER BY date DESC;
# MAGIC -- SELECT * FROM gold.painel_macro.table_selic;
# MAGIC -- SELECT * FROM gold.painel_macro.table_generals;

# COMMAND ----------

# MAGIC %sql
# MAGIC DROP TABLE IF EXISTS bronze.painel_macro.ptax;
# MAGIC DROP TABLE IF EXISTS bronze.painel_macro.bcb;
# MAGIC DROP TABLE IF EXISTS bronze.painel_macro.brapi;
# MAGIC DROP TABLE IF EXISTS bronze.painel_macro.alphavantage;
# MAGIC DROP TABLE IF EXISTS bronze.painel_macro.frankfurther

# COMMAND ----------

# MAGIC %sql
# MAGIC DROP TABLE IF EXISTS silver.painel_macro.ptax;
# MAGIC DROP TABLE IF EXISTS silver.painel_macro.bcb;
# MAGIC DROP TABLE IF EXISTS silver.painel_macro.brapi;
# MAGIC DROP TABLE IF EXISTS silver.painel_macro.alphavantage;
# MAGIC DROP TABLE IF EXISTS silver.painel_macro.frankfurther

# COMMAND ----------

# MAGIC %sql
# MAGIC DROP TABLE IF EXISTS gold.painel_macro.table_ipca;
# MAGIC DROP TABLE IF EXISTS gold.painel_macro.table_generals;
# MAGIC DROP TABLE IF EXISTS gold.painel_macro.table_exchanges;
# MAGIC DROP TABLE IF EXISTS gold.painel_macro.table_selic;
# MAGIC DROP TABLE IF EXISTS gold.painel_macro.table_stocks;
