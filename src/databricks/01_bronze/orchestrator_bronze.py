# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
# DBTITLE 1,imports
import sys

sys.path.insert(0, "../lib/")

import utils
import ingestors

# COMMAND ----------

# DBTITLE 1,variables
schema = "painel_macro"
catalog = "bronze"

api = dbutils.widgets.get("api")

apis = {
    "alphavantage": ["aapl", "amzn", "googl", "msft", "nvda"],
    "bcb":          ["ipca", "selic"],
    "ptax":         ["dolar", "euro"],
    "brapi":        ["abev3", "btc", "embj3", "itub4", "petr4", "vale3"],
    "frankfurther": ["yuan"]
}

assets = apis[api]
archives_full_load = "/Volumes/raw/painel_macro/full_load"
archives_cdc = f"/Volumes/raw/painel_macro/cdc/{api}/"


# COMMAND ----------

if not utils.table_exists(spark=spark, catalog=catalog, schema=schema, api=api):

    print(f"Tabela {catalog}.{schema}.{api} não existente, criando a tabela...")

    ingest_full_load = ingestors.Ingestor(spark=spark, 
                                          api=api,
                                          catalog=catalog, 
                                          schema=schema
                                          )

    ingest_full_load.execute_bronze_full_load(base_path=archives_full_load, assets=assets)
    
    print(f"Tabela {catalog}.{schema}.{api}")

else:

    print(f"Tabela {catalog}.{schema}.{api} já existente")

# COMMAND ----------

ingestor_stream = ingestors.IngestorStream(spark=spark, 
                                           api=api,
                                           catalog=catalog, 
                                           schema=schema
                                           )

ingestor_stream.execute_bronze_stream(base_path=archives_cdc)