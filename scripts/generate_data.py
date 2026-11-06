"""
Genera los datos sintéticos de Bodegas Val do Miño (empresa ficticia).

Uso:  python scripts/generate_data.py            -> escribe los CSV en ./data
      python scripts/generate_data.py --rows 20000

Todo es determinista (semilla fija) para que cualquiera pueda regenerar
exactamente el mismo dataset.
"""
import argparse
import csv
import os
import random
from datetime import date, timedelta

SEED = 2026
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ----------------------------------------------------------------------------
# Dimensiones
# ----------------------------------------------------------------------------
CENTROS = [
    # id, nombre, tipo, provincia, comunidad
    (1, "Bodega Cambados", "Bodega", "Pontevedra", "Galicia"),
    (2, "Bodega Ribadavia", "Bodega", "Ourense", "Galicia"),
    (3, "Bodega Monforte", "Bodega", "Lugo", "Galicia"),
    (4, "Almacén logístico Vigo", "Almacén", "Pontevedra", "Galicia"),
    (5, "Tienda y enoturismo Cambados", "Tienda", "Pontevedra", "Galicia"),
    (6, "Delegación Madrid", "Delegación", "Madrid", "Madrid"),
]

PRODUCTOS = [
    # id, nombre, gama, DO, variedad, tipo, formato, coste_unitario, precio_lista (por unidad de venta)
    (101, "Val do Miño Albariño", "Clásicos", "Rías Baixas", "Albariño", "Blanco", "Botella 75 cl", 3.40, 8.90),
    (102, "Val do Miño Albariño Magnum", "Clásicos", "Rías Baixas", "Albariño", "Blanco", "Magnum 150 cl", 7.60, 21.00),
    (103, "Pazo das Ondas Albariño sobre lías", "Premium", "Rías Baixas", "Albariño", "Blanco", "Botella 75 cl", 5.90, 15.50),
    (104, "Val do Miño Godello", "Clásicos", "Valdeorras", "Godello", "Blanco", "Botella 75 cl", 3.10, 8.20),
    (105, "Treixadura de Ribadavia", "Clásicos", "Ribeiro", "Treixadura", "Blanco", "Botella 75 cl", 2.80, 7.40),
    (106, "Ribeiro Tradición", "Básicos", "Ribeiro", "Mezcla blanca", "Blanco", "Botella 75 cl", 1.90, 4.90),
    (201, "Val do Miño Mencía Joven", "Clásicos", "Ribeira Sacra", "Mencía", "Tinto", "Botella 75 cl", 3.00, 7.90),
    (202, "Ladeiras do Sil Mencía Barrica", "Premium", "Ribeira Sacra", "Mencía", "Tinto", "Botella 75 cl", 6.40, 16.90),
    (203, "Ladeiras do Sil Reserva", "Alta gama", "Ribeira Sacra", "Mencía", "Tinto", "Botella 75 cl", 11.50, 32.00),
    (204, "Sousón de Autor", "Alta gama", "Ribeiro", "Sousón", "Tinto", "Botella 75 cl", 9.80, 27.50),
    (301, "Val do Miño Espumoso Brut", "Premium", "Rías Baixas", "Albariño", "Espumoso", "Botella 75 cl", 5.20, 14.00),
    (302, "Rosado de Mencía", "Básicos", "Ribeira Sacra", "Mencía", "Rosado", "Botella 75 cl", 2.40, 6.20),
    (401, "Estuche regalo 3 botellas", "Premium", "Varias", "Varias", "Estuche", "Estuche 3 x 75 cl", 14.00, 39.00),
    (402, "Bag-in-box Ribeiro 5 l", "Básicos", "Ribeiro", "Mezcla blanca", "Blanco", "Bag-in-box 5 l", 9.50, 19.90),
    (501, "Orujo blanco Val do Miño", "Destilados", "Orujo de Galicia", "Albariño", "Destilado", "Botella 70 cl", 4.80, 13.50),
    (502, "Licor de hierbas Val do Miño", "Destilados", "Orujo de Galicia", "Varias", "Destilado", "Botella 70 cl", 4.10, 11.90),
]

