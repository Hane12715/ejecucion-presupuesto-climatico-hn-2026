import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# correr desde la carpeta principal del repo python scripts/analisis.py
df = pd.read_csv("data/clean/gasto_climatico_limpio.csv")
sns.set_theme(style="whitegrid")
pd.set_option("display.float_format", "{:,.2f}".format)
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)
ESPERADO = 10 / 12 * 100  # a octubre ya pasaron 10 de 12 meses

# 1. Indicadores generales
aprobado = df["presupuesto_aprobado"].sum()
vigente = df["presupuesto_vigente"].sum()
ejecutado = df["ejecucion_acumulada"].sum()

print(f"Presupuesto aprobado: L {aprobado:,.2f}")
print(f"Presupuesto vigente:  L {vigente:,.2f}")
print(f"Ejecutado:            L {ejecutado:,.2f}")
print(f"Sin ejecutar (vs aprobado): L {aprobado - ejecutado:,.2f}")
print(f"% ejecucion sobre vigente:  {ejecutado / vigente * 100:.2f}%")
print(f"% ejecucion sobre aprobado: {ejecutado / aprobado * 100:.2f}%")
print(f"% esperado a octubre:       {ESPERADO:.2f}%")
print("Lineas de gasto:", df["id_linea"].nunique())
print()

# Grafico 1: aprobado vs vigente vs ejecutado
plt.figure(figsize=(7, 4))
ax = sns.barplot(x=["Aprobado", "Vigente", "Ejecutado"],
                 y=[aprobado / 1e6, vigente / 1e6, ejecutado / 1e6],
                 color="#2a6fb0")
ax.bar_label(ax.containers[0], fmt="{:,.0f}", padding=3)
plt.ylim(0, vigente / 1e6 * 1.15)
plt.title("Presupuesto climático 2026: aprobado vs. ejecutado (a octubre)")
plt.ylabel("Millones de lempiras")
plt.tight_layout()
plt.savefig("visualizaciones/01_aprobado_vs_ejecutado.png", dpi=150)
plt.close()

# 2. Ejecucion por fuente de financiamiento
# el % se calcula con las sumas, no promediando pct_ejecucion
fuente = df.groupby("fuente_de_financiamiento_nombre")[["presupuesto_vigente", "ejecucion_acumulada"]].sum()
fuente = fuente[fuente["presupuesto_vigente"] > 0]
fuente["pct_ejecucion"] = (fuente["ejecucion_acumulada"] / fuente["presupuesto_vigente"] * 100).round(2)
fuente = fuente.sort_values("pct_ejecucion", ascending=False)
print("Ejecucion por fuente de financiamiento:")
print(fuente)
print()

plt.figure(figsize=(9, 4))
ax = sns.barplot(x=fuente["pct_ejecucion"], y=fuente.index, color="#2a6fb0")
ax.bar_label(ax.containers[0], fmt="%.0f%%", padding=3)
plt.xlim(0, 100)
plt.axvline(ESPERADO, color="black", linestyle="--", label="Esperado a octubre (83%)")
plt.title("Ejecución por fuente de financiamiento")
plt.xlabel("% ejecutado del presupuesto vigente")
plt.ylabel("")
plt.legend(loc="lower right")
plt.tight_layout()
plt.savefig("visualizaciones/02_ejecucion_por_fuente.png", dpi=150)
plt.close()

# 3. Fondos nacionales vs externos
origen = df.groupby("origen_fondos")[["presupuesto_vigente", "ejecucion_acumulada"]].sum()
origen["pct_ejecucion"] = (origen["ejecucion_acumulada"] / origen["presupuesto_vigente"] * 100).round(2)
print("Ejecucion nacional vs externo:")
print(origen)
print()

plt.figure(figsize=(6, 4))
ax = sns.barplot(x=origen.index, y=origen["pct_ejecucion"], color="#2a6fb0")
ax.bar_label(ax.containers[0], fmt="%.0f%%", padding=3)
plt.ylim(0, 110)
plt.axhline(ESPERADO, color="black", linestyle="--", label="Esperado a octubre (83%)")
plt.title("Ejecución: fondos nacionales vs. externos")
plt.ylabel("% ejecutado del presupuesto vigente")
plt.xlabel("")
plt.legend(loc="upper right")
plt.tight_layout()
plt.savefig("visualizaciones/03_nacional_vs_externo.png", dpi=150)
plt.close()

# 4. Las 10 instituciones con mas presupuesto
inst = df.groupby("institucion_nombre")[["presupuesto_vigente", "ejecucion_acumulada"]].sum()
inst["pct_ejecucion"] = (inst["ejecucion_acumulada"] / inst["presupuesto_vigente"] * 100).round(2)
inst = inst.sort_values("presupuesto_vigente", ascending=False).head(10)
print("Top 10 instituciones por presupuesto:")
print(inst)

concentracion = inst["presupuesto_vigente"].head(2).sum() / vigente * 100
print(f"Las 2 instituciones mas grandes tienen el {concentracion:.1f}% del presupuesto vigente")
print()

plt.figure(figsize=(10, 7))
ax = sns.barplot(x=inst["pct_ejecucion"], y=inst.index.str.title().str.wrap(40), color="#2a6fb0")
ax.bar_label(ax.containers[0], fmt="%.0f%%", padding=3)
plt.xlim(0, 100)
plt.axvline(ESPERADO, color="black", linestyle="--", label="Esperado a octubre (83%)")
plt.title("Ejecución de las 10 instituciones con más presupuesto")
plt.xlabel("% ejecutado del presupuesto vigente")
plt.ylabel("")
plt.legend(loc="lower right")
plt.tight_layout()
plt.savefig("visualizaciones/04_ejecucion_por_institucion.png", dpi=150)
plt.close()

# 5. En que se gasto, por tipo de gasto
tipo = df.groupby("grupo_de_objeto_nombre")["ejecucion_acumulada"].sum() / 1e6
tipo = tipo[tipo > 0].sort_values(ascending=False)
print("Ejecutado por tipo de gasto (millones de lempiras):")
print(tipo.round(2))

plt.figure(figsize=(9, 4))
ax = sns.barplot(x=tipo.values, y=tipo.index.str.capitalize(), color="#2a6fb0")
ax.bar_label(ax.containers[0], fmt="{:,.0f}", padding=3)
plt.title("¿En qué se gastó? Ejecutado por tipo de gasto")
plt.xlabel("Millones de lempiras")
plt.ylabel("")
plt.tight_layout()
plt.savefig("visualizaciones/05_ejecutado_por_tipo_gasto.png", dpi=150)
plt.close()

print()
print("Graficos guardados en la carpeta visualizaciones")