import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

# Cargar variables de entorno (dentro del contenedor Streamlit no necesita el dotenv, pero por si acaso)
load_dotenv(dotenv_path=".env")

pg_user = os.getenv("POSTGRES_USER")
pg_pass = os.getenv("POSTGRES_PASSWORD")
pg_db = os.getenv("POSTGRES_DB", "warehouse_db")
pg_host = os.getenv("POSTGRES_HOST", "postgres") # En docker compose
pg_port = os.getenv("POSTGRES_PORT", "5432")

if not pg_user or not pg_pass:
    st.error("Credenciales de base de datos no configuradas. Defina POSTGRES_USER y POSTGRES_PASSWORD en el archivo .env o en el entorno.")
    st.stop()

@st.cache_resource
def init_connection():
    return create_engine(f"postgresql://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}")

engine = init_connection()

st.title("📦 Olist E-Commerce — Tablero de Dirección (S1 2018)")

# Verificamos si hay datos
try:
    with engine.connect() as con:
        # 1. Obtener base de datos unificada para KPIs desde la capa Gold
        df_kpis = pd.read_sql("""
            SELECT 
                order_id,
                order_status,
                price
            FROM gold.fct_sales
            WHERE order_status = 'delivered'
        """, con)
        
        if df_kpis.empty:
            st.warning("No hay datos en el esquema Gold aún. Ejecute el pipeline de Airflow o 'dbt run'.")
            st.stop()
            
        ingresos_totales = df_kpis['price'].sum()
        ordenes_totales = df_kpis['order_id'].nunique()
        ticket_promedio = ingresos_totales / ordenes_totales if ordenes_totales > 0 else 0

        # Encontrar la top categoría desde Gold
        top_cat_df = pd.read_sql("""
            SELECT 
                COALESCE(product_category_name, 'Unknown') as categoria,
                SUM(price) as ingresos
            FROM gold.fct_sales
            WHERE order_status = 'delivered'
            GROUP BY 1
            ORDER BY 2 DESC
            LIMIT 1
        """, con)
        top_categoria = top_cat_df.iloc[0]['categoria'] if not top_cat_df.empty else "N/A"

        # Pintar KPIs
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Ingresos (S1 2018)", f"R$ {ingresos_totales:,.0f}")
        col2.metric("Órdenes Entregadas", f"{ordenes_totales:,}")
        col3.metric("Ticket Promedio", f"R$ {ticket_promedio:,.0f}")
        col4.metric("Categoría Estrella", top_categoria.replace('_', ' ').title())

        # Gráficos
        st.subheader("📈 Evolución Mensual de Ingresos")
        df_evolucion = pd.read_sql("""
            SELECT 
                TO_CHAR(order_purchase_timestamp, 'YYYY-MM') as mes,
                SUM(price) as ingresos
            FROM gold.fct_sales
            WHERE order_status = 'delivered'
            GROUP BY 1
            ORDER BY 1
        """, con)
        
        fig = px.line(df_evolucion, x="mes", y="ingresos", title="Ingresos por Mes", markers=True)
        st.plotly_chart(fig)

        st.subheader("🏆 Top 10 Categorías por Ingreso")
        df_top10 = pd.read_sql("""
            SELECT 
                COALESCE(product_category_name, 'Unknown') as categoria,
                SUM(price) as ingresos
            FROM gold.fct_sales
            WHERE order_status = 'delivered'
            GROUP BY 1
            ORDER BY 2 DESC
            LIMIT 10
        """, con)
        
        fig2 = px.bar(df_top10, x="ingresos", y="categoria", orientation="h", title="Ingresos por Categoría")
        fig2.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig2)

except Exception as e:
    st.error(f"Error conectando a la base de datos o leyendo esquema Gold: {e}")
