# Ficha metodológica

**Estudio:** Ejecución del presupuesto climático de Honduras 2026

## 1. Fuente de datos

| Elemento | Detalle |
|---|---|
| Institución | Secretaría de Finanzas de Honduras (SEFIN), datos del SIAFI |
| Dataset | Gasto público con marcaje de cambio climático, gestión 2026, acumulado a octubre |
| Archivo | `ega-cc-202610.xlsx` |
| URL de descarga | https://www.sefin.gob.hn/od_ejecucion-cambio-climatico/ |
| Fecha de descarga |7-12-2026|

Cada fila es una línea presupuestaria (institución, programa, fuente de financiamiento, tipo de gasto) con su presupuesto aprobado, vigente y ejecutado, más su etiqueta climática (sector y objetivo: adaptación, mitigación o gestión de desastres).

## 2. Limpieza realizada

La limpieza se hace con `scripts/limpieza.py`. El archivo original no se modifica. El detalle de cada paso queda en `docs/bitacora_limpieza.md`.

| Problema | Acción | Afectados |
|---|---|---|
| Códigos con ceros a la izquierda | Se cargó todo como texto y luego se convirtieron los montos a número | 6,309 filas |
| Nombres de columnas con tildes, espacios y símbolos | Se pasaron a minúsculas, sin tildes y con guion bajo | 28 columnas |
| Espacios dobles o sobrantes en textos | Se eliminaron | 7,224 celdas |
| "No aplica" escrito de 4 formas distintas | Se unificó en un solo valor | 17,835 celdas |
| Celdas vacías en `ejecucion_del_mes` | Se reemplazaron por 0 (sin gasto ese mes) | 34 filas |
| Valores negativos en `ejecucion_del_mes` | Se conservaron (son reversiones contables) | 3 filas |
| Líneas con todos los montos en 0 | Se eliminaron | 460 filas |

## 3. Transformaciones aplicadas

- **Código y nombre separados:** `"0801 - EMPRESA NACIONAL DE ENERGÍA ELÉCTRICA"` -> `institucion_cod` y `institucion_nombre`. Se hizo para institución, fuente, tipo de gasto, objeto del gasto y sector.
- **Corrección del doble conteo:** una misma línea de gasto aparece repetida cuando tiene varias etiquetas climáticas (928 filas). Se le asignó un `id_linea` a cada línea real, se contó cuántas veces aparece (`n_etiquetas`) y se dividieron los montos entre ese número. Así, al sumar por cualquier categoría, el total sigue siendo el real.
- **Columnas nuevas:**
  - `brecha_vs_aprobado` = aprobado − ejecutado
  - `modificacion` = vigente − aprobado
  - `agregada_post_aprobacion` = líneas que no estaban en el presupuesto original
  - `origen_fondos` = Nacional o Externo, según la fuente de financiamiento

**Resultado:** `data/clean/gasto_climatico_limpio.csv` 

## 4. Licencia y calidad de los datos

**Licencia de la fuente:** SEFIN no publica una licencia explícita para este archivo. Su uso se respalda en la Ley de Transparencia y Acceso a la Información Pública y en la Política Nacional de Datos Abiertos de Honduras, que permite su reutilización para cualquier fin lícito. No contiene datos personales.

**Licencia de este estudio:** CC BY 4.0.

**Calidad:**

| Indicador | Resultado |
|---|---|
| Completitud | 99.98% de celdas con datos (34 vacías) |
| Consistencia (disponible = vigente − ejecutado) | 0 errores |
| Validez (ejecutado ≤ vigente) | 0 errores |
| Duplicados exactos | 0 |
| Filas repetidas por etiquetas | 928 (corregidas) |
| Formato | XLSX, sin diccionario de datos |

**Limitación:** la fuente no indica qué parte del monto corresponde a cada etiqueta, por lo que el reparto en partes iguales es una aproximación del equipo.