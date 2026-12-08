import re
import unicodedata
from pathlib import Path
import pandas as pd

RAIZ = Path(__file__).resolve().parent
RAW = RAIZ / "ega-cc-202610.xlsx"
CLEAN = RAIZ / "data" / "clean"

bitacora = []

def log(paso, detalle, n):
    bitacora.append(f"| {paso} | {detalle} | {n} |")
    print(f"{paso}: {detalle} ({n})")

def snake(texto):
    texto = unicodedata.normalize("NFKD", texto.strip())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return re.sub(r"[^0-9a-zA-Z]+", "_", texto).strip("_").lower()

# 1 cargar todo como texto para no perder ceros en los codigos
df = pd.read_excel(RAW, dtype=str)
log("Carga", "Filas del archivo original", len(df))

# 2 nombres de columnas
df.columns = [snake(c) for c in df.columns]
df = df.rename(columns={"de_ejecucion": "pct_ejecucion"})

montos = ["presupuesto_aprobado", "presupuesto_vigente", "ejecucion_del_mes",
          "ejecucion_acumulada", "disponible", "pct_ejecucion"]
textos = [c for c in df.columns if c not in montos]

# 3 limpiar espacios y valores vacios
for c in textos:
    df[c] = df[c].str.strip().str.replace(r"\s+", " ", regex=True)

vacios = {"-": "SIN DATO", "00 - -": "00 - SIN SUBPROGRAMA",
          "00 - NO HAY SUBPROGRAMA": "00 - SIN SUBPROGRAMA", "000 - -": "000 - SIN PROYECTO"}
log("Vacíos", "Celdas con 'no aplica' unificadas", int(df[textos].isin(list(vacios)).sum().sum()))
df[textos] = df[textos].replace(vacios)

# 4 montos a numero
for c in montos:
    df[c] = pd.to_numeric(df[c], errors="coerce")
log("Nulos", "ejecucion_del_mes vacía → 0", int(df["ejecucion_del_mes"].isna().sum()))
df["ejecucion_del_mes"] = df["ejecucion_del_mes"].fillna(0)
log("Negativos", "Reversiones en ejecucion_del_mes (se conservan)", int((df["ejecucion_del_mes"] < 0).sum()))

# 5 validaciones
err = ((df["presupuesto_vigente"] - df["ejecucion_acumulada"] - df["disponible"]).abs() > 1).sum()
log("Validación", "Filas donde disponible ≠ vigente − ejecutado", int(err))
log("Validación", "Filas con ejecutado > vigente", int((df["ejecucion_acumulada"] > df["presupuesto_vigente"]).sum()))

# 6 separar codigo y nombre
for c in ["institucion", "fuente_de_financiamiento", "grupo_de_objeto", "objeto_del_gasto", "sector"]:
    partes = df[c].str.extract(r"^(\w+) - (.*)$")
    df[c + "_cod"] = partes[0]
    df[c + "_nombre"] = partes[1].fillna(df[c])

# 7 una linea puede estar repetida por tener varias etiquetas climaticas
etiquetas = ["estrategia", "sector", "actividad", "objetivo", "sector_cod", "sector_nombre"]
cols_linea = [c for c in df.columns if c not in etiquetas]
df["id_linea"] = df.groupby(cols_linea, dropna=False, sort=False).ngroup() + 1
df["n_etiquetas"] = df.groupby("id_linea")["id_linea"].transform("size")
log("Duplicados", "Filas repetidas por tener más de una etiqueta", int((df["n_etiquetas"] > 1).sum()))

# 8 quitar lineas sin montos
vacia = (df[["presupuesto_aprobado", "presupuesto_vigente", "ejecucion_acumulada"]] == 0).all(axis=1)
log("Vacías", "Filas eliminadas con todos los montos en 0", int(vacia.sum()))
df = df[~vacia].copy()

# 9 columnas nuevas
df["brecha_vs_aprobado"] = df["presupuesto_aprobado"] - df["ejecucion_acumulada"]
df["modificacion"] = df["presupuesto_vigente"] - df["presupuesto_aprobado"]
df["agregada_post_aprobacion"] = (df["presupuesto_aprobado"] == 0) & (df["presupuesto_vigente"] > 0)
df["origen_fondos"] = df["fuente_de_financiamiento_cod"].str[0].map({"1": "Nacional", "2": "Externo"})

# 10. tabla final con montos repartidos por etiqueta
total_real = df.drop_duplicates("id_linea")["ejecucion_acumulada"].sum()

for c in ["presupuesto_aprobado", "presupuesto_vigente", "ejecucion_del_mes",
          "ejecucion_acumulada", "disponible", "brecha_vs_aprobado", "modificacion"]:
    df[c] = df[c] / df["n_etiquetas"]

assert abs(df["ejecucion_acumulada"].sum() - total_real) < 1
log("Resultado", "Líneas de gasto únicas", df["id_linea"].nunique())

CLEAN.mkdir(parents=True, exist_ok=True)
df.to_csv(CLEAN / "gasto_climatico_limpio.csv", index=False, encoding="utf-8-sig")

aprobado = df["presupuesto_aprobado"].sum()
ejecutado = df["ejecucion_acumulada"].sum()
texto = ["# Bitácora de limpieza", "", "| Paso | Detalle | Cantidad |", "|---|---|---|", *bitacora, "",
         f"Aprobado: L {aprobado:,.2f}  ",
         f"Ejecutado: L {ejecutado:,.2f}  ",
         f"Ejecución sobre aprobado: {ejecutado / aprobado:.2%}"]
(RAIZ / "docs").mkdir(exist_ok=True)
(RAIZ / "docs" / "bitacora_limpieza.md").write_text("\n".join(texto), encoding="utf-8")