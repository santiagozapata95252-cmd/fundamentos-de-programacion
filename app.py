import streamlit as st
import pandas as pd
import plotly.express as px

# =====================================================
# 1. CONFIGURACIÓN DE PÁGINA
# =====================================================
st.set_page_config(
    page_title="Dashboard de análisis de concreto",
    page_icon="🧱",
    layout="wide",
    initial_sidebar_state="expanded"
)

COLORS = {
    "oscuro": "#0B132B",
    "marino": "#1C2541",
    "acero": "#3A506B",
    "turquesa": "#5BC0BE",
    "fondo": "#F5F6FA",
    "blanco": "#FFFFFF"
}

PALETA = [
    COLORS["oscuro"],
    COLORS["marino"],
    COLORS["acero"],
    COLORS["turquesa"]
]

# Traducción de nombres de columnas del CSV al español
TRADUCCION_COLUMNAS = {
    "cement": "Cemento",
    "slag": "Escoria de alto horno",
    "ash": "Ceniza volante",
    "water": "Agua",
    "superplastic": "Superplastificante",
    "coarseagg": "Agregado grueso",
    "fineagg": "Agregado fino",
    "age": "Edad",
    "strength": "Resistencia"
}

def traducir_col(col):
    return TRADUCCION_COLUMNAS.get(col.lower(), col.replace("_", " ").capitalize())

# =====================================================
# 2. ESTILOS CSS
# =====================================================
st.markdown(f"""
<style>
.stApp {{
    background-color: {COLORS["fondo"]};
}}

[data-testid="stSidebar"] {{
    background-color: {COLORS["oscuro"]};
}}

[data-testid="stSidebar"] * {{
    color: white !important;
}}

[data-testid="stSidebar"] [data-baseweb="select"] > div {{
    background-color: {COLORS["marino"]} !important;
    border-color: rgba(255,255,255,0.2) !important;
}}

[data-testid="stSidebar"] [data-baseweb="select"] * {{
    color: white !important;
}}

h1, h2, h3 {{
    color: {COLORS["oscuro"]};
    font-weight: 800;
}}

.kpi-card {{
    background: {COLORS["blanco"]};
    padding: 22px;
    border-radius: 14px;
    border-left: 5px solid {COLORS["turquesa"]};
    box-shadow: 0 3px 15px rgba(11,19,43,0.08);
    min-height: 115px;
}}

.kpi-title {{
    color: {COLORS["acero"]};
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}}

.kpi-value {{
    color: {COLORS["oscuro"]};
    font-size: 29px;
    font-weight: 800;
    margin-top: 8px;
}}

.descripcion {{
    background: #E8F4F4;
    border-left: 4px solid {COLORS["turquesa"]};
    padding: 14px 18px;
    border-radius: 8px;
    color: {COLORS["oscuro"]};
    font-size: 14px;
    margin: 12px 0 22px 0;
}}

div[data-testid="stTabs"] button {{
    font-weight: 700;
    color: {COLORS["oscuro"]};
}}

div[data-testid="stTabs"] button[aria-selected="true"] {{
    border-bottom: 3px solid {COLORS["turquesa"]};
}}
</style>
""", unsafe_allow_html=True)

# =====================================================
# 3. CARGAR DATOS
# =====================================================
@st.cache_data
def cargar_datos():
    ruta = "https://raw.githubusercontent.com/jorgevelez95252/Fundamentos-de-programaci-n/refs/heads/main/concreto.csv"
    df_crudo = pd.read_csv(ruta)
    df_crudo.columns = [c.strip() for c in df_crudo.columns]
    return df_crudo

df = cargar_datos()

cols_numericas = df.select_dtypes(include="number").columns.tolist()
if not cols_numericas:
    st.error("El conjunto de datos no contiene columnas numéricas.")
    st.stop()

col_objetivo = next((c for c in df.columns if c.lower() == "strength"), cols_numericas[-1])
col_edad = next((c for c in df.columns if c.lower() == "age"), None)

etiqueta_objetivo = traducir_col(col_objetivo)
etiqueta_edad = traducir_col(col_edad) if col_edad else "Edad"

