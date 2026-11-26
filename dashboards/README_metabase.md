# Metabase Dashboard — Olist E-Commerce (Capa Gold)

Dado que Metabase es una herramienta basada en interfaz gráfica (UI), los tableros no se definen nativamente como código en Git. Esta guía detalla la configuración del tablero ejecutivo conectado al Data Mart dimensional en PostgreSQL.

---

## 🚀 Pasos para Configurar el Tablero en Metabase

1. **Conectar la Base de Datos:**
   - Inicie sesión en Metabase (`http://localhost:3000`).
   - Añada la conexión a la base de datos PostgreSQL:
     - **Host:** `postgres`
     - **Puerto:** `5432`
     - **Base de datos:** `warehouse_db` (o el valor de `${POSTGRES_DB}`)
     - **Usuario:** `${POSTGRES_USER}`
     - **Contraseña:** `${POSTGRES_PASSWORD}`
   - *Importante:* Asegúrese de que Metabase tenga acceso al esquema `gold`.

2. **Crear las Preguntas SQL (Capa Gold):**
   - Vaya a `+ Nuevo` > `Pregunta SQL`.
   - Utilice las consultas optimizadas del archivo [`metabase_ventas_queries.sql`](./metabase_ventas_queries.sql). Todas las consultas consumen del modelo dimensional unificado `gold.fct_sales` generado por dbt.

3. **Configurar las Visualizaciones:**
   - **KPIs (Ingresos, Órdenes, Ticket Promedio):** Tipo de visualización **Número**.
   - **KPI Categoría Estrella:** Tipo de visualización **Texto / Número**.
   - **Evolución Mensual:** Tipo de visualización **Gráfico de Líneas** (Eje X: `mes`, Eje Y: `ingresos`).
   - **Top 10 Categorías:** Tipo de visualización **Gráfico de Barras Horizontales** (Eje X: `ingresos`, Eje Y: `categoria`, orden descendente).

4. **Armar el Dashboard Ejecutivo:**
   - Cree un nuevo Tablero (`Dashboard`) denominado *"Olist E-Commerce — Control Ejecutivo"*.
   - Añada las tarjetas en una grilla de dos niveles:
     - Fila superior: Las 4 tarjetas de KPIs.
     - Fila inferior: Los 2 gráficos (Evolución a la izquierda, Top 10 Categorías a la derecha).
   - Configure el refresco automático (auto-refresh) a 1 hora o 1 día según la frecuencia del pipeline de Airflow.
