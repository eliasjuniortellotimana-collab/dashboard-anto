import io
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st


# ============================================================
# CONFIGURACIÓN GENERAL
# ============================================================

st.set_page_config(
    page_title="Simulación Ebanistería Anto",
    page_icon="🪵",
    layout="wide"
)

st.title("Dashboard de Simulación - Ebanistería Anto")
st.caption("Simulación As-Is vs To-Be del indicador de eficiencia del trabajo")


# ============================================================
# DATOS BASE
# ============================================================

RITMOS_DEFAULT = [105, 100, 105, 95, 90]

MESES_DEFAULT = [
    "MAY", "JUN", "JUL", "AUG", "SEP", "OCT",
    "NOV", "DEC", "JAN", "FEB", "MAR", "APR"
]

UNIDADES_DEFAULT = [97, 102, 100, 96, 99, 101, 117, 120, 100, 101, 97, 101]
DIAS_DEFAULT = [25, 24, 26, 25, 24, 26, 24, 23, 24, 22, 25, 24]

HORAS_REALES_ASIS_DEFAULT = [1000, 960, 1040, 1000, 960, 1040, 960, 920, 960, 880, 1000, 960]
HORAS_REALES_TOBE_DEFAULT = [600, 576, 624, 600, 576, 624, 576, 552, 576, 528, 600, 576]


def tarea_detalle(nombre, ciclos, suplemento=19.0, complementario=60.0):
    return {
        "Actividad": nombre,
        "Modo cálculo": "Por ciclos",
        "C1 seg": ciclos[0],
        "C2 seg": ciclos[1],
        "C3 seg": ciclos[2],
        "C4 seg": ciclos[3],
        "C5 seg": ciclos[4],
        "R1 %": 105,
        "R2 %": 100,
        "R3 %": 105,
        "R4 %": 95,
        "R5 %": 90,
        "Suplemento %": suplemento,
        "Tiempo complementario seg": complementario,
        "USP directo min": np.nan
    }


def tarea_directa(nombre, usp_min):
    return {
        "Actividad": nombre,
        "Modo cálculo": "USP directo",
        "C1 seg": np.nan,
        "C2 seg": np.nan,
        "C3 seg": np.nan,
        "C4 seg": np.nan,
        "C5 seg": np.nan,
        "R1 %": 100,
        "R2 %": 100,
        "R3 %": 100,
        "R4 %": 100,
        "R5 %": 100,
        "Suplemento %": 19.0,
        "Tiempo complementario seg": 60.0,
        "USP directo min": usp_min
    }


