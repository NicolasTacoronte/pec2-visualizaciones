"""
PEC2 — Técnica 2: Radar Chart
Perfil climático comparado — 5 países (año 2020)
Dataset: Our World in Data — OWID CO₂ Dataset
Archivo de entrada: owid-co2-data.csv
Archivo de salida:  radar-chart.html
"""

import pandas as pd
import plotly.graph_objects as go

# ── 1. Cargar y filtrar datos ─────────────────────────────────────────────────
df = pd.read_csv("owid-co2-data.csv")

COUNTRIES = {
    "United States": "EE.UU.",
    "China":         "China",
    "Germany":       "Alemania",
    "Brazil":        "Brasil",
    "India":         "India",
}
COLORS = ["#E24B4A", "#378ADD", "#3fb950", "#ffa657", "#d2a8ff"]

COLS = [
    "co2_per_capita",      # CO₂ por persona
    "share_global_co2",    # % del total mundial
    "energy_per_capita",   # Energía consumida por persona
    "ghg_per_capita",      # Gases de efecto invernadero totales
    "methane_per_capita",  # Metano por persona
]

LABELS = [
    "CO₂/cápita (t)",
    "% emisiones globales",
    "Energía/cápita (GJ)",
    "GHG/cápita (t)",
    "Metano/cápita (t)",
]

sub = (
    df[df["country"].isin(COUNTRIES.keys()) & (df["year"] == 2020)]
    [["country"] + COLS]
    .dropna()
    .set_index("country")
)

# Normalizar cada eje a escala 0–100 respecto al máximo del grupo
sub_norm = sub.copy()
for col in COLS:
    sub_norm[col] = (sub[col] / sub[col].max() * 100).round(1)

# ── 2. Construir figura ───────────────────────────────────────────────────────
fig = go.Figure()

for (country_en, country_es), color in zip(COUNTRIES.items(), COLORS):
    if country_en not in sub_norm.index:
        continue
    values_norm = sub_norm.loc[country_en, COLS].tolist()
    values_real = sub.loc[country_en, COLS].tolist()

    # Cerrar el polígono repitiendo el primer punto
    values_norm_closed = values_norm + [values_norm[0]]
    labels_closed      = LABELS      + [LABELS[0]]

    # Texto de tooltip con valor real
    custom = [
        f"{LABELS[i]}: <b>{values_real[i]:.2f}</b>"
        for i in range(len(COLS))
    ] + [f"{LABELS[0]}: <b>{values_real[0]:.2f}</b>"]

    fig.add_trace(go.Scatterpolar(
        r=values_norm_closed,
        theta=labels_closed,
        fill="toself",
        name=country_es,
        line=dict(color=color, width=2),
        fillcolor=f"rgba({int(color[1:3],16)},{int(color[3:5],16)},{int(color[5:7],16)},0.13)",
        hovertemplate=(
            f"<b>{country_es}</b><br>"
            "%{customdata}<br>"
            "Índice normalizado: %{r:.1f}/100"
            "<extra></extra>"
        ),
        customdata=custom,
    ))

# ── 3. Estilo ─────────────────────────────────────────────────────────────────
fig.update_layout(
    polar=dict(
        bgcolor="#161b22",
        radialaxis=dict(
            visible=True,
            range=[0, 100],
            tickfont=dict(color="#7d8590", size=10),
            gridcolor="rgba(255,255,255,0.08)",
            linecolor="rgba(255,255,255,0.08)",
            ticksuffix="%",
            dtick=25,
        ),
        angularaxis=dict(
            tickfont=dict(color="#c9d1d9", size=12),
            gridcolor="rgba(255,255,255,0.08)",
            linecolor="rgba(255,255,255,0.08)",
        ),
    ),
    title=dict(
        text="Comparación de emisiones de los países más contaminantes (2020)<br>"
             "<sub>Valores normalizados 0–100 respecto al máximo del grupo · Fuente: OWID CO₂ Dataset (https://github.com/owid/co2-data)</sub>",
        font=dict(size=16, color="#e6edf3"),
        x=0.5,
        xanchor="center",
    ),
    paper_bgcolor="#0d1117",
    font=dict(family="monospace", color="#e6edf3"),
    legend=dict(
        bgcolor="rgba(22,27,34,0.85)",
        bordercolor="rgba(255,255,255,0.1)",
        borderwidth=1,
        font=dict(size=12, color="#e6edf3"),
        orientation="h",
        y=-0.12,
        x=0.5,
        xanchor="center",
    ),
    margin=dict(t=100, b=80, l=60, r=60),
)

# ── 4. Exportar ───────────────────────────────────────────────────────────────
fig.write_html(
    "radar-chart.html",
    include_plotlyjs="cdn",
    full_html=True,
    config={"displayModeBar": False},
)
print("✓ Generado: radar-chart.html")