# Modelo semántico `ValDoMino_SM`

Crea el modelo semántico desde el Lakehouse (**Nuevo modelo semántico** sobre `ValDoMino_LH`) e incluye todas las tablas. Luego define las relaciones y medidas siguientes. Es el modelo que alimentará el informe **Dashboard PyG** y que también puede añadirse como origen al Data Agent (el agente generará DAX en lugar de SQL).

## Relaciones (todas 1 → *, filtro en una dirección)

| Desde (1) | Hasta (*) | Columnas |
|---|---|---|
| dim_fecha | fact_ventas | fecha → fecha |
| dim_fecha | fact_movimientos_contables | fecha → fecha |
| dim_cliente | fact_ventas | cliente_id |
| dim_producto | fact_ventas | producto_id |
| dim_centro | fact_ventas | centro_id |
| dim_centro | fact_movimientos_contables | centro_id |
| dim_centro | fact_presupuesto | centro_id |
| dim_cuenta | fact_movimientos_contables | cuenta |

> `fact_presupuesto` está a nivel mes (`anio_mes`). Para relacionarla con `dim_fecha` crea en `dim_fecha` una tabla auxiliar de meses o usa la medida `Objetivo ventas` con `TREATAS` como se indica abajo.

Marca `dim_fecha` como **tabla de fechas** (columna `fecha`).

## Medidas

```dax
Ventas =
CALCULATE ( SUM ( fact_ventas[importe_venta] ), fact_ventas[estado] <> "Devuelto" )

Coste ventas =
CALCULATE ( SUM ( fact_ventas[coste_venta] ), fact_ventas[estado] <> "Devuelto" )

Margen bruto = [Ventas] - [Coste ventas]

Margen bruto % = DIVIDE ( [Margen bruto], [Ventas] )

Botellas vendidas =
CALCULATE ( SUM ( fact_ventas[cantidad] ), fact_ventas[estado] <> "Devuelto" )

Ticket medio = DIVIDE ( [Ventas], DISTINCTCOUNT ( fact_ventas[pedido_id] ) )

Descuento medio % = AVERAGE ( fact_ventas[descuento] )

Ventas año anterior =
CALCULATE ( [Ventas], SAMEPERIODLASTYEAR ( dim_fecha[fecha] ) )

Crecimiento ventas % = DIVIDE ( [Ventas] - [Ventas año anterior], [Ventas año anterior] )

Devoluciones =
CALCULATE ( SUM ( fact_ventas[importe_venta] ), fact_ventas[estado] = "Devuelto" )

-- Cuenta de resultados ------------------------------------------------

Resultado PyG = SUM ( fact_movimientos_contables[importe_pyg] )

Ingresos explotación =
CALCULATE ( [Resultado PyG], dim_cuenta[grupo] = "Ingresos" )

Aprovisionamientos =
CALCULATE ( [Resultado PyG], dim_cuenta[grupo] = "Aprovisionamientos" )

Gastos personal =
CALCULATE ( [Resultado PyG], dim_cuenta[grupo] = "Gastos de personal" )

Otros gastos explotación =
CALCULATE ( [Resultado PyG], dim_cuenta[grupo] = "Otros gastos de explotación" )

EBITDA =
CALCULATE (
    [Resultado PyG],
    NOT dim_cuenta[grupo] IN { "Amortizaciones", "Resultado financiero", "Impuestos" }
)

EBITDA % = DIVIDE ( [EBITDA], [Ingresos explotación] )

Amortizaciones =
CALCULATE ( [Resultado PyG], dim_cuenta[grupo] = "Amortizaciones" )

EBIT = [EBITDA] + [Amortizaciones]

Resultado financiero =
CALCULATE ( [Resultado PyG], dim_cuenta[grupo] = "Resultado financiero" )

Resultado antes de impuestos = [EBIT] + [Resultado financiero]

Impuesto beneficios =
CALCULATE ( [Resultado PyG], dim_cuenta[grupo] = "Impuestos" )

Resultado neto = [Resultado antes de impuestos] + [Impuesto beneficios]

Margen neto % = DIVIDE ( [Resultado neto], [Ingresos explotación] )

-- Presupuesto ---------------------------------------------------------

Objetivo ventas =
CALCULATE (
    SUM ( fact_presupuesto[objetivo_ventas] ),
    TREATAS ( VALUES ( dim_fecha[anio_mes] ), fact_presupuesto[anio_mes] )
)

Desviación vs objetivo = [Ventas] - [Objetivo ventas]

Desviación vs objetivo % = DIVIDE ( [Desviación vs objetivo], [Objetivo ventas] )
```

## Informe sugerido: «Dashboard PyG»

Cuatro páginas, como en la demo de la charla:

1. **Cuenta de PyG** – matriz `dim_cuenta[linea_pyg]` × `dim_fecha[anio]` con `Resultado PyG`, tarjetas de `Resultado neto`, `EBITDA %` y `Margen neto %`.
2. **Análisis de ventas** – `Ventas` por `anio_mes` (línea, 2024 vs 2025), por `tipo_vino` y `gama` (barras), mapa por `pais`/`provincia`, tabla top productos.
3. **Detalle movimientos contables** – tabla de `fact_movimientos_contables` con segmentadores de centro, cuenta y mes.
4. **Detalle movimientos de ventas** – tabla de `fact_ventas` con segmentadores de cliente, producto, canal y estado.
