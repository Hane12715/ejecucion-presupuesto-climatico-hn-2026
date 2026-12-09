# Bitácora de limpieza

| Paso | Detalle | Cantidad |
|---|---|---|
| Carga | Filas del archivo original | 6309 |
| Vacíos | Celdas con 'no aplica' unificadas | 17835 |
| Nulos | ejecucion_del_mes vacía → 0 | 34 |
| Negativos | Reversiones en ejecucion_del_mes (se conservan) | 3 |
| Validación | Filas donde disponible ≠ vigente − ejecutado | 0 |
| Validación | Filas con ejecutado > vigente | 0 |
| Duplicados | Filas repetidas por tener más de una etiqueta | 928 |
| Vacías | Filas eliminadas con todos los montos en 0 | 460 |
| Resultado | Líneas de gasto únicas | 5374 |

Aprobado: L 24,094,510,656.70  
Ejecutado: L 17,831,693,520.60  
Ejecución sobre aprobado: 74.01%
