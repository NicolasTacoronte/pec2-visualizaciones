"""
PEC2 — Técnica 1: Line Chart
Anomalía de temperatura global, hemisferio norte y hemisferio sur (1880–2025)
Dataset: NASA GISS Surface Temperature Analysis — ZonAnn_Ts_dSST.csv
Fuente:  https://data.giss.nasa.gov/gistemp/
Archivo de entrada: ZonAnn_Ts_dSST.csv
Archivo de salida:  line-chart.html
"""

import pandas as pd
import plotly.graph_objects as go

# 1. Cargar datos
df = pd.read_csv("ZonAnn.Ts+dSST.csv")

# Columnas de interés
# Glob  = anomalía media global
# NHem  = hemisferio norte
# SHem  = hemisferio sur
# Valores en °C respecto a la media de referencia 1951–1980

SERIES = {
    "Glob": {
        "label": "Global",
        "color": "#E24B4A",
        "width": 3,
    },
    "NHem": {
        "label": "Hemisferio Norte",
        "color": "#378ADD",
        "width": 2,
    },
    "SHem": {
        "label": "Hemisferio Sur",
        "color": "#3fb950",
        "width": 2,
    },
}

# 2. Construir figura
fig = go.Figure()

for col, cfg in SERIES.items():
    data = df[["Year", col]].dropna().sort_values("Year")

    # Área rellena bajo la línea global para enfatizarla
    if col == "Glob":
        fig.add_trace(go.Scatter(
            x=data["Year"],
            y=data[col].round(2),
            mode="none",
            fill="tozeroy",
            fillcolor="rgba(226,75,74,0.08)",
            showlegend=False,
            hoverinfo="skip",
        ))

    fig.add_trace(go.Scatter(
        x=data["Year"],
        y=data[col].round(2),
        mode="lines",
        name=cfg["label"],
        line=dict(color=cfg["color"], width=cfg["width"]),
        hovertemplate=(
            f"<b>{cfg['label']}</b><br>"
            "Anomalía: %{y:+.2f} °C<extra></extra>"
        ),
    ))

# Línea de referencia en y=0
fig.add_hline(
    y=0,
    line_dash="dot",
    line_color="rgba(255,255,255,0.2)",
    line_width=1,
    annotation_text="Media 1951–1980",
    annotation_font_color="rgba(180,180,180,0.5)",
    annotation_font_size=10,
    annotation_position="bottom right",
)

# 3. Estilo
fig.update_layout(
    title=dict(
        text=(
            "Anomalía de temperatura superficial global (1880–2025)<br>"
            "<sub>Respecto a la media de referencia 1951–1980 · Fuente: NASA GISS Surface Temperature Analysis (https://data.giss.nasa.gov/gistemp/)</sub>"
        ),
        font=dict(size=16, color="#e6edf3"),
        x=0.04,
        xanchor="left",
    ),
    xaxis=dict(
        title="Año",
        tickfont=dict(color="#7d8590", size=11),
        gridcolor="rgba(255,255,255,0.05)",
        linecolor="rgba(255,255,255,0.1)",
        title_font=dict(color="#7d8590"),
        dtick=20,
    ),
    yaxis=dict(
        title="Anomalía de temperatura (°C)",
        tickfont=dict(color="#7d8590", size=11),
        gridcolor="rgba(255,255,255,0.05)",
        linecolor="rgba(255,255,255,0.1)",
        title_font=dict(color="#7d8590"),
        ticksuffix=" °C",
        zeroline=False,
    ),
    plot_bgcolor="#161b22",
    paper_bgcolor="#0d1117",
    font=dict(family="monospace", color="#e6edf3"),
    legend=dict(
        bgcolor="rgba(22,27,34,0.85)",
        bordercolor="rgba(255,255,255,0.1)",
        borderwidth=1,
        font=dict(size=12, color="#e6edf3"),
        orientation="h",
        x=0.04,
        y=0.97,
        xanchor="left",
        yanchor="top",
    ),
    hovermode="x unified",
    margin=dict(t=90, b=60, l=75, r=30),
)
# 4. Exportar
fig.write_html(
    "line-chart.html",
    include_plotlyjs="cdn",
    full_html=True,
    config={"displayModeBar": False},
)
print("Generado: line-chart.html")