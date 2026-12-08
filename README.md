# Agentes de IA en Fabric · Laboratorio «Bodegas Val do Miño»

<p align="center"><img src="docs/logo_bodegas_val_do_mino.jpg" width="420" alt="Bodegas Val do Miño"></p>

Material del laboratorio de la charla **Agentes de IA en Fabric** (12º Evento W4TT Online, 13 y 14 de noviembre de 2026), impartida por **Alejandra Ben Fernández**.

Objetivo: publicar en Microsoft Fabric un **Fabric Data Agent** llamado *Financial Analyst Assistant* que ayude al departamento financiero de **Bodegas Val do Miño** (bodega gallega ficticia) a explorar ventas, márgenes y cuenta de resultados en lenguaje natural.

> Todos los datos son sintéticos y se generan con `scripts/generate_data.py`. Cualquier parecido con una bodega real es pura coincidencia.

## Presentación de la charla

- Visor web (GitHub Pages): https://abenfdez.github.io/W4TT-FabricDataAgents/
- PDF: [`docs/Agentes_de_IA_en_Fabric_W4TT_2026.pdf`](docs/Agentes_de_IA_en_Fabric_W4TT_2026.pdf)

## Contenido del repositorio

```
.
├── data/                         CSV listos para cargar en el Lakehouse
│   ├── dim_fecha.csv             calendario 2024-2025
│   ├── dim_centro.csv            3 bodegas, almacén, tienda/enoturismo y delegación
│   ├── dim_producto.csv          16 referencias: vinos (DO Rías Baixas, Ribeiro, Ribeira Sacra, Valdeorras), espumoso, estuches y destilados
│   ├── dim_cliente.csv           150 clientes: distribuidores, HORECA, tiendas, gran superficie, exportación y particulares
│   ├── dim_cuenta.csv            plan de cuentas simplificado (PGC) con su línea de PyG
│   ├── fact_ventas.csv           8.000 líneas de pedido con añada, cantidad, precio, coste, margen y estado
│   ├── fact_movimientos_contables.csv  asientos mensuales por centro (ingresos, compras de uva, personal, energía, amortización…)
│   └── fact_presupuesto.csv      objetivo mensual de ventas por centro
├── notebooks/
│   └── 01_cargar_lakehouse.ipynb carga los CSV como tablas Delta en el Lakehouse
├── semantic_model/
│   └── medidas_dax.md            relaciones, medidas DAX (PyG, EBITDA, crecimiento, presupuesto) y páginas del informe
├── data_agent/
│   ├── instrucciones.md          instrucciones del agente (en inglés, como recomienda Microsoft)
│   └── consultas_ejemplo.sql     pares pregunta/SQL para añadir como ejemplos
├── scripts/
│   └── generate_data.py          generador determinista de los datos sintéticos
├── docs/                         logo, PDF y visor web de la presentación (GitHub Pages)
└── README.md
```

## Modelo de datos

```
dim_fecha ──┐                       ┌── dim_cliente
            ├──< fact_ventas >──────┼── dim_producto
dim_centro ─┤                       └── dim_centro
            ├──< fact_movimientos_contables >── dim_cuenta
            └──< fact_presupuesto
```

Cifras de referencia (para comprobar la carga):

| Año | Ventas netas | Margen bruto | Resultado neto |
|---|---|---|---|
| 2024 | ≈ 9,6 M€ | ≈ 55 % | ≈ 0,95 M€ |
| 2025 | ≈ 10,3 M€ | ≈ 55 % | ≈ 1,39 M€ |

## Guía del laboratorio

### 0. Requisitos
- Capacidad Fabric **F2 o superior de pago** (o Premium P1+ con Fabric). La capacidad de prueba (trial) **no** soporta data agents ni Copilot; para el laboratorio necesitas una capacidad de pago (una F2 cuesta unos 0,30 €/h y se puede pausar).
- En el portal de administración: Copilot y Fabric data agents habilitados, y procesamiento/almacenamiento inter-geográfico para IA si tu tenant lo necesita.
- Rol **Contributor o superior** en el workspace.

### 1. Preparar los datos
1. Crea un workspace (por ejemplo `W4TT-DataAgents`) y dentro un **Lakehouse** llamado `ValDoMino_LH`.
2. Importa `notebooks/01_cargar_lakehouse.ipynb`, asigna el Lakehouse como predeterminado (la variable `REPO_RAW` ya apunta a este repositorio).
3. Ejecuta el notebook: crea 8 tablas Delta y muestra las cifras de comprobación.