# =====================================================
# 4. ENCABEZADO PRINCIPAL
# =====================================================
st.markdown(
    f"""
    <div style="
        background: linear-gradient(110deg, {COLORS["oscuro"]}, {COLORS["marino"]}, {COLORS["acero"]});
        padding: 32px 36px;
        border-radius: 16px;
        margin-bottom: 24px;
    ">
        <h1 style="color:white; margin:0; font-size:34px;">
            🧱 Dashboard de análisis de concreto
        </h1>
        <p style="color:#E0F2F1; font-size:15px; margin-top:8px; margin-bottom:0;">
            Exploración interactiva de mezclas, variables numéricas y comportamiento del material
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

# =====================================================
# 5. FILTROS LATERALES
# =====================================================
st.sidebar.markdown("## 🔎 FILTROS")

df_filtrado = df.copy()

if col_edad is not None:
    edades = sorted(df[col_edad].dropna().unique().tolist())
    edad_sel = st.sidebar.selectbox(
        f"Filtrar por {etiqueta_edad}",
        options=["Todas"] + edades,
        key="filtro_edad"
    )
    if edad_sel != "Todas":
        df_filtrado = df_filtrado[df_filtrado[col_edad] == edad_sel]

min_val = float(df[col_objetivo].min())
max_val = float(df[col_objetivo].max())
rango_sel = st.sidebar.slider(
    f"Rango de {etiqueta_objetivo}",
    min_value=round(min_val, 2),
    max_value=round(max_val, 2),
    value=(round(min_val, 2), round(max_val, 2)),
    key="filtro_rango"
)

df_filtrado = df_filtrado[
    (df_filtrado[col_objetivo] >= rango_sel[0]) &
    (df_filtrado[col_objetivo] <= rango_sel[1])
]

if st.sidebar.button("🔄 Limpiar filtros", use_container_width=True):
    if col_edad is not None:
        st.session_state["filtro_edad"] = "Todas"
    st.session_state["filtro_rango"] = (round(min_val, 2), round(max_val, 2))
    st.rerun()

if df_filtrado.empty:
    st.warning("No hay registros que cumplan con los filtros seleccionados.")
    st.stop()

# =====================================================
# 6. FUNCIONES AUXILIARES
# =====================================================
def tarjeta(titulo, valor, color):
    st.markdown(
        f"""
        <div class="kpi-card" style="border-left-color:{color};">
            <div class="kpi-title">{titulo}</div>
            <div class="kpi-value">{valor}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

def preparar_grafico(fig, altura=410):
    fig.update_layout(
        height=altura,
        paper_bgcolor=COLORS["blanco"],
        plot_bgcolor=COLORS["blanco"],
        font=dict(family="Arial", color=COLORS["oscuro"], size=12),
        margin=dict(l=25, r=25, t=45, b=25),
        hoverlabel=dict(bgcolor=COLORS["oscuro"], font_color="white")
    )
    fig.update_xaxes(showgrid=True, gridcolor="#E5E9F0", zeroline=False)
    fig.update_yaxes(showgrid=True, gridcolor="#E5E9F0", zeroline=False)
    return fig

# =====================================================
# 7. RESUMEN GENERAL (KPIs)
# =====================================================
st.markdown("## Resumen general")

k1, k2, k3 = st.columns(3)

with k1:
    tarjeta("REGISTROS / MUESTRAS", f"{len(df_filtrado):,}", COLORS["turquesa"])

with k2:
    tarjeta(f"PROMEDIO DE {etiqueta_objetivo.upper()}", f"{df_filtrado[col_objetivo].mean():.2f}", COLORS["acero"])

with k3:
    tarjeta(f"MÁXIMO DE {etiqueta_objetivo.upper()}", f"{df_filtrado[col_objetivo].max():.2f}", COLORS["marino"])

st.markdown("<br>", unsafe_allow_html=True)

# =====================================================
# 8. PESTAÑAS DE VISUALIZACIÓN
# =====================================================
tab1, tab2, tab3 = st.tabs([
    "📊 Distribución numérica",
    "🔗 Relación entre variables",
    "📋 Datos y columnas"
])

opciones_esp = [traducir_col(c) for c in cols_numericas]
mapa_a_orig = {traducir_col(c): c for c in cols_numericas}

# --- PESTAÑA 1: DISTRIBUCIÓN NUMÉRICA ---
with tab1:
    st.markdown("## Distribución de variables numéricas")
    st.markdown(
        '<div class="descripcion">💡 Permite observar la dispersión y concentración de los valores medidos en las muestras de concreto.</div>',
        unsafe_allow_html=True
    )

    idx_defecto = opciones_esp.index(etiqueta_objetivo) if etiqueta_objetivo in opciones_esp else 0
    var_dist_esp = st.selectbox(
        "Selecciona una variable numérica",
        options=opciones_esp,
        index=idx_defecto
    )
    var_dist = mapa_a_orig[var_dist_esp]

    c1, c2 = st.columns([1.3, 1])

    with c1:
        fig_hist = px.histogram(
            df_filtrado,
            x=var_dist,
            nbins=25,
            color_discrete_sequence=[COLORS["acero"]],
            title=f"Histograma de {var_dist_esp}",
            labels={var_dist: var_dist_esp}
        )
        fig_hist.update_traces(marker=dict(line=dict(color="white", width=1.2)))
        fig_hist.update_layout(yaxis_title="Cantidad de muestras")
        st.plotly_chart(preparar_grafico(fig_hist), use_container_width=True)

    with c2:
        fig_box = px.box(
            df_filtrado,
            y=var_dist,
            color_discrete_sequence=[COLORS["turquesa"]],
            title=f"Diagrama de caja de {var_dist_esp}",
            labels={var_dist: var_dist_esp}
        )
        st.plotly_chart(preparar_grafico(fig_box), use_container_width=True)

# --- PESTAÑA 2: RELACIÓN ENTRE VARIABLES ---
with tab2:
    st.markdown("## Relación entre variables")
    st.markdown(
        '<div class="descripcion">💡 Analiza cómo interactúan dos variables de la mezcla y qué nivel de correlación existe entre ellas.</div>',
        unsafe_allow_html=True
    )

    c_sel1, c_sel2 = st.columns(2)
    with c_sel1:
        x_var_esp = st.selectbox("Variable en eje X", options=opciones_esp, index=0)
    with c_sel2:
        default_y_idx = opciones_esp.index(etiqueta_objetivo) if etiqueta_objetivo in opciones_esp else min(1, len(opciones_esp) - 1)
        y_var_esp = st.selectbox("Variable en eje Y", options=opciones_esp, index=default_y_idx)

    x_var = mapa_a_orig[x_var_esp]
    y_var = mapa_a_orig[y_var_esp]

    c1, c2 = st.columns([1.25, 1])

    with c1:
        fig_sc = px.scatter(
            df_filtrado,
            x=x_var,
            y=y_var,
            color=col_objetivo,
            color_continuous_scale=PALETA,
            title=f"{x_var_esp} vs. {y_var_esp}",
            labels={
                x_var: x_var_esp,
                y_var: y_var_esp,
                col_objetivo: etiqueta_objetivo
            },
            opacity=0.85
        )
        st.plotly_chart(preparar_grafico(fig_sc), use_container_width=True)

    with c2:
        corr = df_filtrado[cols_numericas].rename(columns=mapa_a_orig._invert_ if False else {c: traducir_col(c) for c in cols_numericas}).corr()
        fig_hm = px.imshow(
            corr,
            text_auto=".2f",
            color_continuous_scale=[COLORS["oscuro"], "#FFFFFF", COLORS["turquesa"]],
            zmin=-1,
            zmax=1,
            title="Matriz de correlación"
        )
        st.plotly_chart(preparar_grafico(fig_hm), use_container_width=True)

# --- PESTAÑA 3: DATOS Y COLUMNAS ---
with tab3:
    st.markdown("## Datos y columnas")
    st.markdown(
        '<div class="descripcion">💡 Consulta la tabla filtrada, el resumen estadístico y descarga los datos resultantes.</div>',
        unsafe_allow_html=True
    )

    df_traducido = df_filtrado.rename(columns={c: traducir_col(c) for c in df_filtrado.columns})
    st.dataframe(df_traducido, use_container_width=True, height=340)

    st.download_button(
        label="⬇️ Descargar datos filtrados (CSV)",
        data=df_traducido.to_csv(index=False).encode("utf-8"),
        file_name="concreto_filtrado.csv",
        mime="text/csv"
    )

    st.markdown("### Resumen estadístico")
    cols_num_esp = [traducir_col(c) for c in cols_numericas]
    resumen = df_traducido[cols_num_esp].describe().T.rename(columns={
        "count": "Cantidad",
        "mean": "Promedio",
        "std": "Desv. estándar",
        "min": "Mínimo",
        "25%": "Percentil 25",
        "50%": "Mediana",
        "75%": "Percentil 75",
        "max": "Máximo"
    }).round(2)
    st.dataframe(resumen, use_container_width=True)