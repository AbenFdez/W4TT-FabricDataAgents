-- Consultas de ejemplo (pares pregunta / SQL) para el Fabric Data Agent.
-- Añádelas en "Consultas de ejemplo" del origen ValDoMino_LH.
-- Las preguntas están en inglés porque es lo recomendado; el agente responde en español igualmente.

-- Q: What were the total sales and gross margin by year?
SELECT YEAR(fecha) AS anio,
       ROUND(SUM(importe_venta), 0) AS ventas,
       ROUND(SUM(margen_bruto), 0)  AS margen_bruto,
       ROUND(SUM(margen_bruto) * 100.0 / SUM(importe_venta), 1) AS margen_pct
FROM fact_ventas
WHERE estado <> 'Devuelto'
GROUP BY YEAR(fecha)
ORDER BY anio;

-- Q: Which are the top 10 products by revenue in 2025?
SELECT TOP 10 p.producto, p.gama, p.tipo_vino,
       ROUND(SUM(v.importe_venta), 0) AS ventas,
       SUM(v.cantidad) AS unidades
FROM fact_ventas v
JOIN dim_producto p ON v.producto_id = p.producto_id
WHERE YEAR(v.fecha) = 2025 AND v.estado <> 'Devuelto'
GROUP BY p.producto, p.gama, p.tipo_vino
ORDER BY ventas DESC;

-- Q: Monthly sales in 2025 by type of wine
SELECT f.anio_mes, p.tipo_vino, ROUND(SUM(v.importe_venta), 0) AS ventas
FROM fact_ventas v
JOIN dim_producto p ON v.producto_id = p.producto_id
JOIN dim_fecha f ON v.fecha = f.fecha
WHERE f.anio = 2025 AND v.estado <> 'Devuelto'
GROUP BY f.anio_mes, p.tipo_vino
ORDER BY f.anio_mes, p.tipo_vino;

-- Q: Sales by customer segment and channel in 2025
SELECT c.segmento, v.canal,
       ROUND(SUM(v.importe_venta), 0) AS ventas,
       ROUND(AVG(v.descuento) * 100, 1) AS descuento_medio_pct
FROM fact_ventas v
JOIN dim_cliente c ON v.cliente_id = c.cliente_id
WHERE YEAR(v.fecha) = 2025 AND v.estado <> 'Devuelto'
GROUP BY c.segmento, v.canal
ORDER BY ventas DESC;

-- Q: Export sales by country
SELECT c.pais, ROUND(SUM(v.importe_venta), 0) AS ventas, COUNT(DISTINCT v.cliente_id) AS clientes
FROM fact_ventas v
JOIN dim_cliente c ON v.cliente_id = c.cliente_id
WHERE c.segmento = 'Exportación' AND v.estado <> 'Devuelto'
GROUP BY c.pais
ORDER BY ventas DESC;

-- Q: Profit and loss statement for 2025 by P&L line
SELECT c.linea_pyg, ROUND(SUM(m.importe_pyg), 0) AS importe
FROM fact_movimientos_contables m
JOIN dim_cuenta c ON m.cuenta = c.cuenta
WHERE YEAR(m.fecha) = 2025
GROUP BY c.linea_pyg
ORDER BY c.linea_pyg;

-- Q: What was the net result and EBITDA per year?
SELECT YEAR(m.fecha) AS anio,
       ROUND(SUM(m.importe_pyg), 0) AS resultado_neto,
       ROUND(SUM(CASE WHEN c.grupo NOT IN ('Amortizaciones', 'Resultado financiero', 'Impuestos')
                      THEN m.importe_pyg ELSE 0 END), 0) AS ebitda
FROM fact_movimientos_contables m
JOIN dim_cuenta c ON m.cuenta = c.cuenta
GROUP BY YEAR(m.fecha)
ORDER BY anio;

-- Q: Personnel cost by winery (centro) in 2025
SELECT ce.centro, ROUND(-SUM(m.importe_pyg), 0) AS gasto_personal
FROM fact_movimientos_contables m
JOIN dim_cuenta c ON m.cuenta = c.cuenta
JOIN dim_centro ce ON m.centro_id = ce.centro_id
WHERE YEAR(m.fecha) = 2025 AND c.grupo = 'Gastos de personal'
GROUP BY ce.centro
ORDER BY gasto_personal DESC;

-- Q: Which centres beat their sales target in 2025 and by how much?
SELECT ce.centro,
       ROUND(SUM(r.ventas), 0) AS ventas_reales,
       ROUND(SUM(b.objetivo_ventas), 0) AS objetivo,
       ROUND((SUM(r.ventas) - SUM(b.objetivo_ventas)) * 100.0 / SUM(b.objetivo_ventas), 1) AS desviacion_pct
FROM fact_presupuesto b
JOIN dim_centro ce ON b.centro_id = ce.centro_id
LEFT JOIN (
    SELECT FORMAT(fecha, 'yyyy-MM') AS anio_mes, centro_id, SUM(importe_venta) AS ventas
    FROM fact_ventas WHERE estado <> 'Devuelto'
    GROUP BY FORMAT(fecha, 'yyyy-MM'), centro_id
) r ON r.anio_mes = b.anio_mes AND r.centro_id = b.centro_id
WHERE b.anio_mes LIKE '2025-%'
GROUP BY ce.centro
ORDER BY desviacion_pct DESC;

-- Q: How much did sales grow in 2025 compared with 2024?
WITH v AS (
    SELECT YEAR(fecha) AS anio, SUM(importe_venta) AS ventas
    FROM fact_ventas WHERE estado <> 'Devuelto'
    GROUP BY YEAR(fecha)
)
SELECT ROUND(MAX(CASE WHEN anio = 2025 THEN ventas END), 0) AS ventas_2025,
       ROUND(MAX(CASE WHEN anio = 2024 THEN ventas END), 0) AS ventas_2024,
       ROUND((MAX(CASE WHEN anio = 2025 THEN ventas END) / MAX(CASE WHEN anio = 2024 THEN ventas END) - 1) * 100, 1) AS crecimiento_pct
FROM v;

-- Q: Average price and margin by vintage (anada) for Albariño wines
SELECT v.anada, ROUND(AVG(v.precio_unitario), 2) AS precio_medio,
       ROUND(SUM(v.margen_bruto) * 100.0 / SUM(v.importe_venta), 1) AS margen_pct,
       SUM(v.cantidad) AS botellas
FROM fact_ventas v
JOIN dim_producto p ON v.producto_id = p.producto_id
WHERE p.variedad = 'Albariño' AND v.estado <> 'Devuelto'
GROUP BY v.anada
ORDER BY v.anada;
