import delta
from pyspark.sql import functions as F
import utils

class Ingestor():
    def __init__(self, spark, api, catalog, schema):
        self.spark = spark
        self.api = api
        self.catalog = catalog
        self.schema = schema


    def read_jsons(self, base_path, assets):
        return utils.read_apis(self.spark, self.api, base_path, assets)


    def normalize_dfs(self, df_read):
        return utils.normalize_df(df_read, self.api)


    def save_dfs(self, df_bronze):
        return utils.save_df(df_bronze, self.catalog, self.schema, self.api)


    def execute_bronze_full_load(self, base_path, assets):
        df_read = self.read_jsons(base_path, assets)
        df_bronze = self.normalize_dfs(df_read)
        return self.save_dfs(df_bronze)
    

class IngestorStream(Ingestor):
    def __init__(self, spark, api, catalog, schema):
            super().__init__(spark, api, catalog, schema)

    def load_stream(self, base_path):  

        checkpoint_schema = f"/Volumes/raw/{self.schema}/checkpoints/{self.api}_bronze_schema/"

        df = (self.spark
                .readStream
                .format("cloudFiles")
                .option("cloudFiles.format", "json")
                .option("cloudFiles.schemaLocation", checkpoint_schema)
                .option("cloudFiles.inferColumnTypes", "true")
                .option("multiLine", "true")
                .load(base_path)
                .withColumn("clean_name", F.replace(F.col("_metadata.file_name"), F.lit(".json"), F.lit("")))
                .withColumn("asset", F.split(F.col("clean_name"), "_")[0])
                .withColumn("extract_date", F.split(F.col("clean_name"), "_")[1])
                .withColumn("processed_at", F.date_format(F.current_timestamp(), "yyyyMMdd'T'HHmmss'Z'"))
                .drop("clean_name")
                )
        
        return df

    def save_stream(self, base_path, df):
        
        checkpoint_path = f"/Volumes/raw/{self.schema}/checkpoints/{self.api}_bronze/"

        tablename = f"{self.catalog}.{self.schema}.{self.api}"

        df_normalized = utils.normalize_df(df_read=df, api=self.api)

        stream = (
            df_normalized.writeStream
            .format("delta")
            .outputMode("append")
            .option("checkpointLocation", checkpoint_path)
            .option("mergeSchema", "true")
            .trigger(availableNow=True)
            .toTable(tablename)
        )
        stream.awaitTermination()

    def execute_bronze_stream(self, base_path):
            df = self.load_stream(base_path)
            return self.save_stream(base_path, df)


class IngestorCDC(Ingestor):
    def __init__(self, spark, api, catalog, schema):

        super().__init__(spark, api, catalog, schema)
    
    def set_deltatable(self):
        tablename = f"{self.catalog}.{self.schema}.{self.api}"
        self.deltatable = delta.DeltaTable.forName(self.spark, tablename)

    def scd2(self, batch_df, batch_id):
        if batch_df.isEmpty():
            return

        view_name = f"view_cdc_silver_{self.api}"
        batch_df.createOrReplaceTempView(view_name)

        query_tipagem = utils.import_file(self.api).replace(f"bronze.painel_macro.{self.api}", view_name)
        df_typed_dedup = self.spark.sql(query_tipagem)

        if self.api == "ptax":
            key_expr = "concat_ws('_', asset, date, tipo_boletim)"
            x_key_expr = "concat_ws('_', x.asset, x.date, x.tipo_boletim)"

        elif self.api in ["bcb", "brapi", "alphavantage", "frankfurther"]:
            key_expr = "concat_ws('_', asset, date)"
            x_key_expr = "concat_ws('_', x.asset, x.date)"

        else:
            raise ValueError(f"Invalid API: {self.api}")

        df_cdc = df_typed_dedup.withColumn("business_key", F.expr(key_expr))

        silver_atual = (
            self.deltatable.toDF()
            .filter("is_current = true")
            .select(F.expr(key_expr).alias("key_atual"), F.col("row_hash").alias("hash_atual"))
        )

        df_avaliado = df_cdc.join(
            silver_atual,
            df_cdc.business_key == silver_atual.key_atual,
            "left"
        )

        inserts = (
            df_avaliado
            .filter("key_atual IS NULL OR row_hash <> hash_atual")
            .drop("key_atual", "hash_atual")
            .withColumn("merge_key", F.lit(None))
        )

        updates = (
            df_avaliado
            .filter("key_atual IS NOT NULL AND row_hash <> hash_atual")
            .drop("key_atual", "hash_atual")
            .withColumn("merge_key", F.col("business_key"))
        )

        staged_updates = inserts.unionByName(updates)

        if staged_updates.isEmpty():
            return

        insert_values = {c: f"y.{c}" for c in df_typed_dedup.columns}

        (self.deltatable
            .alias("x")
            .merge(staged_updates.alias("y"), f"{x_key_expr} = y.merge_key AND x.is_current = true")
            .whenMatchedUpdate(set={"is_current": "false", "end_date": "y.extract_date"})
            .whenNotMatchedInsert(condition="y.merge_key IS NULL",values=insert_values)
            .execute()
        )
            
    def load(self):

        df = (self.spark
                    .readStream
                    .table(f"bronze.painel_macro.{self.api}")
                    )
        return df

    def save(self, df):
        checkpoint_path = f"/Volumes/raw/{self.schema}/checkpoints/{self.api}_silver/"

        stream = (df.writeStream
                    .option("checkpointLocation", checkpoint_path)
                    .foreachBatch(self.scd2)
                    .trigger(availableNow=True)
                    .start()
                    )
        stream.awaitTermination()

    def execute(self):
        self.set_deltatable()
        df = self.load()
        return self.save(df)


class IngestorGold(Ingestor):
    def __init__(self, spark, api, catalog, schema):

        super().__init__(spark, api, catalog, schema)

    def load_gold(self):
        df = (self.spark
                    .readStream
                    .option("readChangeFeed", "true")
                    .table(f"silver.painel_macro.{self.api}")
                    .filter("is_current = true")
                    )
        return df










