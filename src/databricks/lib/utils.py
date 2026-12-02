from pyspark.sql import types
from pyspark.sql import functions as F
import json
import datetime

def table_exists(spark, catalog, schema, table):
    count = (spark.sql(f"SHOW TABLES FROM {catalog}.{schema}")
                  .filter(f"database = '{schema}' AND tablename = '{table}'")
                  .count())
    return count == 1


def normalize_dfs(dfs):
    df_bcb = dfs["bcb"]
    df_frank = dfs["frankfurther"]
    df_ptax = (dfs["ptax"]
            .select("asset", "extract_date", "processed_at", "op", F.explode("value").alias("item"))
            .select("asset", "extract_date", "processed_at", "op", "item.*")
            .withColumnRenamed("cotacaoCompra", "cotacao_compra")
            .withColumnRenamed("cotacaoVenda", "cotacao_venda")
            .withColumnRenamed("dataHoraCotacao", "data_hora_cotacao")
            .withColumnRenamed("paridadeCompra", "paridade_compra")
            .withColumnRenamed("paridadeVenda", "paridade_venda")
            .withColumnRenamed("tipoBoletim", "tipo_boletim")
            )
    
    df_brapi = (dfs["brapi"]
            .select("asset", "extract_date", "processed_at", "op", F.explode("results").alias("item"))
            .select("asset", "extract_date", "processed_at", "op", F.explode("item.data.historicalDataPrice").alias("preco"))
            .select("asset", "extract_date", "processed_at", "op", "preco.*")
            .withColumnRenamed("adjustedClose", "adjusted_close")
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

    df_alpha = (dfs["alphavantage"]
            .withColumn("ts_map", F.from_json(F.to_json("Time Series (Daily)"), alpha_map))
            .select("asset", "extract_date", "processed_at", "op", F.explode("ts_map").alias("date", "values"))
            .select("asset", "extract_date", "processed_at", "op", "date", "values.*")
            .withColumnRenamed("1. open", "open")
            .withColumnRenamed("2. high", "high")
            .withColumnRenamed("3. low", "low")
            .withColumnRenamed("4. close", "close")
            .withColumnRenamed("5. volume", "volume")
            )

    return df_ptax, df_brapi, df_alpha, df_bcb, df_frank


def read_apis(spark, apis: dict, base_path: str) -> dict:
        
    dfs = {}

    for api_name, assets_api in apis.items():
        routes = [f"{base_path}/{api_name}/{a}/*.json" for a in assets_api]
        
        dfs[api_name] = (spark.read
                              .format("json")
                              .option("multiLine", "true")
                              .load(routes)
                              .withColumn("clean_name", F.replace(F.col("_metadata.file_name"), F.lit(".json"), F.lit("")))
                              .withColumn("asset", F.split(F.col("clean_name"), "_")[0])
                              .withColumn("extract_date", F.split(F.col("clean_name"), "_")[1])
                              .withColumn("processed_at", F.date_format(F.current_timestamp(), "yyyyMMdd'T'HHmmss'Z'"))
                              .withColumn("op", F.lit("U"))
                              .drop("clean_name")
                              )
    return dfs