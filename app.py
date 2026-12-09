import pandas as pd
import numpy as np
import streamlit as st

st.set_page_config(page_title="Simulador de preparatorias", layout="wide")
st.title("¿Dónde pongo la próxima preparatoria?")


@st.cache_data
def cargar_datos():
    localidades = pd.read_csv("localidades_yucatan.csv", encoding="utf-8")
    prepas = pd.read_csv("preparatorias_yucatan.csv", encoding="utf-8")
    return localidades, prepas


def haversine_km(lat1, lon1, lat2, lon2):
    """Distancia en línea recta sobre la Tierra, en km (fórmula de haversine)."""
    r = 6371.0
    lat1, lon1, lat2, lon2 = map(np.radians, (lat1, lon1, lat2, lon2))
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))


localidades, prepas = cargar_datos()

ROJO = "#d62728"
AZUL = "#1f77b4"
VERDE = "#2ca02c"
AMARILLO = "#ffd700"

RADIO_KM = st.slider(
    "Una prepa queda lejos a partir de (km)", min_value=1, max_value=20, value=5
)

# Candidatas: localidades de 200 habitantes o más
candidatas = localidades[localidades["poblacion"] >= 200].copy()
candidatas["etiqueta"] = candidatas["localidad"] + ", " + candidatas["municipio"]
candidatas = candidatas.sort_values("etiqueta")

indice_elegido = st.selectbox(
    "¿Dónde colocas la prepa nueva? (localidades de 200 habitantes o más)",
    options=candidatas.index,
    format_func=lambda i: candidatas.at[i, "etiqueta"],
)
nueva = candidatas.loc[indice_elegido]

# Distancia de cada localidad a la prepa nueva; la nueva distancia es la menor
km_a_nueva = haversine_km(
    localidades["lat"], localidades["lon"], nueva["lat"], nueva["lon"]
)
km_nueva = np.minimum(localidades["km_prepa"], km_a_nueva)

lejos_hoy = localidades["km_prepa"] > RADIO_KM
lejos_despues = km_nueva > RADIO_KM
acercadas = lejos_hoy & ~lejos_despues

jovenes_hoy = int(localidades.loc[lejos_hoy, "jovenes_15a17"].sum())
jovenes_despues = int(localidades.loc[lejos_despues, "jovenes_15a17"].sum())
jovenes_acercados = jovenes_hoy - jovenes_despues

c1, c2, c3 = st.columns(3)
c1.metric(f"Jóvenes lejos hoy (> {RADIO_KM} km)", f"{jovenes_hoy:,}")
c2.metric(
    "Jóvenes lejos con la prepa nueva",
    f"{jovenes_despues:,}",
    delta=f"{-jovenes_acercados:,}",
    delta_color="inverse",
)
c3.metric("Jóvenes que acercaste", f"{jovenes_acercados:,}")


def capa(df, color, tamano=300):
    puntos = df[["lat", "lon"]].copy()
    puntos["color"] = color
    puntos["tamano"] = tamano
    return puntos


siguen_lejos = capa(localidades[lejos_despues], ROJO)
verdes = capa(localidades[acercadas], VERDE)
azules = capa(prepas, AZUL)
amarilla = capa(pd.DataFrame([nueva]), AMARILLO, tamano=1500)

mapa = pd.concat([siguen_lejos, verdes, azules, amarilla], ignore_index=True)
st.map(mapa, latitude="lat", longitude="lon", color="color", size="tamano")

st.caption(
    f"🔴 Siguen a más de {RADIO_KM} km ({len(siguen_lejos):,})  ·  "
    f"🟢 Localidades que acercaste ({len(verdes):,})  ·  "
    f"🔵 Preparatorias actuales ({len(azules):,})  ·  "
    f"🟡 Prepa nueva: {nueva['etiqueta']}"
)
