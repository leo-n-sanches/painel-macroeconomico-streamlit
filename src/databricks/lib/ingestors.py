import delta
from pyspark.sql import functions as F
import utils

class Ingestor():
    def __init__(self, spark, api, catalog, schema, assets):
        self.spark = spark
        self.api = api
        self.catalog = catalog
        self.schema = schema
        self.assets = assets


    def read_jsons(self, base_path):
        return utils.read_apis(self.spark, self.api, base_path, self.assets)


    def normalize_dfs(self, df_read):
        return utils.normalize_df(df_read, self.api)


    def save_dfs(self, df_bronze):
        return utils.save_df(df_bronze, self.catalog, self.schema, self.api)


    def execute_bronze_full_load(self, base_path):
        df_read = self.read_jsons(base_path)
        df_bronze = self.normalize_dfs(df_read)
        return self.save_dfs(df_bronze)
    

class IngestorStream(Ingestor):
    def __init__(self, spark, api, catalog, schema, assets):
            super().__init__(spark, api, catalog, schema, assets)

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
                .withColumn("op", F.lit("U"))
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
    def __init__(self, spark, api, catalog, schema, assets):

        super().__init__(spark, api, catalog, schema, assets)
    
    def set_deltatable(self):
        tablename = f"{self.catalog}.{self.schema}.{self.api}"
        self.deltatable = delta.DeltaTable.forName(self.spark, tablename)

    def upsert(self, df_bronze):
        df_bronze.createOrReplaceTempView(f"view_{self.api}")

        if self.api == "ptax":
            partition_cols = "asset, date, tipo_boletim"

        elif self.api in ["bcb", "brapi", "alphavantage", "frankfurther"]:
            partition_cols = "asset, date"
            
        else:
            raise ValueError(f"Invalid API: {self.api}")

        query = f'''
        SELECT *
        FROM view_{self.api}
        QUALIFY row_number() OVER (PARTITION BY {partition_cols} ORDER BY extract_date DESC) = 1
        '''

        merge_conditions = {
            "ptax":         "x.asset = y.asset AND x.date = y.date AND x.tipo_boletim = y.tipo_boletim",
            "bcb":          "x.asset = y.asset AND x.date = y.date",
            "brapi":        "x.asset = y.asset AND x.date = y.date",
            "alphavantage": "x.asset = y.asset AND x.date = y.date",
            "frankfurther": "x.asset = y.asset AND x.date = y.date",
            }

        df_cdc = self.spark.sql(query)

        (self.deltatable
            .alias("x")
            .merge(df_cdc.alias("y"), merge_conditions[self.api])
            .whenMatchedDelete(condition=f"y.op = 'D'")
            .whenMatchedUpdateAll(condition=f"y.op = 'U' OR y.op = 'I'")
            .whenNotMatchedInsertAll(condition=f"y.op = 'I' OR y.op = 'U'")
            .execute()
            )
            
    def load(self, base_path):

        checkpoint_schema = f"/Volumes/raw/{self.schema}/checkpoints/{self.api}_schema/"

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
                    .withColumn("op", F.lit("U"))
                    .drop("clean_name")
                    )
        
        return df

    def save(self, df):
        checkpoint_path = f"/Volumes/raw/{self.schema}/checkpoints/{self.api}/"

        def process_batch(batch_df, batch_id):
            df_normalized = self.normalize_dfs(batch_df)
            self.upsert(df_bronze=df_normalized)

        stream = (df.writeStream
                    .option("checkpointLocation", checkpoint_path)
                    .foreachBatch(process_batch)
                    .trigger(availableNow=True)
                    .start()
                    )
        stream.awaitTermination()

    def execute(self, base_path):
        self.set_deltatable()
        df = self.load(base_path)
        return self.save(df)























