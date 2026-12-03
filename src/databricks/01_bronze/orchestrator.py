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
archives_cdc = "/Volumes/raw/painel_macro/cdc"

# id_field = dbutils.widgets.get("id_field")
# timestamp_field = dbutils.widgets.get("timestamp_field")

# file_name = f"{catalog}.{schema}.{asset}"


# COMMAND ----------

# MAGIC %skip
# MAGIC if not utils.table_exists(spark=spark, catalog=catalog, schema=schema, api=api):
# MAGIC
# MAGIC     print("Tabela não existente, criando a tabela...")
# MAGIC
# MAGIC     ingest_full_load = ingestors.Ingestor(spark=spark, 
# MAGIC                                           api=api,
# MAGIC                                           catalog=catalog, 
# MAGIC                                           schema=schema
# MAGIC                                           )
# MAGIC
# MAGIC     ingest_full_load.execute_load(base_path=archives_full_load,
# MAGIC                                   assets=apis[api]
# MAGIC                                   )
# MAGIC     print("Tabela criada com sucesso!")
# MAGIC
# MAGIC else:
# MAGIC
# MAGIC     print("Tabela já existente")

# COMMAND ----------

df_read = utils.read_apis(spark=spark, api=api, base_path=archives_cdc, assets=apis[api])
df_bronze = utils.normalize_df(df_read=df_read, api=api)

display(df_bronze)


# COMMAND ----------

df_bronze.createOrReplaceTempView("view_df_bronze")

if api == "ptax":
    partition_cols = "asset, date, tipo_boletim"

elif api in ["bcb", "brapi", "alphavantage", "frankfurther"]:
    partition_cols = "asset, date"
    
else:
    raise ValueError(f"Invalid API: {api}")

query = f'''
SELECT *
FROM view_df_bronze
QUALIFY row_number() OVER (PARTITION BY asset, date, tipo_boletim ORDER BY extract_date DESC) = 1
'''

df_cdc = spark.sql(query)

display(df_cdc)
