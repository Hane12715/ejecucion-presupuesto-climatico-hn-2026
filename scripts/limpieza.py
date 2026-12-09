import pandas as pd
bitacora = []
# 1. Carga de datos
# se lee todo como texto para no perder los ceros de los codigos
df = pd.read_excel("data/raw/ega-cc-202610.xlsx", dtype=str)
print(f"Tamaño original: {df.shape[0]} filas y {df.shape[1]} columnas")
bitacora.append(f"| Carga | Filas del archivo original | {df.shape[0]} |")
print()

# 2. Nombres de columnas
# minusculas, sin tildes y con guion bajo para que sea mas facil usarlas
df.columns = (df.columns.str.strip()
              .str.lower()
              .str.normalize("NFKD").str.encode("ascii", "ignore").str.decode("ascii")
              .str.replace(" ", "_"))
df = df.rename(columns={"%_de_ejecucion": "pct_ejecucion"})
print("Columnas:", list(df.columns))
print()

montos = ["presupuesto_aprobado", "presupuesto_vigente", "ejecucion_del_mes",
          "ejecucion_acumulada", "disponible", "pct_ejecucion"]
textos = [c for c in df.columns if c not in montos]

# 3. Limpieza de textos
# quitar espacios al inicio, al final y espacios dobles
for col in textos:
    df[col] = df[col].str.strip().str.replace(r"\s+", " ", regex=True)

# el "no aplica" venia escrito de varias formas, se deja uno solo
vacios = {"-": "SIN DATO",
          "00 - -": "00 - SIN SUBPROGRAMA",
          "00 - NO HAY SUBPROGRAMA": "00 - SIN SUBPROGRAMA",
          "000 - -": "000 - SIN PROYECTO"}
cantidad = df[textos].isin(list(vacios.keys())).sum().sum()
df[textos] = df[textos].replace(vacios)
print("Celdas con 'no aplica' unificadas:", cantidad)
bitacora.append(f"| Vacíos | Celdas con 'no aplica' unificadas | {cantidad} |")
print()

# 4. Auditoria de calidad nulos
for col in montos:
    df[col] = pd.to_numeric(df[col], errors="coerce")

print("Porcentaje de valores nulos por columna (solo las que tienen):")
porcentaje_nulos = df.isnull().mean() * 100
print(porcentaje_nulos[porcentaje_nulos > 0])

# los nulos solo estan en ejecucion_del_mes y significa que no hubo gasto ese mes
# por eso se ponen en 0 en vez de eliminar las filas 
nulos = df["ejecucion_del_mes"].isnull().sum()
df["ejecucion_del_mes"] = df["ejecucion_del_mes"].fillna(0)
print("Nulos en ejecucion_del_mes reemplazados por 0:", nulos)
bitacora.append(f"| Nulos | ejecucion_del_mes vacía → 0 | {nulos} |")

# los negativos son reversiones contables, no errores, entonces se dejan
negativos = (df["ejecucion_del_mes"] < 0).sum()
print("Valores negativos en ejecucion_del_mes (se conservan):", negativos)
bitacora.append(f"| Negativos | Reversiones en ejecucion_del_mes (se conservan) | {negativos} |")
print()

# 5. Validaciones: que los montos cuadren entre si
error_disponible = ((df["presupuesto_vigente"] - df["ejecucion_acumulada"] - df["disponible"]).abs() > 1).sum()
sobre_ejecucion = (df["ejecucion_acumulada"] > df["presupuesto_vigente"]).sum()
print("Filas donde disponible no es igual a vigente - ejecutado:", error_disponible)
print("Filas donde se ejecuto mas de lo vigente:", sobre_ejecucion)
bitacora.append(f"| Validación | Filas donde disponible ≠ vigente − ejecutado | {error_disponible} |")
bitacora.append(f"| Validación | Filas con ejecutado > vigente | {sobre_ejecucion} |")
print()

