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


    def execute_load(self, base_path, assets):
        df_read = self.read_jsons(base_path, assets)
        df_bronze = self.normalize_dfs(df_read)
        self.save_dfs(df_bronze)


class IngestorCDC(Ingestor):
    def _init_(self, spark, api, catalog, schema):

        super().__init__(spark, api, catalog, schema)
    
    def set_deltatable(self):
        tablename = f"{self.catalog}.{self.schema}.{self.api}"
        self.deltatable = delta.DeltaTable.forName(self.spark, tablename)




































