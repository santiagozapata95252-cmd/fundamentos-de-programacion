
import streamlit as st
import pandas as pd
import plotly.express as px
import random

# ==========================================
# CONFIGURACIÓN
# ==========================================

st.set_page_config(
    page_title="Dashboard de Matrículas",
    page_icon="🎓",
    layout="wide"
)

# PALETA DE COLORES
COLORES = [
    "#F4BAA3",
    "#F4F0E2",
    "#A6C8E2",
    "#619DC6"
]

FONDO = "#F7F9FC"
TEXTO = "#263746"
AZUL = "#619DC6"

# ==========================================
# ESTILOS CSS
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #F7F9FC;
}

[data-testid="stSidebar"] {
    background-color: #F4F0E2;
}

h1 {
    color: #263746;
    font-weight: 800;
}

h2, h3 {
    color: #263746;
    font-weight: 700;
}

p {
    color: #536575;
}

[data-testid="stMetric"] {
    background-color: white;
    padding: 22px;
    border-radius: 14px;
    border-left: 5px solid #619DC6;
    box-shadow: 0 3px 12px rgba(0,0,0,0.05);
}

[data-testid="stMetricValue"] {
    color: #619DC6;
    font-weight: 800;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 12px;
}

.stTabs [data-baseweb="tab"] {
    background-color: #F4F0E2;
    border-radius: 10px 10px 0 0;
    padding: 12px 22px;
    color: #263746;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    background-color: #619DC6 !important;
    color: white !important;
}

div[data-testid="stPlotlyChart"] {
    background-color: white;
    border-radius: 15px;
    padding: 12px;
    box-shadow: 0 3px 12px rgba(0,0,0,0.04);
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# CARGA DE DATOS
# ==========================================

ruta = "Estudiantes_Matriculados_en_Programas_Académicos_-_Institución_Universitaria_Colegio_Mayor_de_Antioquia_20261126.csv"

df = pd.read_csv(ruta)

df.columns = df.columns.str.strip()

# Columnas de análisis
columnas = [
    "TIPO INSCRIPCION",
    "PROGRAMA",
    "SEXO BIOLOGICO"
]

for col in columnas:
    df[col] = df[col].fillna("Sin información").astype(str).str.strip()

# ==========================================
# ENCABEZADO
# ==========================================

st.markdown("""
# 🎓 Dashboard de estudiantes matriculados

### Institución Universitaria Colegio Mayor de Antioquia

Análisis estadístico e interactivo de la población estudiantil.
""")

st.markdown("---")

# ==========================================
# FILTROS ENTRELAZADOS
# ==========================================

filtros = {}

with st.sidebar:

    st.markdown("## 🔎 Panel de filtros")
    st.caption("Selecciona las categorías para explorar los datos.")

    for columna in columnas:

        df_opciones = df.copy()

        for col_anterior, valor in filtros.items():

            if valor != "Todas":
                df_opciones = df_opciones[
                    df_opciones[col_anterior] == valor
                ]

        opciones = sorted(
            df_opciones[columna].unique().tolist()
        )

        seleccion = st.selectbox(
            columna,
            ["Todas"] + opciones,
            key=f"filtro_{columna}"
        )

        filtros[columna] = seleccion

    st.markdown("---")

    if st.button("🔄 Restablecer filtros", use_container_width=True):
        for columna in columnas:
            st.session_state[f"filtro_{columna}"] = "Todas"
        st.rerun()

# Aplicar filtros
df_filtrado = df.copy()

for columna, valor in filtros.items():

    if valor != "Todas":
        df_filtrado = df_filtrado[
            df_filtrado[columna] == valor
        ]

# ==========================================
# FUNCIONES DE GRÁFICOS
# ==========================================

def configurar_grafico(fig):

    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(
            family="Arial",
            color=TEXTO,
            size=12
        ),
        title=dict(
            font=dict(size=18, color=TEXTO),
            x=0.02
        ),
        margin=dict(l=35, r=35, t=65, b=40),
        showlegend=False,
        xaxis=dict(
            showgrid=False,
            zeroline=False
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#EDF1F5",
            zeroline=False
        )
    )

    return fig


def grafico_barras(datos, columna, titulo, horizontal=False):

    conteo = (
        datos[columna]
        .value_counts()
        .reset_index()
    )

    conteo.columns = [columna, "TOTAL"]

    conteo = conteo.sort_values(
        "TOTAL",
        ascending=True if horizontal else False
    )

    fig = px.bar(
        conteo,
        x="TOTAL" if horizontal else columna,
        y=columna if horizontal else "TOTAL",
        orientation="h" if horizontal else "v",
        color="TOTAL",
        color_continuous_scale=[
            "#F4F0E2",
            "#A6C8E2",
            "#619DC6"
        ],
        text="TOTAL"
    )

    fig.update_traces(
        textposition="outside",
        marker_line_width=0,
        hovertemplate="<b>%{y}</b><br>Total: %{x}<extra></extra>"
        if horizontal else
        "<b>%{x}</b><br>Total: %{y}<extra></extra>"
    )

    fig.update_layout(
        title=titulo,
        coloraxis_showscale=False
    )

    if horizontal:
        fig.update_layout(
            height=max(420, len(conteo) * 32),
            yaxis=dict(
                title=None,
                automargin=True
            ),
            xaxis=dict(title="Número de estudiantes")
        )
    else:
        fig.update_layout(
            xaxis_title=None,
            yaxis_title="Número de estudiantes"
        )

    return configurar_grafico(fig)