# 6. Separar codigo y nombre: "0801 - ENEE" -> "0801" y "ENEE"
for col in ["institucion", "fuente_de_financiamiento", "grupo_de_objeto", "objeto_del_gasto", "sector"]:
    partes = df[col].str.split(" - ", n=1, expand=True)
    df[col + "_cod"] = partes[0]
    df[col + "_nombre"] = partes[1].fillna(df[col])

# 7. Duplicados
print("Duplicados exactos:", df.duplicated().sum())

# una misma linea de gasto se repite si tiene varias etiquetas climaticas 
# las columnas que cambian entre esas repeticiones son las de la etiqueta
etiquetas = ["estrategia", "sector", "actividad", "objetivo", "sector_cod", "sector_nombre"]
columnas_linea = [c for c in df.columns if c not in etiquetas]

# se le da un id a cada linea real y se cuenta cuantas veces aparece
lineas = df[columnas_linea].drop_duplicates().copy()
lineas["id_linea"] = range(1, len(lineas) + 1)
df = df.merge(lineas, on=columnas_linea, how="left")
conteo = df["id_linea"].value_counts()
df["n_etiquetas"] = df["id_linea"].map(conteo)

repetidas = (df["n_etiquetas"] > 1).sum()
print("Filas repetidas por tener mas de una etiqueta:", repetidas)
print("Lineas de gasto reales:", df["id_linea"].nunique())
bitacora.append(f"| Duplicados | Filas repetidas por tener más de una etiqueta | {repetidas} |")
print()

# 8. Eliminar lineas que no tienen ningun monto
vacias = (df["presupuesto_aprobado"] == 0) & (df["presupuesto_vigente"] == 0) & (df["ejecucion_acumulada"] == 0)
print("Filas con todos los montos en 0:", vacias.sum())
bitacora.append(f"| Vacías | Filas eliminadas con todos los montos en 0 | {vacias.sum()} |")
df = df[~vacias].copy()
print(f"Tamaño despues de eliminar: {df.shape[0]} filas")
print()

# 9. Columnas nuevas para el analisis
df["brecha_vs_aprobado"] = df["presupuesto_aprobado"] - df["ejecucion_acumulada"]
df["modificacion"] = df["presupuesto_vigente"] - df["presupuesto_aprobado"]
df["agregada_post_aprobacion"] = (df["presupuesto_aprobado"] == 0) & (df["presupuesto_vigente"] > 0)
# fuentes que empiezan con 1 son nacionales y con 2 son externas
df["origen_fondos"] = df["fuente_de_financiamiento_cod"].str[0].map({"1": "Nacional", "2": "Externo"})

# 10. Repartir los montos entre las etiquetas para no contar doble
# si una linea tiene 2 etiquetas, cada fila se queda con la mitad
total_real = df.drop_duplicates("id_linea")["ejecucion_acumulada"].sum()

for col in ["presupuesto_aprobado", "presupuesto_vigente", "ejecucion_del_mes",
            "ejecucion_acumulada", "disponible", "brecha_vs_aprobado", "modificacion"]:
    df[col] = df[col] / df["n_etiquetas"]

print("Total ejecutado real:      ", round(total_real, 2))
print("Total ejecutado repartido: ", round(df["ejecucion_acumulada"].sum(), 2))
bitacora.append(f"| Resultado | Líneas de gasto únicas | {df['id_linea'].nunique()} |")

# 11. Guardar
df.to_csv("data/clean/gasto_climatico_limpio.csv", index=False, encoding="utf-8-sig")

aprobado = df["presupuesto_aprobado"].sum()
ejecutado = df["ejecucion_acumulada"].sum()
with open("docs/bitacora_limpieza.md", "w", encoding="utf-8") as f:
    f.write("# Bitácora de limpieza\n\n")
    f.write("| Paso | Detalle | Cantidad |\n|---|---|---|\n")
    f.write("\n".join(bitacora))
    f.write(f"\n\nAprobado: L {aprobado:,.2f}  \n")
    f.write(f"Ejecutado: L {ejecutado:,.2f}  \n")
    f.write(f"Ejecución sobre aprobado: {ejecutado / aprobado * 100:.2f}%\n")

print()
print(f"Dataset limpio guardado: {df.shape[0]} filas y {df.shape[1]} columnas")