SEGMENTOS = ["Distribuidor", "HORECA", "Tienda especializada", "Gran superficie", "Exportación", "Particular"]
CANALES = ["Venta directa", "Distribuidor", "Online", "Exportación", "Tienda bodega"]
PROVINCIAS = [
    ("A Coruña", "Galicia", "España"), ("Lugo", "Galicia", "España"), ("Ourense", "Galicia", "España"), ("Pontevedra", "Galicia", "España"),
    ("Madrid", "Madrid", "España"), ("Barcelona", "Cataluña", "España"), ("Bizkaia", "País Vasco", "España"), ("Asturias", "Asturias", "España"),
    ("Valencia", "C. Valenciana", "España"), ("Sevilla", "Andalucía", "España"), ("Baleares", "Baleares", "España"),
    ("Lisboa", "Lisboa", "Portugal"), ("Londres", "Inglaterra", "Reino Unido"), ("Berlín", "Berlín", "Alemania"),
    ("Nueva York", "Nueva York", "Estados Unidos"), ("Ciudad de México", "CDMX", "México"),
]
NOMBRES_EMPRESA = {
    "Distribuidor": ["Distribuciones {ap}", "{ap} Bebidas S.L.", "Grupo {ap} Distribución", "Vinos y Licores {ap}"],
    "HORECA": ["Restaurante Casa {ap}", "Marisquería {ap}", "Hotel {ap} & Spa", "Taberna {ap}", "Vinoteca {ap}", "Parador {ap}"],
    "Tienda especializada": ["Vinoteca {ap}", "La Bodega de {ap}", "Enoteca {ap}", "Gourmet {ap}"],
    "Gran superficie": ["Hipermercados {ap}", "Supermercados {ap}", "{ap} Retail"],
    "Exportación": ["{ap} Wine Imports", "{ap} Fine Wines Ltd.", "Importadora {ap}", "{ap} Weinhandel GmbH"],
    "Particular": None,
}
APELLIDOS = [
    "Fernández", "Rodríguez", "López", "García", "Pérez", "Gómez", "Varela", "Castro", "Iglesias", "Rey",
    "Souto", "Lamas", "Barreiro", "Otero", "Quiroga", "Vázquez", "Méndez", "Dopico", "Noya", "Seoane",
    "Álvarez", "Suárez", "Riveiro", "Caamaño", "Paz", "Blanco", "Costas", "Lorenzo", "Novo", "Taboada",
]

# Plan de cuentas simplificado (PGC español) con su línea de PyG
CUENTAS = [
    # codigo, nombre, grupo, linea_pyg, signo (1 ingreso, -1 gasto)
    ("700", "Ventas de vino y destilados", "Ingresos", "1. Importe neto de la cifra de negocios", 1),
    ("705", "Prestaciones de servicios (enoturismo y catas)", "Ingresos", "1. Importe neto de la cifra de negocios", 1),
    ("708", "Devoluciones de ventas", "Ingresos", "1. Importe neto de la cifra de negocios", -1),
    ("600", "Compras de uva a viticultores", "Aprovisionamientos", "4. Aprovisionamientos", -1),
    ("601", "Compras de botellas, corchos y etiquetas", "Aprovisionamientos", "4. Aprovisionamientos", -1),
    ("602", "Compras de barricas y productos enológicos", "Aprovisionamientos", "4. Aprovisionamientos", -1),
    ("610", "Variación de existencias", "Aprovisionamientos", "4. Aprovisionamientos", 1),
    ("640", "Sueldos y salarios", "Gastos de personal", "6. Gastos de personal", -1),
    ("642", "Seguridad Social a cargo de la empresa", "Gastos de personal", "6. Gastos de personal", -1),
    ("621", "Arrendamientos", "Otros gastos de explotación", "7. Otros gastos de explotación", -1),
    ("622", "Reparaciones y conservación", "Otros gastos de explotación", "7. Otros gastos de explotación", -1),
    ("624", "Transportes", "Otros gastos de explotación", "7. Otros gastos de explotación", -1),
    ("625", "Primas de seguros", "Otros gastos de explotación", "7. Otros gastos de explotación", -1),
    ("627", "Publicidad, ferias y promoción", "Otros gastos de explotación", "7. Otros gastos de explotación", -1),
    ("628", "Suministros (energía, agua)", "Otros gastos de explotación", "7. Otros gastos de explotación", -1),
    ("629", "Otros servicios (consejos reguladores, laboratorio)", "Otros gastos de explotación", "7. Otros gastos de explotación", -1),
    ("681", "Amortización del inmovilizado material", "Amortizaciones", "8. Amortización del inmovilizado", -1),
    ("662", "Intereses de deudas", "Resultado financiero", "13. Gastos financieros", -1),
    ("769", "Otros ingresos financieros", "Resultado financiero", "12. Ingresos financieros", 1),
    ("630", "Impuesto sobre beneficios", "Impuestos", "17. Impuesto sobre beneficios", -1),
]