def cargar_tareas_asis():
    tareas = [
        tarea_detalle("Revisar orden de producción", [190.5, 203.9, 193.7, 212.1, 224.4]),
        tarea_detalle("Seleccionar madera del almacén", [376.31, 406.72, 403.98, 433.67, 444.82]),
        tarea_detalle("Trasladar madera al área de corte", [188.15, 203.36, 201.99, 216.83, 222.41]),
        tarea_detalle("Realizar corte grueso de madera", [1175.61, 1273.11, 1264.29, 1355.27, 1390.07]),
        tarea_detalle("Realizar corte a medida de piezas", [940.49, 1018.49, 1011.43, 1084.21, 1112.05]),
        tarea_detalle("Identificar y marcar piezas", [329.17, 356.47, 353.99, 379.47, 389.22]),
        tarea_detalle("Aplicar tratamiento contra polillas y humedad", [321.12, 346.74, 349.29, 372.92, 391.12]),
        tarea_detalle("Secado del tratamiento", [0, 0, 0, 0, 0], suplemento=19.0, complementario=60.0),
        tarea_detalle("Realizar lijado grueso", [705.37, 763.87, 758.57, 813.16, 834.04]),
        tarea_detalle("Realizar lijado fino", [701.42, 758.78, 761.91, 801.62, 819.32]),
        tarea_detalle("Verificar superficie de las piezas", [188.15, 203.36, 201.99, 216.83, 222.41]),
        tarea_detalle("Repetir lijado si la superficie no es adecuada", [352.69, 381.93, 379.28, 406.58, 417.02]),
        tarea_detalle("Preparar y alinear piezas", [564.3, 611.09, 606.86, 650.53, 667.23]),
        tarea_detalle("Armar estructura del armario", [1645.86, 1782.35, 1770, 1897.37, 1946.1]),
        tarea_detalle("Realizar ajustes estructurales", [420.43, 516.31, 516.24, 522.31, 566.23]),
        tarea_detalle("Verificar estabilidad y medidas", [470.24, 509.24, 505.71, 542.11, 556.03]),
        tarea_detalle("Realizar ajuste o reproceso si estructura no es conforme", [611.32, 661.99, 657.43, 704.74, 722.84]),
        tarea_detalle("Aplicar sellador", [846.44, 916.78, 910.28, 975.8, 1000.86]),
        tarea_detalle("Secado del sellador", [0, 0, 0, 0, 0], suplemento=19.0, complementario=60.0),
        tarea_detalle("Realizar lijado suave intermedio", [705.37, 763.87, 758.57, 813.16, 834.04]),
        tarea_detalle("Aplicar barniz o pintura", [705.37, 763.87, 758.57, 813.16, 834.04]),
        tarea_detalle("Secado del acabado", [0, 0, 0, 0, 0], suplemento=19.0, complementario=60.0),
        tarea_detalle("Revisar acabado final", [376.31, 406.72, 403.98, 433.67, 444.82]),
        tarea_detalle("Realizar reproceso por lijado, barniz o ajuste", [940.49, 1018.49, 1011.43, 1084.21, 112.05]),
        tarea_detalle("Limpiar producto terminado", [376.31, 406.72, 403.98, 433.67, 444.82]),
        tarea_detalle("Trasladar a zona de despacho o almacén", [376.31, 406.72, 403.98, 433.67, 444.82]),
    ]
    return pd.DataFrame(tareas)


def cargar_tareas_tobe():
    tareas = [
        tarea_directa("Revisar orden de producción validada", 3.01),
        tarea_directa("Seleccionar madera clasificada del almacén", 6.96),
        tarea_directa("Trasladar madera al área de corte", 4.11),
        tarea_directa("Realizar corte grueso estandarizado", 19.15),
        tarea_directa("Realizar corte a medida con hoja de corte", 21.26),
        tarea_directa("Identificar y marcar piezas", 8.12),
        tarea_directa("Aplicar tratamiento", 8.09),
        tarea_directa("Realizar lijado grueso", 16.13),
        tarea_directa("Realizar lijado fino", 15.98),
        tarea_directa("Verificar superficie", 4.92),
        tarea_directa("Preparar y alinear piezas", 13.16),
        tarea_directa("Armar estructura con mesa, escuadras y prensas", 31.16),
        tarea_directa("Verificar estabilidad y medidas", 11.00),
        tarea_directa("Aplicar sellador", 9.03),
        tarea_directa("Realizar lijado suave intermedio", 19.00),
        tarea_directa("Aplicar barniz o pintura", 16.05),
        tarea_directa("Revisar acabado final", 16.05),
        tarea_directa("Limpiar producto terminado", 8.93),
        tarea_directa("Trasladar a zona de despacho", 8.95),
        tarea_directa("Liberar producto para entrega", 5.96),
    ]
    return pd.DataFrame(tareas)


def cargar_meses():
    return pd.DataFrame({
        "Mes": MESES_DEFAULT,
        "Unidades producidas": UNIDADES_DEFAULT,
        "Días trabajados": DIAS_DEFAULT,
        "Horas por día": [8] * 12,
        "Operarios As-Is": [5] * 12,
        "Operarios To-Be": [3] * 12,
        "Horas reales As-Is": HORAS_REALES_ASIS_DEFAULT,
        "Horas reales To-Be": HORAS_REALES_TOBE_DEFAULT,
    })


# ============================================================
# FUNCIONES DE CÁLCULO
# ============================================================

