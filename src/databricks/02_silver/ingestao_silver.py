# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# MAGIC %sql
# MAGIC SELECT * FROM bronze.painel_macro.bcb;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM bronze.painel_macro.ptax

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM bronze.painel_macro.brapi;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM bronze.painel_macro.alphavantage;

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT * FROM bronze.painel_macro.frankfurther;