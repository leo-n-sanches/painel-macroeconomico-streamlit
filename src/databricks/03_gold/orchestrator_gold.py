# Databricks notebook source
# /// script
# [tool.databricks.environment]
# environment_version = "6"
# ///
import os

tables = [i.replace(".sql", "") for i in os.listdir(".") if i.endswith(".sql")]

for table in tables:
    try:
        with open (f"{table}.sql", "r") as file_name:
            script_sql = file_name.read()

        comandos = [cmd.strip() for cmd in script_sql.split(";") if cmd.strip()]

        for cmd in comandos:
            spark.sql(cmd)
            
        print(f"Tabela {table} atualizada com sucesso.")

    except Exception as e:
        print(f"Falha ao processar a tabela '{table}', erro: {e}")
        raise