def calcular_tareas(df_tareas, excluir_secados=True):
    df = df_tareas.copy()

    resultados = []

    for _, row in df.iterrows():
        actividad = str(row["Actividad"])
        modo = str(row["Modo cálculo"])

        if excluir_secados and "secado" in actividad.lower():
            resultados.append({
                "USP calculado min": 0.0,
                "Tiempo normal promedio seg": 0.0,
                "Tiempo estándar promedio seg": 0.0,
                "Estado": "Secado excluido del USP laboral"
            })
            continue

        if modo == "USP directo":
            usp = float(row["USP directo min"]) if pd.notna(row["USP directo min"]) else 0.0
            resultados.append({
                "USP calculado min": usp,
                "Tiempo normal promedio seg": usp * 60,
                "Tiempo estándar promedio seg": usp * 60,
                "Estado": "USP directo"
            })
            continue

        ciclos = np.array([
            row["C1 seg"], row["C2 seg"], row["C3 seg"], row["C4 seg"], row["C5 seg"]
        ], dtype=float)

        ritmos = np.array([
            row["R1 %"], row["R2 %"], row["R3 %"], row["R4 %"], row["R5 %"]
        ], dtype=float)

        suplemento = float(row["Suplemento %"]) / 100
        complementario = float(row["Tiempo complementario seg"])

        tiempos_normales = ciclos * (ritmos / 100)
        tiempo_normal_prom = np.nanmean(tiempos_normales)

        tiempos_estandar = tiempos_normales * (1 + suplemento)
        tiempo_estandar_prom = np.nanmean(tiempos_estandar)

        usp_seg = tiempo_estandar_prom + complementario
        usp_min = usp_seg / 60

        resultados.append({
            "USP calculado min": usp_min,
            "Tiempo normal promedio seg": tiempo_normal_prom,
            "Tiempo estándar promedio seg": tiempo_estandar_prom,
            "Estado": "Calculado por ciclos"
        })

    df_resultado = pd.concat([df.reset_index(drop=True), pd.DataFrame(resultados)], axis=1)
    usp_total = df_resultado["USP calculado min"].sum()

    return df_resultado, usp_total


def calcular_indicador_mensual(df_meses, usp_asis, usp_tobe, meta, modo_horas):
    df = df_meses.copy()

    if modo_horas == "Automático por operarios × horas × días":
        df["Horas reales As-Is usadas"] = (
            df["Operarios As-Is"] * df["Horas por día"] * df["Días trabajados"]
        )
        df["Horas reales To-Be usadas"] = (
            df["Operarios To-Be"] * df["Horas por día"] * df["Días trabajados"]
        )
    else:
        df["Horas reales As-Is usadas"] = df["Horas reales As-Is"]
        df["Horas reales To-Be usadas"] = df["Horas reales To-Be"]

    df["Horas estándar As-Is"] = (usp_asis / 60) * df["Unidades producidas"]
    df["Horas estándar To-Be"] = (usp_tobe / 60) * df["Unidades producidas"]

    df["Eficiencia As-Is %"] = (
        df["Horas estándar As-Is"] / df["Horas reales As-Is usadas"] * 100
    )

    df["Eficiencia To-Be %"] = (
        df["Horas estándar To-Be"] / df["Horas reales To-Be usadas"] * 100
    )

    df["Meta %"] = meta
    df["Brecha As-Is %"] = meta - df["Eficiencia As-Is %"]
    df["Brecha To-Be %"] = meta - df["Eficiencia To-Be %"]

    return df


def resumen_deterministico(df_indicador):
    horas_std_asis = df_indicador["Horas estándar As-Is"].sum()
    horas_reales_asis = df_indicador["Horas reales As-Is usadas"].sum()

    horas_std_tobe = df_indicador["Horas estándar To-Be"].sum()
    horas_reales_tobe = df_indicador["Horas reales To-Be usadas"].sum()

    eficiencia_asis = horas_std_asis / horas_reales_asis * 100
    eficiencia_tobe = horas_std_tobe / horas_reales_tobe * 100

    return {
        "Horas estándar As-Is": horas_std_asis,
        "Horas reales As-Is": horas_reales_asis,
        "Eficiencia As-Is": eficiencia_asis,
        "Horas estándar To-Be": horas_std_tobe,
        "Horas reales To-Be": horas_reales_tobe,
        "Eficiencia To-Be": eficiencia_tobe,
        "Mejora pp": eficiencia_tobe - eficiencia_asis
    }


