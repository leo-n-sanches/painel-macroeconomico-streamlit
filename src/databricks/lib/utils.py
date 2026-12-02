from pyspark.sql import types
import json
import datetime

def table_exists(spark, catalog, database, table):
    count = (spark.sql(f"SHOW TABLES FROM {catalog}.{database}")
                  .filter(f"database = '{database}' AND tablename = '{table}'")
                  .count())
    return count == 1