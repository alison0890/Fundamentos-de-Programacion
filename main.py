
import random
import re
import unicodedata
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# =========================================================
# 1. CONFIGURACIÓN GENERAL
# =========================================================

st.set_page_config(
    page_title="Dashboard de estudiantes",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Paleta de colores institucional
VINO = "#7C0E44"
ROSA = "#AA5E7A"
ROSA_CLARO = "#D49A9A"
CREMA = "#F2DACE"
FONDO = "#FAF7F5"
TEXTO = "#34252D"
GRIS = "#756B70"

PALETA = [VINO, ROSA, ROSA_CLARO, CREMA]


# =========================================================
# 2. ESTILOS VISUALES
# =========================================================

st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'DM Sans', sans-serif;
        color: {TEXTO};
    }}

    .stApp {{
        background: {FONDO};
    }}

    [data-testid="stSidebar"] {{
        background: #F4E8E8;
        border-right: 1px solid #E8D6D8;
    }}

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3 {{
        color: {VINO};
        font-family: 'Manrope', sans-serif;
    }}

    .hero {{
        background: linear-gradient(
            115deg,
            {VINO} 0%,
            {ROSA} 68%,
            {ROSA_CLARO} 100%
        );
        padding: 28px 32px;
        border-radius: 18px;
        color: white;
        margin-bottom: 22px;
        box-shadow: 0 8px 24px rgba(124, 14, 68, 0.14);
    }}

    .hero h1 {{
        color: white;
        font-family: 'Manrope', sans-serif;
        font-size: 30px;
        font-weight: 800;
        margin: 0 0 6px 0;
    }}

    .hero p {{
        color: #F9EDEF;
        margin: 0;
        font-size: 14px;
    }}

    .section-title {{
        color: {VINO};
        font-family: 'Manrope', sans-serif;
        font-size: 21px;
        font-weight: 800;
        margin: 8px 0 4px 0;
    }}

    .section-description {{
        color: {GRIS};
        font-size: 13px;
        margin-bottom: 14px;
    }}

    .insight {{
        background: white;
        border: 1px solid #EADBDD;
        border-left: 5px solid {ROSA};
        border-radius: 12px;
        padding: 13px 16px;
        margin: 8px 0 18px 0;
        color: {TEXTO};
        font-size: 14px;
        line-height: 1.55;
    }}

    div[data-testid="stMetric"] {{
        background: white;
        border: 1px solid #EADBDD;
        padding: 16px 18px;
        border-radius: 14px;
        box-shadow: 0 3px 12px rgba(55, 30, 42, 0.04);
    }}

    div[data-testid="stMetric"] label {{
        color: {GRIS};
        font-weight: 600;
    }}

    div[data-testid="stMetric"] [data-testid="stMetricValue"] {{
        color: {VINO};
        font-family: 'Manrope', sans-serif;
        font-weight: 800;
    }}

    .stTabs [data-baseweb="tab-list"] {{
        gap: 8px;
        background: #F0E4E5;
        padding: 7px;
        border-radius: 12px;
    }}

    .stTabs [data-baseweb="tab"] {{
        height: 42px;
        border-radius: 8px;
        color: {VINO};
        font-weight: 700;
        padding: 0 18px;
    }}

    .stTabs [aria-selected="true"] {{
        background: {VINO};
        color: white !important;
    }}

    .stButton button {{
        background: {VINO};
        color: white;
        border: 0;
        border-radius: 9px;
        font-weight: 600;
    }}

    .stButton button:hover {{
        background: {ROSA};
        color: white;
        border: 0;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# 3. CARGA DEL ARCHIVO CSV
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

ruta = (
    BASE_DIR
    / "database"
    / "Estudiantes_Matriculados_en_Programas_Académicos_-_Institución_Universitaria_Colegio_Mayor_de_Antioquia_20261126.csv"
)

try:
    try:
        df = pd.read_csv(
            ruta,
            encoding="utf-8-sig",
            sep=None,
            engine="python"
        )

    except UnicodeDecodeError:
        df = pd.read_csv(
            ruta,
            encoding="cp1252",
            sep=None,
            engine="python"
        )

except FileNotFoundError:
    st.error(f"No se encontró el archivo CSV en esta ruta: {ruta}")
    st.info(
        "Verifica que exista la carpeta 'database' junto a main.py "
        "y que el CSV tenga ese nombre."
    )
    st.stop()

except Exception as error:
    st.error(f"No fue posible leer el archivo: {error}")
    st.stop()


# Limpiar nombres de columnas
df.columns = df.columns.astype(str).str.strip()

# Limpiar espacios en los valores de texto
for columna in df.select_dtypes(include=["object"]).columns:
    df[columna] = df[columna].str.strip()


# =========================================================
# 4. IDENTIFICACIÓN DE COLUMNAS
# =========================================================

def normalizar(texto):

    texto = unicodedata.normalize("NFKD", str(texto))

    texto = "".join(
        c for c in texto
        if not unicodedata.combining(c)
    )

    texto = texto.upper()

    return re.sub(
        r"[^A-Z0-9]+",
        " ",
        texto
    ).strip()


columnas_normalizadas = {
    normalizar(col): col
    for col in df.columns
}


# Solo se utilizarán estas tres categorías.
# Municipio y Semestre fueron eliminados.

alias = {

    "TIPO INSCRIPCION": [
        "TIPO INSCRIPCION",
        "TIPO DE INSCRIPCION",
    ],

    "PROGRAMA": [
        "PROGRAMA",
        "PROGRAMA ACADEMICO",
        "NOMBRE PROGRAMA",
    ],

    "SEXO BIOLOGICO": [
        "SEXO BIOLOGICO",
        "SEXO",
    ],

}


filtros = {}

for nombre, alternativas in alias.items():

    encontrada = next(
        (
            columnas_normalizadas[normalizar(alternativa)]
            for alternativa in alternativas
            if normalizar(alternativa) in columnas_normalizadas
        ),
        None,
    )

    if encontrada is None:

        st.error(
            f"No se encontró la columna correspondiente a: {nombre}."
        )

        st.write(
            "Columnas disponibles:",
            df.columns.tolist()
        )

        st.stop()

    filtros[nombre] = encontrada


# =========================================================
# 5. FUNCIÓN PARA APLICAR LOS FILTROS
# =========================================================

def obtener_datos_filtrados(
    data,
    selecciones,
    excluir=None
):

    resultado = data

    for nombre, columna in filtros.items():

        if nombre == excluir:
            continue

        seleccion = selecciones.get(nombre, [])

        if seleccion:

            resultado = resultado[
                resultado[columna].isin(seleccion)
            ]

    return resultado


# =========================================================
# 6. INICIALIZAR SESSION STATE
# =========================================================

for nombre in filtros:

    key = f"filtro_{nombre}"

    if key not in st.session_state:

        st.session_state[key] = []


# =========================================================
# 7. BARRA LATERAL Y FILTROS
# =========================================================

with st.sidebar:

    st.markdown("## 🔎 Panel de filtros")

    st.caption(
        "Selecciona una o varias opciones. "
        "Los filtros se relacionan entre sí."
    )

    selecciones = {
        nombre: st.session_state[f"filtro_{nombre}"]
        for nombre in filtros
    }

    # Depurar selecciones que dejaron de estar disponibles

    cambio = True

    while cambio:

        cambio = False

        for nombre, columna in filtros.items():

            disponibles = obtener_datos_filtrados(
                df,
                selecciones,
                excluir=nombre
            )

            opciones = (
                disponibles[columna]
                .dropna()
                .unique()
                .tolist()
            )

            nuevas = [
                valor
                for valor in selecciones[nombre]
                if valor in opciones
            ]

            if nuevas != selecciones[nombre]:

                selecciones[nombre] = nuevas

                st.session_state[
                    f"filtro_{nombre}"
                ] = nuevas

                cambio = True


    # Crear los tres filtros

    for nombre, columna in filtros.items():

        disponibles = obtener_datos_filtrados(
            df,
            selecciones,
            excluir=nombre
        )

        opciones = sorted(
            disponibles[columna]
            .dropna()
            .unique()
            .tolist(),
            key=str
        )

        st.multiselect(
            nombre.title(),
            options=opciones,
            key=f"filtro_{nombre}",
            placeholder="Todas las opciones"
        )


    st.divider()

    # Botón para limpiar filtros

    if st.button(
        "↺ Limpiar filtros",
        use_container_width=True
    ):

        for nombre in filtros:

            st.session_state[
                f"filtro_{nombre}"
            ] = []

        st.rerun()


# =========================================================
# 8. APLICAR LOS FILTROS SELECCIONADOS
# =========================================================

selecciones_finales = {
    nombre: st.session_state[f"filtro_{nombre}"]
    for nombre in filtros
}

df_filtrado = obtener_datos_filtrados(
    df,
    selecciones_finales
)


# =========================================================
# 9. ENCABEZADO DEL DASHBOARD
# =========================================================

st.markdown(
    """
    <div class="hero">
        <h1>Dashboard de estudiantes matriculados</h1>
        <p>
            Institución Universitaria Colegio Mayor de Antioquia
            · Panel de análisis académico
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# 10. INDICADORES PRINCIPALES
# =========================================================

st.markdown(
    '<div class="section-title">Resumen general</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'Indicadores calculados según los filtros seleccionados.'
    '</div>',
    unsafe_allow_html=True
)


if df_filtrado.empty:

    st.warning(
        "No hay registros para la combinación de filtros seleccionada."
    )

    st.stop()


m1, m2, m3 = st.columns(3)

with m1:

    st.metric(
        "Estudiantes matriculados",
        f"{len(df_filtrado):,}"
    )


with m2:

    st.metric(
        "Programas académicos",
        f"{df_filtrado[filtros['PROGRAMA']].nunique():,}"
    )


with m3:

    st.metric(
        "Tipos de inscripción",
        f"{df_filtrado[filtros['TIPO INSCRIPCION']].nunique():,}"
    )


st.markdown("---")


# =========================================================
# 11. TEXTOS ALEATORIOS POR CATEGORÍA
# =========================================================

TEXTOS_CATEGORIA = {

    "TIPO INSCRIPCION": [

        "Esta vista permite explorar cómo se distribuyen los estudiantes según su modalidad o tipo de inscripción.",

        "La composición por tipo de inscripción ayuda a reconocer las principales vías de ingreso o vinculación académica.",

        "Consulta la participación de cada tipo de inscripción y observa cuáles concentran más estudiantes."

    ],

    "PROGRAMA": [

        "Esta distribución muestra cómo se concentra la matrícula entre los distintos programas académicos de la institución.",

        "Explora la participación de los programas y reconoce cuáles reúnen una mayor cantidad de estudiantes.",

        "La comparación entre programas permite identificar tendencias en la composición de la matrícula."

    ],

    "SEXO BIOLOGICO": [

        "Esta vista presenta la distribución de estudiantes según la categoría de sexo biológico registrada en la base de datos.",

        "Consulta la composición de la matrícula por sexo biológico a partir de los registros disponibles.",

        "La visualización resume la participación de cada categoría reportada en la información institucional."

    ],

}


# =========================================================
# 12. FUNCIÓN PARA CREAR GRÁFICOS PROFESIONALES
# =========================================================

def generar_grafico(
    data,
    nombre,
    columna,
    color
):

    # Agrupar registros por categoría

    datos_grafico = (

        data[columna]

        .fillna("Sin información")

        .astype(str)

        .value_counts()

        .rename_axis("Categoria")

        .reset_index(name="Estudiantes")

        .sort_values(
            "Estudiantes",
            ascending=True
        )

    )


    if datos_grafico.empty:

        st.info(
            "No hay información disponible para esta categoría."
        )

        return


    # Si hay muchos programas, mostrar los 15 principales
    # y agrupar el resto.

    if nombre == "Programa académico" and len(datos_grafico) > 15:

        otros = datos_grafico.iloc[:-15]["Estudiantes"].sum()

        datos_grafico = datos_grafico.tail(15).copy()

        datos_grafico.loc[len(datos_grafico)] = [
            "Otros programas",
            otros
        ]

        datos_grafico = datos_grafico.sort_values(
            "Estudiantes",
            ascending=True
        )


    # Crear gráfico

    fig = px.bar(

        datos_grafico,

        x="Estudiantes",

        y="Categoria",

        orientation="h",

        text="Estudiantes",

        color_discrete_sequence=[color]

    )


    # Personalizar barras

    fig.update_traces(

        textposition="outside",

        textfont=dict(
            size=12,
            color=TEXTO
        ),

        marker=dict(
            line=dict(
                color="rgba(124,14,68,0.12)",
                width=0.7
            )
        ),

        hovertemplate=(
            "<b>%{y}</b><br>"
            "Estudiantes: %{x:,}"
            "<extra></extra>"
        ),

        cliponaxis=False

    )


    # Personalizar diseño general

    fig.update_layout(

        height=max(
            390,
            min(650, 34 * len(datos_grafico) + 130)
        ),

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="rgba(0,0,0,0)",

        font=dict(
            family="DM Sans, sans-serif",
            color=TEXTO,
            size=12
        ),

        margin=dict(
            l=8,
            r=55,
            t=25,
            b=35
        ),

        showlegend=False,

        xaxis=dict(

            title="Número de estudiantes",

            showgrid=True,

            gridcolor="#EDE3E5",

            zeroline=False,

            showline=False,

            tickfont=dict(color=GRIS)

        ),

        yaxis=dict(

            title="",

            showgrid=False,

            showline=False,

            tickfont=dict(
                color=TEXTO,
                size=12
            ),

            automargin=True

        ),

        bargap=0.32

    )


    st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False}
    )


# =========================================================
# 13. PESTAÑAS DEL DASHBOARD
# =========================================================

st.markdown(
    '<div class="section-title">Análisis por categorías</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'Selecciona una pestaña para consultar el detalle de cada dimensión.'
    '</div>',
    unsafe_allow_html=True
)


tab_tipo, tab_programa, tab_sexo = st.tabs(
    [
        "Tipo de inscripción",
        "Programa académico",
        "Sexo biológico"
    ]
)


# ---------------------------------------------------------
# PESTAÑA 1: TIPO DE INSCRIPCIÓN
# ---------------------------------------------------------

with tab_tipo:

    st.markdown("### Tipo de inscripción")

    texto = random.choice(
        TEXTOS_CATEGORIA["TIPO INSCRIPCION"]
    )

    st.markdown(
        f'<div class="insight">{texto}</div>',
        unsafe_allow_html=True
    )

    generar_grafico(
        df_filtrado,
        "Tipo de inscripción",
        filtros["TIPO INSCRIPCION"],
        VINO
    )


# ---------------------------------------------------------
# PESTAÑA 2: PROGRAMA ACADÉMICO
# ---------------------------------------------------------

with tab_programa:

    st.markdown("### Programa académico")

    texto = random.choice(
        TEXTOS_CATEGORIA["PROGRAMA"]
    )

    st.markdown(
        f'<div class="insight">{texto}</div>',
        unsafe_allow_html=True
    )

    generar_grafico(
        df_filtrado,
        "Programa académico",
        filtros["PROGRAMA"],
        ROSA
    )

    if df_filtrado[filtros["PROGRAMA"]].nunique() > 15:

        st.caption(
            "Se muestran los 15 programas con mayor matrícula; "
            "los demás se agrupan en 'Otros programas'."
        )


# ---------------------------------------------------------
# PESTAÑA 3: SEXO BIOLÓGICO
# ---------------------------------------------------------

with tab_sexo:

    st.markdown("### Sexo biológico")

    texto = random.choice(
        TEXTOS_CATEGORIA["SEXO BIOLOGICO"]
    )

    st.markdown(
        f'<div class="insight">{texto}</div>',
        unsafe_allow_html=True
    )

    generar_grafico(
        df_filtrado,
        "Sexo biológico",
        filtros["SEXO BIOLOGICO"],
        ROSA_CLARO
    )


# =========================================================
# 14. TABLA DE DATOS DESPLEGABLE
# =========================================================

with st.expander(
    "📋 Consultar tabla de datos",
    expanded=False
):

    st.caption(
        f"Registros visibles: {len(df_filtrado):,}"
    )

    st.dataframe(
        df_filtrado,
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# FIN DEL DASHBOARD
# =========================================================