def simular_montecarlo(df_meses, usp_asis, usp_tobe, meta, iteraciones, cv_asis, cv_tobe, modo_horas):
    rng = np.random.default_rng(20260624)

    unidades = rng.choice(df_meses["Unidades producidas"], size=iteraciones, replace=True)
    dias = rng.choice(df_meses["Días trabajados"], size=iteraciones, replace=True)

    horas_dia = float(df_meses["Horas por día"].mean())
    op_asis = float(df_meses["Operarios As-Is"].mean())
    op_tobe = float(df_meses["Operarios To-Be"].mean())

    usp_asis_sim = rng.normal(usp_asis, usp_asis * cv_asis, size=iteraciones)
    usp_tobe_sim = rng.normal(usp_tobe, usp_tobe * cv_tobe, size=iteraciones)

    usp_asis_sim = np.clip(usp_asis_sim, usp_asis * 0.70, usp_asis * 1.35)
    usp_tobe_sim = np.clip(usp_tobe_sim, usp_tobe * 0.75, usp_tobe * 1.25)

    if modo_horas == "Automático por operarios × horas × días":
        horas_reales_asis = op_asis * horas_dia * dias
        horas_reales_tobe = op_tobe * horas_dia * dias
    else:
        horas_reales_asis = rng.choice(df_meses["Horas reales As-Is"], size=iteraciones, replace=True)
        horas_reales_tobe = rng.choice(df_meses["Horas reales To-Be"], size=iteraciones, replace=True)

    horas_std_asis = (usp_asis_sim / 60) * unidades
    horas_std_tobe = (usp_tobe_sim / 60) * unidades

    eficiencia_asis = horas_std_asis / horas_reales_asis * 100
    eficiencia_tobe = horas_std_tobe / horas_reales_tobe * 100

    df_sim = pd.DataFrame({
        "Iteración": np.arange(1, iteraciones + 1),
        "Unidades simuladas": unidades,
        "Días simulados": dias,
        "USP As-Is simulado": usp_asis_sim,
        "USP To-Be simulado": usp_tobe_sim,
        "Horas estándar As-Is": horas_std_asis,
        "Horas estándar To-Be": horas_std_tobe,
        "Horas reales As-Is": horas_reales_asis,
        "Horas reales To-Be": horas_reales_tobe,
        "Eficiencia As-Is %": eficiencia_asis,
        "Eficiencia To-Be %": eficiencia_tobe,
        "Cumple As-Is": eficiencia_asis >= meta,
        "Cumple To-Be": eficiencia_tobe >= meta,
    })

    return df_sim


def preparar_excel(df_tareas_asis, df_tareas_tobe, df_indicador, df_sim, resumen):
    salida = io.BytesIO()

    df_resumen = pd.DataFrame({
        "Indicador": [
            "USP As-Is min",
            "USP To-Be min",
            "Eficiencia As-Is %",
            "Eficiencia To-Be %",
            "Mejora puntos porcentuales",
            "Meta %",
            "Probabilidad cumplir As-Is %",
            "Probabilidad cumplir To-Be %"
        ],
        "Valor": [
            resumen["USP As-Is"],
            resumen["USP To-Be"],
            resumen["Eficiencia As-Is"],
            resumen["Eficiencia To-Be"],
            resumen["Mejora pp"],
            resumen["Meta"],
            resumen["Prob cumplir As-Is"],
            resumen["Prob cumplir To-Be"]
        ]
    })

    with pd.ExcelWriter(salida, engine="openpyxl") as writer:
        df_resumen.to_excel(writer, sheet_name="resumen", index=False)
        df_tareas_asis.to_excel(writer, sheet_name="tareas_asis", index=False)
        df_tareas_tobe.to_excel(writer, sheet_name="tareas_tobe", index=False)
        df_indicador.to_excel(writer, sheet_name="indicador_mensual", index=False)
        df_sim.to_excel(writer, sheet_name="montecarlo", index=False)

    salida.seek(0)
    return salida


