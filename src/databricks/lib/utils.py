from pyspark.sql import types
from pyspark.sql import functions as F
import json
import datetime

def table_exists(spark, catalog: str, schema: str, api: str):
    count = (spark.sql(f"SHOW TABLES FROM {catalog}.{schema}")
                  .filter(f"database = '{schema}' AND tablename = '{api}'")
                  .count())
    return count == 1


def import_file(api):
    with open(f"{api}.sql", "r") as openfile:
        return openfile.read()


def read_apis(spark, api: str, base_path: str, assets: list):

    routes = [f"{base_path}/{api}/{asset}/*.json" for asset in assets]
    
    df_read = (spark.read
                    .format("json")
                    .option("multiLine", "true")
                    .load(routes)
                    .withColumn("clean_name", F.replace(F.col("_metadata.file_name"), F.lit(".json"), F.lit("")))
                    .withColumn("asset", F.split(F.col("clean_name"), "_")[0])
                    .withColumn("extract_date", F.split(F.col("clean_name"), "_")[1])
                    .withColumn("processed_at", F.date_format(F.current_timestamp(), "yyyyMMdd'T'HHmmss'Z'"))
                    .drop("clean_name")
                    )
    return df_read


def normalize_df(df_read, api: str):
    if api == "bcb":
        return df_read.withColumnRenamed("data", "date")
        
    elif api == "frankfurther":
        return df_read
        
    elif api == "ptax":
        ptax_cols = {
            "cotacaoCompra": "cotacao_compra",
            "cotacaoVenda": "cotacao_venda",
            "dataHoraCotacao": "date",
            "paridadeCompra": "paridade_compra",
            "paridadeVenda": "paridade_venda",
            "tipoBoletim": "tipo_boletim"
        }
        return (
            df_read.select("asset", "extract_date", "processed_at", F.explode("value").alias("item"))
              .select("asset", "extract_date", "processed_at", "item.*")
              .withColumnsRenamed(ptax_cols)
        )
        
    elif api == "brapi":

        df_btc = (
            df_read.filter(F.lower(F.col("asset")) == "btc")
            .select("asset", "extract_date", "processed_at", F.explode("coins").alias("item"))
            .select("asset", "extract_date", "processed_at", F.explode("item.historicalDataPrice").alias("preco"))
            .select("asset", "extract_date", "processed_at", "preco.*")
            .withColumnRenamed("adjustedClose", "adjusted_close")
        )

        assets = ["petr4", "itub4", "vale3", "abev3", "embj3"]
        df_assets = (
            df_read.filter(F.lower(F.col("asset")).isin(assets))
            .select("asset", "extract_date", "processed_at", F.explode("results").alias("item"))
            .select("asset", "extract_date", "processed_at", F.explode("item.data.historicalDataPrice").alias("preco"))
            .select("asset", "extract_date", "processed_at", "preco.*")
            .withColumnRenamed("adjustedClose", "adjusted_close")
        )

        return df_btc.unionByName(df_assets)
        
    elif api == "alphavantage":
        alpha_map = """
        MAP<STRING, STRUCT<
            `1. open`: STRING,
            `2. high`: STRING,
            `3. low`: STRING,
            `4. close`: STRING,
            `5. volume`: STRING
        >>
        """
        alpha_cols = {
            "1. open": "open",
            "2. high": "high",
            "3. low": "low",
            "4. close": "close",
            "5. volume": "volume"
        }
        return (
            df_read.withColumn("ts_map", F.from_json(F.to_json("Time Series (Daily)"), alpha_map))
              .select("asset", "extract_date", "processed_at", F.explode("ts_map").alias("date", "values"))
              .select("asset", "extract_date", "processed_at", "date", "values.*")
              .withColumnsRenamed(alpha_cols)
        )
        
    else:
        raise ValueError(f"API '{api}' não suportada na normalização.")


def save_df(df_bronze, catalog: str, schema: str, api: str):

    save = (df_bronze.write
                    .format("delta")
                    .mode("overwrite")
                    .option("delta.enableChangeDataFeed", "true")
                    .saveAsTable(f"{catalog}.{schema}.{api}")
                    )