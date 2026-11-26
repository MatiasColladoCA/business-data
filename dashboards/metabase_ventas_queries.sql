-- ===================================================================
-- METABASE DASHBOARD QUERIES (CONSUMPTION LAYER: GOLD SCHEMA)
-- Olist E-Commerce — Tablero de Dirección (S1 2018)
-- Todas las consultas leen del modelo dimensional gold.fct_sales generado por dbt
-- ===================================================================

-- 1. KPI: Ingresos Totales
SELECT 
    SUM(price) AS ingresos_totales
FROM gold.fct_sales
WHERE order_status = 'delivered';

-- 2. KPI: Órdenes Entregadas
SELECT 
    COUNT(DISTINCT order_id) AS ordenes_entregadas
FROM gold.fct_sales
WHERE order_status = 'delivered';

-- 3. KPI: Ticket Promedio
SELECT 
    SUM(price) / NULLIF(COUNT(DISTINCT order_id), 0) AS ticket_promedio
FROM gold.fct_sales
WHERE order_status = 'delivered';

-- 4. KPI: Categoría Estrella
SELECT 
    COALESCE(product_category_name, 'Unknown') AS categoria_estrella
FROM gold.fct_sales
WHERE order_status = 'delivered'
GROUP BY 1
ORDER BY SUM(price) DESC
LIMIT 1;

-- 5. Gráfico: Evolución Mensual de Ingresos (Líneas: X=mes, Y=ingresos)
SELECT 
    TO_CHAR(order_purchase_timestamp, 'YYYY-MM') AS mes,
    SUM(price) AS ingresos
FROM gold.fct_sales
WHERE order_status = 'delivered'
GROUP BY 1
ORDER BY 1;

-- 6. Gráfico: Top 10 Categorías por Ingreso (Barras Horizontales: X=ingresos, Y=categoria)
SELECT 
    COALESCE(product_category_name, 'Unknown') AS categoria,
    SUM(price) AS ingresos
FROM gold.fct_sales
WHERE order_status = 'delivered'
GROUP BY 1
ORDER BY 2 DESC
LIMIT 10;