# ============================================================
# PANEL LATERAL
# ============================================================

st.sidebar.header("Parámetros generales")

meta = st.sidebar.number_input(
    "Meta referencial de eficiencia (%)",
    min_value=0.0,
    max_value=100.0,
    value=70.0,
    step=1.0
)

modo_horas = st.sidebar.radio(
    "Cálculo de horas reales",
    [
        "Automático por operarios × horas × días",
        "Manual usando horas reales ingresadas"
    ]
)

excluir_secados = st.sidebar.checkbox(
    "Excluir secados del USP laboral",
    value=True,
    help="Se recomienda activarlo si el indicador mide trabajo directo del operario. Así se mantiene el USP As-Is cercano a 310.72 min."
)

iteraciones = st.sidebar.slider(
    "Iteraciones Monte Carlo",
    min_value=1000,
    max_value=50000,
    value=10000,
    step=1000
)

cv_asis = st.sidebar.slider(
    "Variabilidad As-Is",
    min_value=0.01,
    max_value=0.20,
    value=0.07,
    step=0.01
)

cv_tobe = st.sidebar.slider(
    "Variabilidad To-Be",
    min_value=0.01,
    max_value=0.20,
    value=0.035,
    step=0.005
)


# ============================================================
# DATOS EDITABLES
# ============================================================

tab1, tab2, tab3, tab4 = st.tabs([
    "1. Datos de tareas",
    "2. Datos mensuales",
    "3. Resultados",
    "4. Explicación"
])

