# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
import sys

sys.path.insert(0, "../lib/")

import utils
import ingestors

# COMMAND ----------

schema = "painel_macro"
catalog = "gold"

api = dbutils.widgets.get("api")

apis = {
    "alphavantage": ["aapl", "amzn", "googl", "msft", "nvda"],
    "bcb":          ["ipca", "selic"],
    "ptax":         ["dolar", "euro"],
    "brapi":        ["abev3", "btc", "embj3", "itub4", "petr4", "vale3"],
    "frankfurther": ["yuan"]
}

assets = apis[api]

# COMMAND ----------

# MAGIC %skip
# MAGIC if not utils.table_exists(spark=spark, catalog=catalog, schema=schema, api=api):
# MAGIC
# MAGIC     print(f"Tabela {catalog}.{schema}.{api} não existente, criando a tabela...")
# MAGIC
# MAGIC     # ingest_full_load = ingestors.Ingestor(spark=spark, 
# MAGIC     #                                       api=api,
# MAGIC     #                                       catalog=catalog, 
# MAGIC     #                                       schema=schema
# MAGIC     #                                       )
# MAGIC
# MAGIC     # ingest_full_load.execute_bronze_full_load(base_path=archives_full_load, assets=assets)
# MAGIC     
# MAGIC     print(f"Tabela {catalog}.{schema}.{api}")
# MAGIC
# MAGIC else:
# MAGIC
# MAGIC     print(f"Tabela {catalog}.{schema}.{api} já existente")

# COMMAND ----------

# MAGIC %skip
# MAGIC def load_gold(api):
# MAGIC     df = (spark
# MAGIC                 .readStream
# MAGIC                 .option("readChangeFeed", "true")
# MAGIC                 .table(f"silver.painel_macro.{api}")
# MAGIC                 .filter("is_current = true")
# MAGIC                 )
# MAGIC     return df
# MAGIC
# MAGIC teste = load_gold(api=api)
# MAGIC
# MAGIC display(teste)