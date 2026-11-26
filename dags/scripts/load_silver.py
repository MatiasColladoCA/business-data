"""
DEPRECATED / SUPERSEDED:
Este script imperativo en Python con Pandas/dropna fue reemplazado por la capa de transformación
declarativa en dbt Core (models/silver/stg_orders.sql, stg_order_items.sql, etc.).
El DAG de Airflow ahora ejecuta dbt run --select silver directamente dentro de PostgreSQL.
"""
import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy import text as stext
from dotenv import load_dotenv

def main():
    print("AVISO: La transformación Silver ahora es ejecutada por dbt Core. Este script se conserva como referencia histórica.")
    
    load_dotenv(dotenv_path=".env")
    
    pg_user = os.getenv("POSTGRES_USER")
    pg_pass = os.getenv("POSTGRES_PASSWORD")
    pg_db = os.getenv("POSTGRES_DB", "warehouse_db")
    pg_host = os.getenv("POSTGRES_HOST", "postgres")
    pg_port = os.getenv("POSTGRES_PORT", "5432")

    if not pg_user or not pg_pass:
        raise ValueError("POSTGRES_USER and POSTGRES_PASSWORD environment variables must be set.")
    
    uri = f"postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}"
    engine = create_engine(uri)
    
    with engine.begin() as conn:
        conn.execute(stext("CREATE SCHEMA IF NOT EXISTS silver;"))

    # Tablas clave a limpiar y mover a Silver
    tables = [
        "olist_orders_dataset",
        "olist_order_items_dataset",
        "olist_products_dataset",
        "olist_customers_dataset"
    ]
    
    for table in tables:
        print(f"Limpiando {table}...")
        try:
            # Leer de bronze
            df = pd.read_sql_table(table, con=engine, schema="bronze")
            initial_count = len(df)
            
            # SIMULACIÓN DE LIMPIEZA SILVER:
            # 1. Eliminar filas con nulos (en un entorno real se haría por columna específica)
            df = df.dropna()
            final_count = len(df)
            
            # Escribir a silver con nombre simplificado
            silver_table_name = table.replace("olist_", "").replace("_dataset", "")
            
            df.to_sql(
                name=silver_table_name,
                con=engine,
                schema="silver",
                if_exists="replace",
                index=False
            )
            print(f"-> {table} limpia y movida a silver.{silver_table_name}. Filas: {initial_count} -> {final_count}")
            
        except Exception as e:
            print(f"-> Error procesando {table}: {e}")
            
    print("¡Transformación a SILVER finalizada!")

if __name__ == "__main__":
    main()
