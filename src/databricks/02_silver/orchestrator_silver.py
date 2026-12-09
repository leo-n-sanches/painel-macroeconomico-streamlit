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
catalog = "silver"

api = dbutils.widgets.get("api")

apis = {
    "alphavantage": ["aapl", "amzn", "googl", "msft", "nvda"],
    "bcb":          ["ipca", "selic"],
    "ptax":         ["dolar", "euro"],
    "brapi":        ["abev3", "btc", "embj3", "itub4", "petr4", "vale3"],
    "frankfurther": ["yuan"]
}

# COMMAND ----------

if not utils.table_exists(spark, catalog, schema, api):

    print(f"Tabela {catalog}.{schema}.{api} não existente, criando a tabela...")

    query = utils.import_file(api)
    df_typed = spark.sql(query)

    (df_typed
            .write
            .format("delta")
            .mode("overwrite")
            .option("delta.enableChangeDataFeed", "true")
            .option("overwriteSchema", "true")
            .saveAsTable(f"{catalog}.{schema}.{api}")
            )
    print(f"Tabela {catalog}.{schema}.{api} criada!")

else:
    print(f"Tabela {catalog}.{schema}.{api} já existente!")

# COMMAND ----------

ingestor_silver_cdc = ingestors.IngestorCDC(spark=spark, 
                                        api=api,
                                        catalog=catalog, 
                                        schema=schema
                                        )

ingestor_silver_cdc.execute()