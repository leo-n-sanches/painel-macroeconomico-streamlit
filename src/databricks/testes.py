# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %sql
# MAGIC SHOW TABLES FROM bronze.painel_macro

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM bronze.painel_macro.brapi

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE TABLE IF NOT EXISTS bronze.painel_macro.bcb

# COMMAND ----------

# MAGIC %sql
# MAGIC DROP TABLE IF EXISTS bronze.painel_macro.brapi