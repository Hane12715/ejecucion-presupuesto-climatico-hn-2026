# Ejecución del presupuesto climático de Honduras 2026

Investigación reproducible con datos abiertos sobre el gasto público etiquetado en cambio climático en Honduras (gestión 2026, acumulado a octubre).

## Pregunta de investigación

**¿Cuánto del presupuesto climático aprobado para 2026 se ha ejecutado realmente a octubre, en qué se gastó, y qué factores (institución, sector, objetivo, fuente de financiamiento) explican las diferencias en la ejecución?**

## Dashboard interactivo

[Ver dashboard en Looker Studio](https://datastudio.google.com/s/j63fivIrz00)


![Resumen del dashboard]
| Página | Contenido |
|---|---|
| 1. Resumen | Pregunta de investigación e indicadores clave (aprobado, vigente, ejecutado, sin ejecutar, % de ejecución) |
| 2. ¿En qué se gastó? | Monto ejecutado por tipo de gasto, sector y objetivo climático |
| 3. ¿Qué explica las diferencias? | % de ejecución por fuente de financiamiento, fondos nacionales vs. externos e instituciones |
| 4. Hallazgos y recomendaciones | Conclusiones y tabla para explorar por institución y fuente |

Los filtros de la parte superior (institución, fuente, sector, objetivo) actualizan todos los gráficos. También se puede hacer clic en una barra para filtrar el resto de la página.

## Principales hallazgos

1. A octubre se ha ejecutado el **71.8%** del presupuesto vigente, por debajo del **83%** esperado (10 de 12 meses). Quedan **L 6,263 millones** del presupuesto aprobado sin ejecutar.
2. Los **fondos externos** se ejecutan al **46%**, frente al **75%** de los nacionales. Las donaciones externas van al 27%.
3. Dos instituciones (Secretaría de Infraestructura y Transporte y ENEE) concentran el **89%** del presupuesto vigente.
4. El gasto se concentra en bienes capitalizables (obras) y servicios no personales; por sector, en energía y gestión de riesgo.

El detalle está en el [informe ejecutivo](docs/informe_ejecutivo.pdf).

## Cómo replicar el estudio

**Requisitos:** Python 3.10 o superior.

1. Clonar el repositorio:
   ```bash
   git clone https://github.com/Hane12715/ejecucion-presupuesto-climatico-hn-2026.git
   cd ejecucion-presupuesto-climatico-hn-2026
   ```
2. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. Ejecutar la limpieza. Lee `data/raw/ega-cc-202610.xlsx` y genera `data/clean/gasto_climatico_limpio.csv` y `docs/bitacora_limpieza.md`:
   ```bash
   python scripts/limpieza.py
   ```
4. Ejecutar el análisis. Imprime los indicadores clave y genera los gráficos en `visualizaciones/`:
   ```bash
   python scripts/analisis.py
   ```
5. (Opcional) Reconstruir el dashboard: subir `gasto_climatico_limpio.csv` a Google Sheets (configuración regional: Estados Unidos), conectarlo a Looker Studio y crear el campo calculado:
   ```
   % Ejecución = SUM(ejecucion_acumulada) / SUM(presupuesto_vigente)
   ```

**Resultado esperado:** 5,374 líneas de gasto, L 24,094.5 M aprobados, L 17,831.7 M ejecutados y 71.8% de ejecución sobre el vigente.

### Nota importante para análisis propios

En el dataset limpio, una línea de gasto puede aparecer en varias filas si tiene más de una etiqueta climática. Los montos ya están **divididos entre el número de etiquetas** (`n_etiquetas`), así que se pueden sumar directamente sin doble conteo. Para contar líneas de gasto use `id_linea` único (no el número de filas), y calcule el % de ejecución como suma/suma, no como promedio de `pct_ejecucion`.

Detalles en la [ficha metodológica](docs/ficha_metodologica.md).

## Fuente de datos

Secretaría de Finanzas de Honduras (SEFIN), Sistema de Administración Financiera Integrada (SIAFI). Gasto público con marcaje de cambio climático, gestión 2026, acumulado a octubre. Descargado de:(https://www.sefin.gob.hn/od_ejecucion-cambio-climatico/)

## Autores

- Raihane López
- Joana Hernández
- Yulianna Pérez

Clase de Ética y Legislación de Datos, UNITEC, 2026.