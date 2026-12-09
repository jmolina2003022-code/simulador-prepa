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

RADIO_KM = 5
ROJO = "#d62728"
AZUL = "#1f77b4"

lejos = localidades[localidades["km_prepa"] > RADIO_KM][["lat", "lon"]].copy()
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
