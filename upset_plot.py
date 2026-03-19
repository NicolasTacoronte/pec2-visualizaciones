import io, re, os, base64, gzip, urllib.request
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from upsetplot import UpSet, from_memberships

# 1. CONFIGURACIÓN Y COLORES
YEARS     = range(2010, 2023)
CACHE_DIR = "noaa_data"
os.makedirs(CACHE_DIR, exist_ok=True)

BG, SURF, TEXT, MUTE = "#0d1117", "#161b22", "#c9d1d9", "#7d8590"
BLUE = "#378ADD"
UNIFORM_BAR_COLOR = "#3FB950"
INACTIVE_DOT_COLOR = "#8b949e"   # gris para puntos que NO pertenecen

COLORS = {
    "Inundación":        "#378ADD",
    "Tornado":           "#bc8cff",
    "Sequía":            "#ffa657",
    "Ola de calor":      "#E24B4A",
    "Incendio forestal": "#ff7b72",
}

CATEGORY_MAP = {
    "Inundación":        ["Flood", "Flash Flood", "Coastal Flood", "Storm Surge/Tide", "Lakeshore Flood"],
    "Tornado":           ["Tornado", "Funnel Cloud", "Waterspout"],
    "Sequía":            ["Drought"],
    "Ola de calor":      ["Excessive Heat", "Heat"],
    "Incendio forestal": ["Wildfire", "Dense Smoke"],
}
TYPE_TO_CAT = {t: cat for cat, types in CATEGORY_MAP.items() for t in types}

# 2. CARGA O DESCARGA DE DATOS
def get_url(year):
    index = "https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/"
    try:
        with urllib.request.urlopen(index, timeout=15) as r:
            html = r.read().decode()
        m = re.search(rf"StormEvents_details-ftp_v1\.0_d{year}_c\d+\.csv\.gz", html)
        return index + m.group(0) if m else None
    except:
        return None

frames = []
print("Cargando datos NOAA (2010–2022)...")
for year in YEARS:
    path = os.path.join(CACHE_DIR, f"storm_{year}.csv.gz")
    if not os.path.exists(path):
        url = get_url(year)
        if url:
            urllib.request.urlretrieve(url, path)
    if os.path.exists(path):
        with gzip.open(path) as gz:
            df_y = pd.read_csv(gz, usecols=["STATE", "YEAR", "EVENT_TYPE"], low_memory=False)
        frames.append(df_y)

df = pd.concat(frames, ignore_index=True)

# 3. PROCESAMIENTO
df["category"] = df["EVENT_TYPE"].str.strip().map(TYPE_TO_CAT)
df_clean = df.dropna(subset=["category"]).copy()
df_clean["STATE"] = df_clean["STATE"].str.strip().str.title()

state_year_cats = (
    df_clean.groupby(["STATE", "YEAR"])["category"]
    .apply(lambda x: tuple(sorted(set(x))))
    .reset_index()
)

combo_counts = state_year_cats["category"].value_counts().sort_values(ascending=False)
combo_counts = combo_counts[combo_counts >= 2]

memberships = from_memberships([list(c) for c in combo_counts.index], data=combo_counts.values)

# 4. FIGURA
fig = plt.figure(figsize=(16, 8), facecolor=BG)

upset = UpSet(
    memberships,
    subset_size="auto",
    show_counts="%d",
    sort_by="cardinality",
    totals_plot_elements=5,
    facecolor=UNIFORM_BAR_COLOR,
    other_dots_color=INACTIVE_DOT_COLOR
)

axes_dict = upset.plot(fig)

if "intersections" in axes_dict:
    ax_int = axes_dict["intersections"]
    ax_int.set_ylabel("Número de combinaciones\nEstado×Año", color=TEXT, fontsize=8)
    ax_int.yaxis.label.set_color(TEXT)
    ax_int.tick_params(axis="y", colors=MUTE)

