# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
tables = spark.sql("SHOW TABLES FROM gold.painel_macro").toPandas()["tableName"].tolist()

for table in tables:

    try:
        save_path = f"/Volumes/outputs/painel_macro/outputs/{table}"
        dbutils.fs.rm(save_path, recurse=True)

        query = f'''
        SELECT * FROM gold.painel_macro.{table}
        '''

        df = spark.sql(query)

        df.coalesce(1).write.mode("overwrite").format("parquet").save(save_path)

        print(f"Tabela: {table} salva no s3 com sucesso!")
    
    except Exception as e:
        print(f"Erro ao salvar tabela: {table} - {e}")
        raise