with tab1:
    st.subheader("Estudio de tiempos por tareas")

    st.info(
        "Puedes editar tareas, ciclos, valoración, suplemento, tiempo complementario o usar USP directo. "
        "El sistema calcula automáticamente el USP total del As-Is y del To-Be."
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### As-Is")
        df_asis_edit = st.data_editor(
            cargar_tareas_asis(),
            num_rows="dynamic",
            use_container_width=True,
            key="editor_asis"
        )

    with col2:
        st.markdown("### To-Be")
        df_tobe_edit = st.data_editor(
            cargar_tareas_tobe(),
            num_rows="dynamic",
            use_container_width=True,
            key="editor_tobe"
        )

with tab2:
    st.subheader("Datos mensuales para calcular el indicador")

    df_meses_edit = st.data_editor(
        cargar_meses(),
        num_rows="dynamic",
        use_container_width=True,
        key="editor_meses"
    )

with tab3:
    st.subheader("Resultados de la simulación")

    if st.button("SIMULAR", type="primary", use_container_width=True):
        df_tareas_asis, usp_asis = calcular_tareas(df_asis_edit, excluir_secados)
        df_tareas_tobe, usp_tobe = calcular_tareas(df_tobe_edit, excluir_secados)

        df_indicador = calcular_indicador_mensual(
            df_meses_edit,
            usp_asis,
            usp_tobe,
            meta,
            modo_horas
        )

        resumen_det = resumen_deterministico(df_indicador)

        df_sim = simular_montecarlo(
            df_meses_edit,
            usp_asis,
            usp_tobe,
            meta,
            iteraciones,
            cv_asis,
            cv_tobe,
            modo_horas
        )

        prob_asis = df_sim["Cumple As-Is"].mean() * 100
        prob_tobe = df_sim["Cumple To-Be"].mean() * 100

        resumen = {
            "USP As-Is": usp_asis,
            "USP To-Be": usp_tobe,
            "Eficiencia As-Is": resumen_det["Eficiencia As-Is"],
            "Eficiencia To-Be": resumen_det["Eficiencia To-Be"],
            "Mejora pp": resumen_det["Mejora pp"],
            "Meta": meta,
            "Prob cumplir As-Is": prob_asis,
            "Prob cumplir To-Be": prob_tobe
        }

        m1, m2, m3, m4 = st.columns(4)

        m1.metric("USP As-Is", f"{usp_asis:.2f} min")
        m2.metric("USP To-Be", f"{usp_tobe:.2f} min")
        m3.metric("Eficiencia As-Is", f"{resumen_det['Eficiencia As-Is']:.2f}%")
        m4.metric("Eficiencia To-Be", f"{resumen_det['Eficiencia To-Be']:.2f}%")

        m5, m6, m7, m8 = st.columns(4)

        m5.metric("Meta", f"{meta:.2f}%")
        m6.metric("Mejora", f"{resumen_det['Mejora pp']:.2f} p.p.")
        m7.metric("Prob. cumplir As-Is", f"{prob_asis:.2f}%")
        m8.metric("Prob. cumplir To-Be", f"{prob_tobe:.2f}%")

        st.divider()

        st.markdown("### Indicador mensual")

        df_grafico = df_indicador[[
            "Mes",
            "Eficiencia As-Is %",
            "Eficiencia To-Be %",
            "Meta %"
        ]].melt(
            id_vars="Mes",
            var_name="Escenario",
            value_name="Eficiencia %"
        )

        fig_linea = px.line(
            df_grafico,
            x="Mes",
            y="Eficiencia %",
            color="Escenario",
            markers=True,
            title="Eficiencia mensual As-Is vs To-Be vs Meta"
        )

        st.plotly_chart(fig_linea, use_container_width=True)

        st.dataframe(df_indicador, use_container_width=True)

        st.markdown("### Simulación Monte Carlo")

        df_hist = pd.DataFrame({
            "As-Is": df_sim["Eficiencia As-Is %"],
            "To-Be": df_sim["Eficiencia To-Be %"]
        }).melt(
            var_name="Escenario",
            value_name="Eficiencia %"
        )

        fig_hist = px.histogram(
            df_hist,
            x="Eficiencia %",
            color="Escenario",
            nbins=50,
            barmode="overlay",
            title="Distribución simulada de eficiencia"
        )

        st.plotly_chart(fig_hist, use_container_width=True)

        fig_box = px.box(
            df_hist,
            x="Escenario",
            y="Eficiencia %",
            title="Boxplot de eficiencia simulada"
        )

        st.plotly_chart(fig_box, use_container_width=True)

        df_prob = pd.DataFrame({
            "Escenario": ["As-Is", "To-Be"],
            "Probabilidad de cumplir meta %": [prob_asis, prob_tobe]
        })

        fig_prob = px.bar(
            df_prob,
            x="Escenario",
            y="Probabilidad de cumplir meta %",
            title="Probabilidad de cumplir la meta"
        )

        st.plotly_chart(fig_prob, use_container_width=True)

        st.markdown("### Tareas calculadas")

        col_a, col_b = st.columns(2)

        with col_a:
            st.markdown("#### As-Is calculado")
            st.dataframe(df_tareas_asis, use_container_width=True)

        with col_b:
            st.markdown("#### To-Be calculado")
            st.dataframe(df_tareas_tobe, use_container_width=True)

        excel = preparar_excel(
            df_tareas_asis,
            df_tareas_tobe,
            df_indicador,
            df_sim,
            resumen
        )

        st.download_button(
            label="Descargar resultados en Excel",
            data=excel,
            file_name="simulacion_dashboard_ebanisteria_anto.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

        st.success("Simulación finalizada correctamente.")

with tab4:
    st.subheader("Cómo se calcula")

    st.markdown(
        """
        **1. Tiempo normalizado**

        Tiempo normalizado = Tiempo cronometrado × Valoración del ritmo de trabajo

        **2. Tiempo estándar**

        Tiempo estándar = Tiempo normalizado × (1 + % suplemento)

        **3. USP por actividad**

        USP actividad = Tiempo estándar promedio + Tiempo complementario

        **4. USP total**

        USP total = Suma de USP de todas las actividades

        **5. Horas estándar de trabajo realizado**

        Horas estándar = (USP total / 60) × Unidades producidas

        **6. Horas reales trabajadas**

        Puede calcularse de dos formas:

        - Automático: Operarios × Horas por día × Días trabajados
        - Manual: usando las horas reales ingresadas

        **7. Eficiencia del trabajo**

        Eficiencia = Horas estándar de trabajo realizado / Horas reales trabajadas × 100

        **Importante:**  
        La fórmula no debe invertirse. No es horas reales entre horas estándar.
        """
    )