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
# MAGIC SELECT * FROM bronze.painel_macro.brapi

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM silver.painel_macro.brapi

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