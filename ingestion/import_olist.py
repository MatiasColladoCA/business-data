import os
import pandas as pd
import kagglehub
from sqlalchemy import create_engine
from dotenv import load_dotenv

def main():
    print("Iniciando la descarga del dataset de Olist...")
    # Descargar el dataset
    path = kagglehub.dataset_download("olistbr/brazilian-ecommerce")
    print(f"Dataset descargado en: {path}")

    # Cargar variables de entorno para Postgres
    load_dotenv(dotenv_path="../.env")
    
    # Algunas variables por defecto si no se corre desde la raíz
    pg_user = os.getenv("POSTGRES_USER")
    pg_pass = os.getenv("POSTGRES_PASSWORD")
    pg_db = os.getenv("POSTGRES_DB", "warehouse_db")
    # Inside Docker Compose, host is 'postgres'; override via POSTGRES_HOST for local runs.
    pg_host = os.getenv("POSTGRES_HOST", "postgres")
    pg_port = os.getenv("POSTGRES_PORT", "5432")

    if not pg_user or not pg_pass:
        raise ValueError("POSTGRES_USER and POSTGRES_PASSWORD environment variables must be set.")

    engine = create_engine(f"postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}")

    print("Cargando y filtrando CSVs (Primer Semestre 2018)...")
    
    # 1. Orders
    orders_path = os.path.join(path, "olist_orders_dataset.csv")
    df_orders = pd.read_csv(orders_path, parse_dates=["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date", "order_delivered_customer_date", "order_estimated_delivery_date"])
    
    # Filtrar 1er semestre 2018
    start_date = pd.to_datetime("2018-01-01")
    end_date = pd.to_datetime("2018-06-30 23:59:59")
    mask = (df_orders['order_purchase_timestamp'] >= start_date) & (df_orders['order_purchase_timestamp'] <= end_date)
    df_orders_filtered = df_orders.loc[mask].copy()
    
    print(f"Órdenes filtradas: {len(df_orders_filtered)} (de {len(df_orders)} originales)")

    # 2. Order Items
    items_path = os.path.join(path, "olist_order_items_dataset.csv")
    df_items = pd.read_csv(items_path, parse_dates=["shipping_limit_date"])
    
    # Filtrar solo los items de las órdenes seleccionadas
    df_items_filtered = df_items[df_items['order_id'].isin(df_orders_filtered['order_id'])].copy()
    print(f"Items filtrados: {len(df_items_filtered)} (de {len(df_items)} originales)")

    # 3. Products
    products_path = os.path.join(path, "olist_products_dataset.csv")
    df_products = pd.read_csv(products_path)

    # 4. Translations (para tener nombres de categorías en inglés y no portugués)
    translation_path = os.path.join(path, "product_category_name_translation.csv")
    df_translations = pd.read_csv(translation_path)
    
    # Unir productos con traducciones
    df_products = df_products.merge(df_translations, on='product_category_name', how='left')

    # Guardar en PostgreSQL
    print("Guardando datos en PostgreSQL...")
    df_orders_filtered.to_sql('orders', con=engine, if_exists='replace', index=False)
    print("- Tabla 'orders' guardada.")
    
    df_items_filtered.to_sql('order_items', con=engine, if_exists='replace', index=False)
    print("- Tabla 'order_items' guardada.")
    
    df_products.to_sql('products', con=engine, if_exists='replace', index=False)
    print("- Tabla 'products' guardada.")

    print("¡Proceso de ingesta finalizado con éxito!")

if __name__ == "__main__":
    main()