def daterange(d0, d1):
    d = d0
    while d <= d1:
        yield d
        d += timedelta(days=1)


def write_csv(name, header, rows):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"  {name:32s} {len(rows):>7,} filas")


def main(n_rows):
    rng = random.Random(SEED)
    d0, d1 = date(2024, 1, 1), date(2025, 12, 31)

    # --- dim_fecha --------------------------------------------------------
    meses = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
             "septiembre", "octubre", "noviembre", "diciembre"]
    dias = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
    fechas = []
    for d in daterange(d0, d1):
        fechas.append([
            d.isoformat(), d.year, (d.month - 1) // 3 + 1, f"{d.year}-T{(d.month - 1) // 3 + 1}",
            d.month, meses[d.month - 1], f"{d.year}-{d.month:02d}", d.day, d.isoweekday(), dias[d.weekday()],
            d.isocalendar()[1], 1 if d.weekday() >= 5 else 0,
        ])
    write_csv("dim_fecha.csv", ["fecha", "anio", "trimestre", "anio_trimestre", "mes", "nombre_mes", "anio_mes",
                                "dia", "dia_semana", "nombre_dia", "semana_iso", "es_fin_de_semana"], fechas)

    # --- dim_centro -------------------------------------------------------
    write_csv("dim_centro.csv", ["centro_id", "centro", "tipo_centro", "provincia", "comunidad"], CENTROS)

    # --- dim_producto -----------------------------------------------------
    write_csv("dim_producto.csv", ["producto_id", "producto", "gama", "denominacion_origen", "variedad", "tipo_vino",
                                   "formato", "coste_unitario", "precio_lista"], PRODUCTOS)

    # --- dim_cliente ------------------------------------------------------
    clientes = []
    for i in range(1, 151):
        ap = rng.choice(APELLIDOS)
        seg = rng.choices(SEGMENTOS, weights=[18, 32, 15, 6, 12, 17])[0]
        if seg == "Exportación":
            prov, com, pais = rng.choice(PROVINCIAS[11:])
        else:
            prov, com, pais = rng.choices(PROVINCIAS[:11], weights=[16, 6, 8, 22, 16, 10, 6, 6, 4, 3, 3])[0]
        if seg == "Particular":
            nombre = f"{rng.choice(['Ana', 'Luis', 'Marta', 'Xosé', 'Carmen', 'Iago', 'Lucía', 'Antón', 'Uxía', 'Brais'])} {ap} {rng.choice(APELLIDOS)}"
            canal = rng.choices(["Online", "Tienda bodega"], weights=[65, 35])[0]
        else:
            nombre = rng.choice(NOMBRES_EMPRESA[seg]).format(ap=ap)
            canal = "Exportación" if seg == "Exportación" else ("Distribuidor" if seg in ("HORECA", "Tienda especializada") and rng.random() < 0.6 else "Venta directa")
        alta = d0 - timedelta(days=rng.randint(0, 2500))
        clientes.append([i, nombre, seg, canal, prov, com, pais, alta.isoformat(), rng.choice(["A", "A", "B", "B", "B", "C"])])
    write_csv("dim_cliente.csv", ["cliente_id", "cliente", "segmento", "canal", "provincia", "comunidad", "pais",
                                  "fecha_alta", "categoria_riesgo"], clientes)

    # --- fact_ventas ------------------------------------------------------
    ventas = []
    pedido = 10000
    for i in range(n_rows):
        d = d0 + timedelta(days=rng.randint(0, (d1 - d0).days))
        # estacionalidad: blancos y espumosos en verano/Navidad, tintos y destilados en invierno, estuches en diciembre
        if d.month in (6, 7, 8):
            tipo_w = {"Blanco": 50, "Tinto": 18, "Espumoso": 10, "Rosado": 10, "Estuche": 2, "Destilado": 10}
        elif d.month in (11, 12):
            tipo_w = {"Blanco": 30, "Tinto": 28, "Espumoso": 14, "Rosado": 3, "Estuche": 15, "Destilado": 10}
        else:
            tipo_w = {"Blanco": 38, "Tinto": 30, "Espumoso": 6, "Rosado": 6, "Estuche": 4, "Destilado": 16}
        tipo = rng.choices(list(tipo_w), weights=list(tipo_w.values()))[0]
        prod = rng.choice([p for p in PRODUCTOS if p[5] == tipo])
        cli = rng.choice(clientes)
        seg = cli[2]
        # cantidades (unidades de venta) según segmento
        base = {"Distribuidor": 360, "HORECA": 48, "Tienda especializada": 36, "Gran superficie": 600, "Exportación": 720, "Particular": 6}[seg]
        if prod[5] == "Estuche":
            base = max(1, base // 6)
        cantidad = max(1, int(rng.gauss(base, base * 0.4)))
        # descuento según segmento, gama y volumen
        desc = {"Distribuidor": 0.22, "HORECA": 0.10, "Tienda especializada": 0.12, "Gran superficie": 0.28, "Exportación": 0.25, "Particular": 0.0}[seg]
        if prod[2] in ("Alta gama", "Premium"):
            desc = max(0.0, desc - 0.05)
        desc += 0.03 if cantidad > base * 1.3 else 0.0
        anada = d.year - rng.choice([1, 1, 1, 2]) if prod[5] in ("Blanco", "Rosado", "Espumoso") else d.year - rng.choice([2, 3, 4])
        precio = prod[8] * (1.035 if d.year == 2025 else 1.0)
        precio_unit = round(precio * (1 - desc), 2)
        coste_unit = round(prod[7] * (1.05 if d.year == 2025 else 1.0), 2)
        if rng.random() >= 0.3:  # varias líneas por pedido
            pedido += 1
        if seg == "Particular" and cli[3] == "Tienda bodega":
            centro = CENTROS[4]
        elif seg == "Exportación":
            centro = CENTROS[3]
        elif cli[5] == "Madrid":
            centro = CENTROS[5]
        else:
            centro = rng.choice(CENTROS[:4])
        estado = rng.choices(["Entregado", "Entregado", "Entregado", "Pendiente", "Devuelto"], weights=[72, 14, 8, 4, 2])[0]
        ventas.append([
            f"V{pedido}-{i % 9 + 1}", f"P{pedido}", d.isoformat(), cli[0], prod[0], centro[0], cli[3], anada,
            cantidad, precio_unit, coste_unit, round(cantidad * precio_unit, 2), round(cantidad * coste_unit, 2),
            round(cantidad * (precio_unit - coste_unit), 2), round(desc, 2), estado,
        ])
    ventas.sort(key=lambda r: r[2])
    write_csv("fact_ventas.csv", ["linea_id", "pedido_id", "fecha", "cliente_id", "producto_id", "centro_id", "canal",
                                  "anada", "cantidad", "precio_unitario", "coste_unitario", "importe_venta", "coste_venta",
                                  "margen_bruto", "descuento", "estado"], ventas)

    # --- dim_cuenta -------------------------------------------------------
    write_csv("dim_cuenta.csv", ["cuenta", "nombre_cuenta", "grupo", "linea_pyg", "signo"], CUENTAS)

    # --- fact_movimientos_contables --------------------------------------
    movs = []
    asiento = 1
    ventas_mes = {}
    for v in ventas:
        k = (v[2][:7], v[5])
        ventas_mes.setdefault(k, [0.0, 0.0, 0.0])
        ventas_mes[k][0] += v[11]
        ventas_mes[k][1] += v[12]
        if v[15] == "Devuelto":
            ventas_mes[k][2] += v[11]
    meses_list = sorted({v[2][:7] for v in ventas})
    for ym in meses_list:
        y, m = int(ym[:4]), int(ym[5:])
        fecha_cierre = date(y, m, 28)
        vendimia = m in (9, 10)  # compras de uva concentradas en vendimia
        for c in CENTROS:
            ingresos, coste, devol = ventas_mes.get((ym, c[0]), [0.0, 0.0, 0.0])
            plantilla = {"Bodega": 22, "Almacén": 9, "Tienda": 6, "Delegación": 4}[c[2]]
            if c[2] == "Bodega":
                uva = coste * (rng.uniform(3.6, 4.4) if vendimia else rng.uniform(0.45, 0.6))
            else:
                uva = 0.0
            lineas = [
                ("700", round(ingresos, 2), "Ventas del mes"),
                ("705", round((rng.uniform(6000, 14000) * (1.6 if m in (6, 7, 8) else 1.0)) if c[2] == "Tienda" else 0.0, 2), "Enoturismo, visitas y catas"),
                ("708", round(devol, 2), "Devoluciones del mes"),
                ("600", round(uva, 2), "Compra de uva a viticultores" + (" (vendimia)" if vendimia else "")),
                ("601", round(coste * rng.uniform(0.32, 0.40), 2), "Botellas, corchos, cápsulas y etiquetas"),
                ("602", round((coste * rng.uniform(0.04, 0.09)) if c[2] == "Bodega" else 0.0, 2), "Barricas y productos enológicos"),
                ("610", round(coste * (rng.uniform(1.2, 1.8) if vendimia and c[2] == "Bodega" else rng.uniform(-0.08, 0.05)), 2), "Variación de existencias"),
                ("640", round(plantilla * rng.uniform(2000, 2500) * (1.3 if vendimia and c[2] == "Bodega" else 1.0), 2), "Nómina" + (" (refuerzo vendimia)" if vendimia and c[2] == "Bodega" else "")),
                ("642", round(plantilla * rng.uniform(620, 760), 2), "Seguridad Social"),
                ("621", round({"Bodega": 3500, "Almacén": 5200, "Tienda": 1800, "Delegación": 2400}[c[2]] * rng.uniform(0.98, 1.02), 2), "Alquiler"),
                ("622", round(rng.uniform(600, 3500) * (2 if c[2] == "Bodega" else 1), 2), "Mantenimiento de depósitos y maquinaria"),
                ("624", round(ingresos * rng.uniform(0.035, 0.07), 2), "Transporte y logística"),
                ("625", round(rng.uniform(400, 1500), 2), "Seguros"),
                ("627", round(rng.uniform(500, 3000) * (3 if m in (2, 5, 11) else 1), 2), "Ferias, promoción y marketing"),
                ("628", round({"Bodega": 6500, "Almacén": 1800, "Tienda": 900, "Delegación": 500}[c[2]] * rng.uniform(0.85, 1.25) * (1.4 if vendimia and c[2] == "Bodega" else 1.0), 2), "Energía y agua"),
                ("629", round(rng.uniform(600, 2800), 2), "Consejo regulador, laboratorio y otros servicios"),
                ("681", round({"Bodega": 8500, "Almacén": 2600, "Tienda": 900, "Delegación": 350}[c[2]], 2), "Amortización"),
                ("662", round({"Bodega": 1900, "Almacén": 700, "Tienda": 200, "Delegación": 0}[c[2]] * rng.uniform(0.9, 1.1), 2), "Intereses préstamo"),
            ]
            if rng.random() < 0.1:
                lineas.append(("769", round(rng.uniform(50, 400), 2), "Intereses a favor"))
            for cuenta, importe, concepto in lineas:
                if importe == 0:
                    continue
                signo = next(x[4] for x in CUENTAS if x[0] == cuenta)
                movs.append([asiento, fecha_cierre.isoformat(), c[0], cuenta, concepto, importe, signo, round(importe * signo, 2)])
                asiento += 1
        if m in (3, 6, 9, 12):
            q_ini = f"{y}-{m - 2:02d}"
            res_q = sum(r[7] for r in movs if q_ini <= r[1][:7] <= ym and r[3] != "630")
            if res_q > 0:
                movs.append([asiento, fecha_cierre.isoformat(), 1, "630", f"Impuesto sobre beneficios {y}-T{m // 3}", round(res_q * 0.25, 2), -1, round(-res_q * 0.25, 2)])
                asiento += 1
    write_csv("fact_movimientos_contables.csv", ["asiento_id", "fecha", "centro_id", "cuenta", "concepto", "importe",
                                                 "signo", "importe_pyg"], movs)

    # --- fact_presupuesto (objetivo mensual de ventas por centro) --------
    presupuesto = []
    for ym in meses_list:
        for c in CENTROS:
            real = ventas_mes.get((ym, c[0]), [0.0])[0]
            presupuesto.append([ym, c[0], round(real * rng.uniform(0.9, 1.15), 2)])
    write_csv("fact_presupuesto.csv", ["anio_mes", "centro_id", "objetivo_ventas"], presupuesto)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", type=int, default=8000, help="número de líneas de venta (por defecto 8000)")
    args = ap.parse_args()
    print(f"Generando datos sintéticos en {OUT}")
    main(args.rows)
    print("Listo.")