### 2. (Opcional) Modelo semántico e informe
Sigue `semantic_model/medidas_dax.md` para crear `ValDoMino_SM` con relaciones y medidas, y el informe **Dashboard PyG**. Así tendrás la misma vista de linaje que en la charla: Lakehouse → SQL analytics endpoint → modelo semántico → informe y agente.

### 3. Crear el Fabric Data Agent
1. En el workspace: **+ Nuevo elemento → Fabric data agent**. Nombre: `Financial Analyst Assistant`.
2. **Orígenes de datos**: añade `ValDoMino_LH` (y, si lo has creado, el modelo semántico `ValDoMino_SM`). Máximo 5 orígenes por agente.
3. **Tablas**: selecciona las 8 tablas del Lakehouse.
4. **Instrucciones**: pega el bloque de `data_agent/instrucciones.md` (hasta 15.000 caracteres).
5. **Consultas de ejemplo**: añade los pares de `data_agent/consultas_ejemplo.sql` (hasta 100 por origen; no disponibles para modelos semánticos).
6. **Prueba** con preguntas como las de abajo, revisa el SQL generado desplegando los pasos y ajusta instrucciones o ejemplos.
7. **Publica** el agente con una descripción clara: es la que usarán Copilot Studio y Microsoft 365 Copilot para decidir cuándo invocarlo.

### 4. Preguntas para probar

- ¿Cuáles fueron las ventas y el margen bruto de 2025 frente a 2024?
- ¿Qué cinco productos vendieron más en Navidad de 2025?
- Muéstrame la cuenta de resultados de 2025 por línea de PyG.
- ¿Cuál fue el EBITDA de cada bodega en 2025?
- ¿Qué centros superaron su objetivo de ventas en 2025?
- ¿Cuánto vendemos por país fuera de España?
- ¿Cuánto nos costó la vendimia de 2025 (compras de uva en septiembre y octubre)?
- ¿Qué margen tiene el Albariño por añada?

### 5. Compartir y consumir
- Comparte el agente desde **Compartir** (niveles: solo consultar, ver detalles, editar).
- Pruébalo desde Copilot en Fabric / Power BI, publícalo al Agent Store de **Microsoft 365 Copilot** (preview) o añádelo como agente conectado en **Copilot Studio** (GA).

## Regenerar los datos

```bash
python scripts/generate_data.py            # 8.000 líneas de venta
python scripts/generate_data.py --rows 20000
```

Semilla fija: siempre se obtiene el mismo dataset. No requiere dependencias externas (solo la librería estándar de Python).

## 📚 Aprende más en Microsoft Learn

Para profundizar en lo que se ve en el laboratorio:

| Tema | Recurso |
| --- | --- |
| Agentes de datos | [Qué es un agente de datos de Fabric](https://learn.microsoft.com/fabric/data-science/concept-data-agent?wt.mc_id=studentamb_637257) |
| Agentes de datos | [Cómo crear un agente de datos](https://learn.microsoft.com/fabric/data-science/how-to-create-data-agent?wt.mc_id=studentamb_637257) |
| Agentes de datos | [Módulo: implementar agentes de datos de Fabric](https://learn.microsoft.com/training/modules/implement-fabric-data-agents?wt.mc_id=studentamb_637257) |
| Lakehouse | [Qué es un lakehouse en Fabric](https://learn.microsoft.com/fabric/data-engineering/lakehouse-overview?wt.mc_id=studentamb_637257) |
| DAX | [Ruta: usar DAX en modelos semánticos](https://learn.microsoft.com/training/paths/dax-power-bi?wt.mc_id=studentamb_637257) |
| Power BI | [Ruta: modelar datos con Power BI](https://learn.microsoft.com/training/paths/model-power-bi?wt.mc_id=studentamb_637257) |
| Fabric | [Ruta: introducción a Microsoft Fabric](https://learn.microsoft.com/training/paths/get-started-fabric?wt.mc_id=studentamb_637257) |

<sub>Enlaces compartidos como Microsoft Learn Student Ambassador.</sub>

## Licencia

Datos sintéticos y material bajo licencia MIT. Úsalo, adáptalo y compártelo citando la charla.
