# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
catalogs = ["bronze", "silver", "gold"]
schema = "painel_macro"

for catalog in catalogs:
    try:
        tables = [row.tableName for row in spark.sql(f"SHOW TABLES FROM {catalog}.{schema}").collect()]
        
        for table in tables:
            full_table_name = f"{catalog}.{schema}.{table}"
            
            spark.sql(f"OPTIMIZE {full_table_name}")
            
            spark.sql(f"VACUUM {full_table_name} RETAIN 168 HOURS")
            
            print(f"Tabela: {full_table_name} limpa.")
            
    except Exception as e:
        print(f"Falha na limpeza de {catalog}.{schema}: {e}")
        raise
