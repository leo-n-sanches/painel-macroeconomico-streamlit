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

api = dbutils.widgets.get("api")

apis = {
    "alphavantage": ["aapl", "amzn", "googl", "msft", "nvda"],
    "bcb":          ["ipca", "selic"],
    "ptax":         ["dolar", "euro"],
    "brapi":        ["abev3", "btc", "embj3", "itub4", "petr4", "vale3"],
    "frankfurther": ["yuan"]
}

archives_full_load = "/Volumes/raw/painel_macro/full_load"
archives_cdc = f"/Volumes/raw/painel_macro/cdc/{api}/*/*.json"


# COMMAND ----------

if not utils.table_exists(spark=spark, catalog=catalog, schema=schema, api=api):

    print("Tabela não existente, criando a tabela...")

    ingest_full_load = ingestors.Ingestor(spark=spark, 
                                          api=api,
                                          catalog=catalog, 
                                          schema=schema,
                                          assets=apis[api]
                                          )

    ingest_full_load.execute_load(base_path=archives_full_load)
    
    print("Tabela criada com sucesso!")

else:

    print("Tabela já existente")

# COMMAND ----------

ingestor_cdc = ingestors.IngestorCDC(spark=spark, 
                                    api=api,
                                    catalog=catalog, 
                                    schema=schema,
                                    assets=apis[api]
                                    )

ingestor_cdc.execute(base_path=archives_cdc)