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

archives_cdc = f"/Volumes/raw/painel_macro/cdc/{api}/*/*.json"


# COMMAND ----------

# DBTITLE 1,Tipagem


# COMMAND ----------

ingestor_cdc = ingestors.IngestorCDC(spark=spark, 
                                    api=api,
                                    catalog=catalog, 
                                    schema=schema,
                                    assets=apis[api]
                                    )

ingestor_cdc.execute(base_path=archives_cdc)