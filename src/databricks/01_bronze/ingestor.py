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

api = "bcb"
asset = "dolar"

file_name = f"{catalog}.{schema}.{asset}"


# COMMAND ----------


# asset = [
#     aapl,
#     amzn,
#     googl,
#     msft,
#     nvda,
#     dolar,
#     euro,
#     ipca,
#     selic,
#     abev3,
#     btc,
#     embj3,
#     itub4,
#     petr4,
#     vale3,
#     yuan,
# ]

# api = [
#     alphavantage,
#     bcb,
#     brapi,
#     frankfurther,
# ]

# COMMAND ----------

utils.table_exists(spark=spark, catalog=catalog, database=schema, table=api)

# COMMAND ----------

df_bcb = spark.read.format("json").load(f"/Volumes/raw/painel_macro/full_load/{api}/{asset}/dolar_20261125T130843Z.json")

df_bcb = (df_bcb
    .withColumn("clean_name", F.replace(F.col("_metadata.file_name"), F.lit(".json"), F.lit("")))
    .withColumn("asset", F.split(F.col("clean_name"), "_")[0])
    .withColumn("extract_date", F.split(F.col("clean_name"), "_")[1])
    .withColumn("processed_at", F.date_format(F.current_timestamp(), "yyyyMMdd'T'HHmmss'Z'"))
    .drop("clean_name")
)

df_bcb = (df_bcb
          .select("asset", "extract_date", F.explode("value").alias("item"))
          .select("asset", "extract_date", "item.*")
          .withColumn("processed_at", F.date_format(F.current_timestamp(), "yyyyMMdd'T'HHmmss'Z'"))
          )

display(df_bcb)

# COMMAND ----------

# DBTITLE 1,bcb normalizer
df_bcb = spark.read.format("json").option("multiLine", "true").load(f"/Volumes/raw/painel_macro/full_load/{api}/{asset}/dolar_20261125T130843Z.json")

df_bcb = (df_bcb
    .withColumn("clean_name", F.replace(F.col("_metadata.file_name"), F.lit(".json"), F.lit("")))
    .withColumn("asset", F.split(F.col("clean_name"), "_")[0])
    .withColumn("extract_date", F.split(F.col("clean_name"), "_")[1])
    .withColumn("processed_at", F.date_format(F.current_timestamp(), "yyyyMMdd'T'HHmmss'Z'"))
    .drop("clean_name")
)

df_bcb = (df_bcb
          .select("asset", "extract_date", F.explode("value").alias("item"))
          .select("asset", "extract_date", "item.*")
          .withColumn("processed_at", F.date_format(F.current_timestamp(), "yyyyMMdd'T'HHmmss'Z'"))
          )

display(df_bcb)

# COMMAND ----------

# DBTITLE 1,bcb_ptax normalizer
df_bcb_ptax = spark.read.format("json").load(f"/Volumes/raw/painel_macro/full_load/{api}/ipca/ipca_20261125T130843Z.json")

df_bcb_ptax = (df_bcb_ptax
    .withColumn("clean_name", F.replace(F.col("_metadata.file_name"), F.lit(".json"), F.lit("")))
    .withColumn("asset", F.split(F.col("clean_name"), "_")[0])
    .withColumn("extract_date", F.split(F.col("clean_name"), "_")[1])
    .withColumn("processed_at", F.date_format(F.current_timestamp(), "yyyyMMdd'T'HHmmss'Z'"))
    .drop("clean_name")
)

display(df_bcb_ptax)

# COMMAND ----------

# DBTITLE 1,brapi normalizer
df_brapi = spark.read.format("json").load(f"/Volumes/raw/painel_macro/full_load/brapi/btc/btc_20261125T130843Z.json")

df_brapi = (df_brapi
    .withColumn("clean_name", F.replace(F.col("_metadata.file_name"), F.lit(".json"), F.lit("")))
    .withColumn("asset", F.split(F.col("clean_name"), "_")[0])
    .withColumn("extract_date", F.split(F.col("clean_name"), "_")[1])
    .drop("clean_name")
)