def grafico_dona(datos, columna, titulo):

    conteo = datos[columna].value_counts().reset_index()
    conteo.columns = [columna, "TOTAL"]

    fig = px.pie(
        conteo,
        names=columna,
        values="TOTAL",
        hole=0.62,
        color_discrete_sequence=COLORES
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hole=0.62,
        marker=dict(
            line=dict(color="white", width=3)
        ),
        hovertemplate="<b>%{label}</b><br>Estudiantes: %{value}<br>Porcentaje: %{percent}<extra></extra>"
    )

    fig.update_layout(
        title=titulo,
        showlegend=True,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.2,
            xanchor="center",
            x=0.5
        ),
        height=480
    )

    return configurar_grafico(fig)


# ==========================================
# INDICADORES GENERALES
# ==========================================

st.markdown("## 📊 Resumen general")

c1, c2, c3 = st.columns(3)

with c1:
    st.metric(
        "Total de estudiantes",
        f"{len(df_filtrado):,}"
    )

with c2:
    st.metric(
        "Programas académicos",
        df_filtrado["PROGRAMA"].nunique()
    )

with c3:
    st.metric(
        "Tipos de inscripción",
        df_filtrado["TIPO INSCRIPCION"].nunique()
    )

st.markdown("---")

# ==========================================
# TEXTOS ALEATORIOS
# ==========================================

textos = {
    "inscripcion": [
        "Cada tipo de inscripción representa una modalidad de ingreso y una oportunidad de formación académica.",
        "Conocer las modalidades de inscripción permite comprender la composición de la población estudiantil.",
        "El análisis de las inscripciones facilita la identificación de las dinámicas de acceso a la educación superior."
    ],

    "programa": [
        "La diversidad de programas refleja la oferta académica y las diferentes áreas de conocimiento de la institución.",
        "La distribución por programas permite identificar las preferencias y tendencias de formación de los estudiantes.",
        "Cada programa académico representa una oportunidad para desarrollar capacidades y competencias profesionales."
    ],

    "sexo": [
        "La distribución por sexo biológico permite observar la composición demográfica de la población matriculada.",
        "El análisis de esta variable aporta información descriptiva sobre las características de los estudiantes.",
        "Conocer la composición de la población estudiantil contribuye a comprender mejor su diversidad."
    ]
}

# ==========================================
# PESTAÑAS
# ==========================================

tab1, tab2, tab3 = st.tabs([
    "📌 Tipo de inscripción",
    "🎓 Programa académico",
    "👥 Sexo biológico"
])

# ==========================================
# PESTAÑA 1
# ==========================================

with tab1:

    st.subheader("Análisis por tipo de inscripción")

    st.info(random.choice(textos["inscripcion"]))

    col1, col2 = st.columns([2, 1])

    with col1:
        fig = grafico_barras(
            df_filtrado,
            "TIPO INSCRIPCION",
            "Distribución de estudiantes por tipo de inscripción"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = grafico_dona(
            df_filtrado,
            "TIPO INSCRIPCION",
            "Participación porcentual"
        )
        st.plotly_chart(fig, use_container_width=True)

# ==========================================
# PESTAÑA 2
# ==========================================

with tab2:

    st.subheader("Análisis por programa académico")

    st.info(random.choice(textos["programa"]))

    fig = grafico_barras(
        df_filtrado,
        "PROGRAMA",
        "Estudiantes matriculados por programa",
        horizontal=True
    )

    st.plotly_chart(fig, use_container_width=True)

# ==========================================
# PESTAÑA 3
# ==========================================

with tab3:

    st.subheader("Análisis por sexo biológico")

    st.info(random.choice(textos["sexo"]))

    col1, col2 = st.columns([1, 1])

    with col1:
        fig = grafico_dona(
            df_filtrado,
            "SEXO BIOLOGICO",
            "Distribución por sexo biológico"
        )

        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig = grafico_barras(
            df_filtrado,
            "SEXO BIOLOGICO",
            "Cantidad de estudiantes por sexo biológico"
        )

        st.plotly_chart(fig, use_container_width=True)

# ==========================================
# PIE DE PÁGINA
# ==========================================

st.markdown("---")

st.caption(
    "Dashboard institucional de estudiantes matriculados | "
    "Visualización desarrollada con Streamlit, Pandas y Plotly."
)
