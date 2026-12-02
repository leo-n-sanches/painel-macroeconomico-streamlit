import delta
import sys
from pyspark.sql import functions as F

sys.path.insert(0, "../lib/")

import utils
import ingestors

class Ingestor():
    def __init__(self, spark, catalog, schema, tablename):
        self.spark = spark
        self.catalog = catalog
        self.schema = schema
        self.tablename = tablename