df_brapi = (df_brapi
            .select("asset", "extract_date", F.explode("results").alias("item"))
            .select("asset", "extract_date", F.explode("item.data.historicalDataPrice").alias("preco"))
            .select("asset", "extract_date", "preco.*")
            .withColumn("processed_at", F.date_format(F.current_timestamp(), "yyyyMMdd'T'HHmmss'Z'"))
            )

display(df_brapi)

# COMMAND ----------

# DBTITLE 1,frankfurther normalizer
df_frank = spark.read.format("json").load(f"/Volumes/raw/painel_macro/full_load/frankfurther/yuan/yuan_20261125T130843Z.json")

df_frank = (df_frank
    .withColumn("clean_name", F.replace(F.col("_metadata.file_name"), F.lit(".json"), F.lit("")))
    .withColumn("asset", F.split(F.col("clean_name"), "_")[0])
    .withColumn("extract_date", F.split(F.col("clean_name"), "_")[1])
    .drop("clean_name")
)

display(df_frank)

# COMMAND ----------

# DBTITLE 1,alphavantage normalizer
df_alpha = spark.read.format("json").option("multiLine", "true").load(f"/Volumes/raw/painel_macro/full_load/alphavantage/aapl/aapl_20261125T130843Z.json")

df_alpha = (df_alpha
    .withColumn("clean_name", F.replace(F.col("_metadata.file_name"), F.lit(".json"), F.lit("")))
    .withColumn("asset", F.split(F.col("clean_name"), "_")[0])
    .withColumn("extract_date", F.split(F.col("clean_name"), "_")[1])
    .drop("clean_name")
)

alpha_map = """
MAP<STRING, STRUCT<
    `1. open`: STRING,
    `2. high`: STRING,
    `3. low`: STRING,
    `4. close`: STRING,
    `5. volume`: STRING
>>
"""

df_alpha = (
    df_alpha
    .withColumn("ts_map", F.from_json(F.to_json("Time Series (Daily)"), alpha_map))
    .select("asset", "extract_date", F.explode("ts_map").alias("date", "values"))
    .select("asset", "extract_date", "date", "values.*")
    .withColumn("processed_at", F.date_format(F.current_timestamp(), "yyyyMMdd'T'HHmmss'Z'"))
)

display(df_alpha)

# COMMAND ----------

# DBTITLE 1,Rename colums
df_alpha = (
    df_alpha
    .withColumnRenamed("1. open", "open")
    .withColumnRenamed("2. high", "high")
    .withColumnRenamed("3. low", "low")
    .withColumnRenamed("4. close", "close")
    .withColumnRenamed("5. volume", "volume")
)

df_brapi = (
    df_brapi
    .withColumnRenamed("adjustedClose", "adjusted_close")
)

df_bcb = (
    df_bcb
    .withColumnRenamed("cotacaoCompra", "cotacao_compra")
    .withColumnRenamed("cotacaoVenda", "cotacao_venda")
    .withColumnRenamed("dataHoraCotacao", "data_hora_cotacao")
    .withColumnRenamed("paridadeCompra", "paridade_compra")
    .withColumnRenamed("paridadeVenda", "paridade_venda")
    .withColumnRenamed("tipoBoletim", "tipo_boletim")
)


# COMMAND ----------


archives_location = f"/Volumes/raw/painel_macro/full_load/{api}/{asset}/*.json"

def read_json(archives_location: str):

        df = (spark.read
                .format("json")
                .option("multiLine", "true")
                .load(archives_location)
                .withColumn("clean_name", F.replace(F.col("_metadata.file_name"), F.lit(".json"), F.lit("")))
                .withColumn("asset", F.split(F.col("clean_name"), "_")[0])
                .withColumn("extract_date", F.split(F.col("clean_name"), "_")[1])
                .withColumn("processed_at", F.date_format(F.current_timestamp(), "yyyyMMdd'T'HHmmss'Z'"))
                .drop("clean_name")
                )



df_bcb = (df_bcb
        .select("asset", "extract_date", F.explode("value").alias("item"))
        .select("asset", "extract_date", "item.*")
        .withColumn("processed_at", F.date_format(F.current_timestamp(), "yyyyMMdd'T'HHmmss'Z'"))
        )


