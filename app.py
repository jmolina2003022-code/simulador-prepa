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


localidades, prepas = cargar_datos()

ROJO = "#d62728"
AZUL = "#1f77b4"

RADIO_KM = st.slider(
    "Una prepa queda lejos a partir de (km)", min_value=1, max_value=20, value=5
)

# Una localidad queda lejos si su prepa más cercana está a más del radio elegido
es_lejos = localidades["km_prepa"] > RADIO_KM
jovenes_lejos = int(localidades.loc[es_lejos, "jovenes_15a17"].sum())

st.metric(
    f"Jóvenes de 15 a 17 años que viven a más de {RADIO_KM} km de una prepa",
    f"{jovenes_lejos:,}",
)

lejos = localidades[es_lejos][["lat", "lon"]].copy()
lejos["color"] = ROJO
lejos["tamano"] = 300

puntos_prepas = prepas[["lat", "lon"]].copy()
puntos_prepas["color"] = AZUL
puntos_prepas["tamano"] = 300

mapa = pd.concat([lejos, puntos_prepas], ignore_index=True)
st.map(mapa, latitude="lat", longitude="lon", color="color", size="tamano")

st.caption(
    f"🔴 Localidades a más de {RADIO_KM} km de una preparatoria ({len(lejos):,})  ·  "
    f"🔵 Preparatorias ({len(puntos_prepas):,})"
)
