import os
import polars as pl
from sqlalchemy import create_engine
from dotenv import load_dotenv

def main():
    print("Iniciando ingesta a capa BRONZE...")
    
    # Cargar variables de entorno
    # Buscamos el .env dos niveles arriba si estamos en dags/scripts, o en la raíz
    load_dotenv(dotenv_path=".env")
    
    pg_user = os.getenv("POSTGRES_USER")
    pg_pass = os.getenv("POSTGRES_PASSWORD")
    pg_db = os.getenv("POSTGRES_DB", "warehouse_db")
    pg_host = os.getenv("POSTGRES_HOST", "postgres")
    pg_port = os.getenv("POSTGRES_PORT", "5432")
    
    if not pg_user or not pg_pass:
        raise ValueError("POSTGRES_USER y POSTGRES_PASSWORD deben estar configurados en el entorno.")
    
    uri = f"postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}"
    engine = create_engine(uri)
    
    # Crear esquema si no existe
    with engine.begin() as conn:
        conn.execute(stext("CREATE SCHEMA IF NOT EXISTS bronze;"))

    raw_dir = "data/raw_olist"
    
    for file_name in os.listdir(raw_dir):
        if file_name.endswith('.csv'):
            table_name = file_name.replace('.csv', '')
            file_path = os.path.join(raw_dir, file_name)
            
            print(f"Cargando {file_name} a bronze.{table_name}...")
            
            # Usamos read_csv de Polars (con infer_schema_length alto para evitar errores de tipo)
            df = pl.read_csv(file_path, infer_schema_length=10000, null_values=["", "NA", "null", "NaN"])
            
            # Polars puede escribir directamente a Postgres a través de ADBC, SQLAlchemy o Pandas
            # Para máxima compatibilidad con el engine de SQLAlchemy, convertimos a PyArrow o usamos write_database
            try:
                # Convertimos a Pandas para escribir usando SQLAlchemy nativo
                df_pd = df.to_pandas()
                df_pd.to_sql(
                    name=table_name,
                    con=engine,
                    schema="bronze",
                    if_exists="replace",
                    index=False
                )
                print(f"-> Éxito. {len(df_pd)} filas insertadas.")
            except Exception as e:
                print(f"-> Error cargando {table_name}: {e}")
                
    print("¡Ingesta a BRONZE finalizada!")

if __name__ == "__main__":
    # Necesitamos stext para las queries crudas en sqlalchemy 2.0
    from sqlalchemy import text as stext
    main()