# Colorear solo los puntos activos según su categoría
if "matrix" in axes_dict:
    ax_matrix = axes_dict["matrix"]

    # Etiquetas y posiciones reales del eje Y
    yticklabels = [lbl.get_text() for lbl in ax_matrix.get_yticklabels()]
    yticks = ax_matrix.get_yticks()
    y_map = dict(zip(yticklabels, yticks))

    # Combinaciones en el orden visual del gráfico
    combos = list(combo_counts.index)

    # Posiciones X de las columnas de la matriz
    x_positions = range(len(combos))

    # Borrar lo que dibujó upsetplot en la matriz
    for coll in list(ax_matrix.collections):
        coll.remove()
    for line in list(ax_matrix.lines):
        line.remove()

    INACTIVE_DOT_COLOR = "#6e7681"
    LINE_COLOR = "#9aa4b2"   # neutro para unir los puntos activos

    # Redibujar columna a columna
    for x, combo in zip(x_positions, combos):
        combo_set = set(combo)

        # Dibujar todos los puntos inactivos en gris
        for cat in yticklabels:
            ax_matrix.scatter(
                x, y_map[cat],
                s=110,
                color=INACTIVE_DOT_COLOR,
                edgecolors=INACTIVE_DOT_COLOR,
                zorder=2
            )

        # Dibujar la línea vertical solo entre los activos
        active_cats = [cat for cat in yticklabels if cat in combo_set]
        active_y = [y_map[cat] for cat in active_cats]

        if len(active_y) >= 2:
            ax_matrix.plot(
                [x, x],
                [min(active_y), max(active_y)],
                color=LINE_COLOR,
                linewidth=2.5,
                zorder=3
            )

        # Dibujar encima los puntos activos con color por categoría
        for cat in active_cats:
            c = COLORS.get(cat, TEXT)
            ax_matrix.scatter(
                x, y_map[cat],
                s=110,
                color=c,
                edgecolors=c,
                zorder=4
            )
            
# 5. ESTILO FINAL
for ax_name, ax in axes_dict.items():
    ax.set_facecolor(BG)
    ax.tick_params(colors=MUTE, labelsize=9)
    for spine in ax.spines.values():
        spine.set_color((1, 1, 1, 0.08))

    if ax_name == "matrix":
        for lbl in ax.get_yticklabels():
            lbl.set_color(TEXT)
            lbl.set_fontweight("bold")

    if ax_name in ["intersections", "totals"]:
        for text in ax.texts:
            text.set_color(TEXT)
            text.set_fontweight("bold")

fig.suptitle(
    "Co-ocurrencia de desastres climáticos por Estado y año (2010-2022)",
    color=TEXT, fontsize=14, fontweight="bold", y=0.98
)

# 6. EXPORTAR HTML
buf = io.BytesIO()
plt.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor=BG)
buf.seek(0)
img_b64 = base64.b64encode(buf.read()).decode()
plt.close()

html_final = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>UpSet Plot — NOAA 2010-2022</title>
  <style>
    body {{ background: {BG}; color: {TEXT}; font-family: sans-serif; display: flex; flex-direction: column; align-items: center; padding: 40px; }}
    .card {{ background: {SURF}; border: 1px solid #30363d; border-radius: 12px; padding: 25px; max-width: 1200px; box-shadow: 0 10px 40px rgba(0,0,0,0.6); }}
    header {{ border-left: 4px solid {BLUE}; padding-left: 20px; margin-bottom: 25px; }}
    h1 {{ color: {BLUE}; margin: 0; font-size: 20px; }}
    p {{ color: {MUTE}; font-size: 13px; margin-top: 5px; }}
    img {{ width: 100%; height: auto; display: block; border-radius: 4px; }}
    footer {{ margin-top: 20px; font-size: 11px; color: {MUTE}; width: 100%; text-align: right; }}
  </style>
</head>
<body>
  <div class="card">
    <img src="data:image/png;base64,{img_b64}" alt="UpSet Plot">
    <footer>Fuente: NOAA Storm Events Database (ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/)</footer>
  </div>
</body>
</html>"""

with open("upset-plot.html", "w", encoding="utf-8") as f:
    f.write(html_final)

print("\n Proceso completado. Archivo generado: upset-plot.html")