# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# DBTITLE 1,imports
import delta
import sys
from pyspark.sql import functions as F

sys.path.insert(0, "../lib/")

import utils
import ingestors

# COMMAND ----------

# DBTITLE 1,variables
schema = "painel_macro"
catalog = "bronze"

apis = {
    "alphavantage": ["aapl", "amzn", "googl", "msft", "nvda"],
    "bcb":          ["ipca", "selic"],
    "ptax":         ["dolar", "euro"],
    "brapi":        ["abev3", "btc", "embj3", "itub4", "petr4", "vale3"],
    "frankfurther": ["yuan"]
}

archives_full_load = "/Volumes/raw/painel_macro/full_load"
archives_cdc = "/Volumes/raw/painel_macro/cdc"

# file_name = f"{catalog}.{schema}.{asset}"


# COMMAND ----------

# MAGIC %skip
# MAGIC if not utils.table_exists(spark=spark, catalog=catalog, schema=schema, table=asset):
# MAGIC
# MAGIC     print("Criando a tebela...")
# MAGIC
# MAGIC     ingest_full_load = 
# MAGIC
# MAGIC     ingest_full_load.execute(archives_full_load)
# MAGIC     print("Tabela criada com sucesso!")
# MAGIC
# MAGIC else:
# MAGIC
# MAGIC     print("Tabela já existente")

# COMMAND ----------


dfs = utils.read_apis(spark, apis=apis, base_path=archives_cdc)


# COMMAND ----------

df_ptax, df_brapi, df_alpha, df_bcb, df_frank = utils.normalize_dfs(dfs=dfs)

display(df_alpha)