import colorsys
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.io as pio
from dash import Dash, Input, Output, dcc, html

# 1. Carga y limpieza de datos (del notebook)
GENEROS = {
    "Classical": "Clásica", "Country": "Country", "EDM": "EDM", "Folk": "Folk",
    "Gospel": "Gospel", "Hip hop": "Hip hop", "Jazz": "Jazz", "K pop": "K-pop",
    "Latin": "Latina", "Lofi": "Lofi", "Metal": "Metal", "Pop": "Pop", "R&B": "R&B",
    "Rap": "Rap", "Rock": "Rock", "Video game music": "Videojuegos",
}
PLATAFORMAS = {
    "I do not use a streaming service.": "No usa streaming",
    "Other streaming service": "Otra plataforma",
}
FRECUENCIAS = {
    "Never": "Nunca", "Rarely": "Rara vez",
    "Sometimes": "A veces", "Very frequently": "Muy seguido"
}
EFECTOS = {"Improve": "Mejora", "No effect": "Sin efecto", "Worsen": "Empeora"}
SI_NO = {"Yes": "Sí", "No": "No"}


def cargar_datos(ruta="data/mxmh_survey_results.csv"):
    df = pd.read_csv(ruta)
    df = df.rename(columns={
        "Timestamp": "Fecha", "Age": "Edad", "Primary streaming service": "Plataforma",
        "Hours per day": "Horas al día", "While working": "Escucha mientras trabaja",
        "Instrumentalist": "Toca un instrumento", "Composer": "Compone música",
        "Fav genre": "Género favorito", "Exploratory": "Explora géneros nuevos",
        "Foreign languages": "Escucha en otros idiomas", "Anxiety": "Ansiedad",
        "Depression": "Depresión", "Insomnia": "Insomnio", "OCD": "TOC",
        "Music effects": "Efecto de la música",
    })
    df = df.rename(columns={f"Frequency [{en}]": f"Frecuencia: {es}" for en, es in GENEROS.items()})
    df = df.drop(columns=["Permissions"])

    df["Fecha"] = pd.to_datetime(df["Fecha"], format="%m/%d/%Y %H:%M:%S")
    df["Género favorito"] = df["Género favorito"].map(GENEROS)
    df["Plataforma"] = df["Plataforma"].replace(PLATAFORMAS)
    df["Efecto de la música"] = df["Efecto de la música"].map(EFECTOS)
    for col in ["Escucha mientras trabaja", "Toca un instrumento", "Compone música",
                "Explora géneros nuevos", "Escucha en otros idiomas"]:
        df[col] = df[col].map(SI_NO)
    for col in [c for c in df.columns if c.startswith("Frecuencia: ")]:
        df[col] = df[col].map(FRECUENCIAS)

    df.loc[(df["BPM"] < 40) | (df["BPM"] > 250), "BPM"] = pd.NA
    return df


df = cargar_datos()

# 2. Esquemas de color y plantilla de Plotly (del notebook)
MONO = ["#F1ECFA", "#D6C6F0", "#B49BE2", "#8E6DD0", "#6A47B5", "#4B2F8A", "#2E1B57"]
AZUL = "#3B5BA5"
AMBAR = "#D99A2B"
COMPLEMENTARIO = {"No": AZUL, "Sí": AMBAR}
TRIADICO = {"Mejora": "#5E9E45", "Sin efecto": AZUL, "Empeora": "#C2416E"}
ANALOGO = {"Ansiedad": "#2B8CBE", "Depresión": "#3B5BA5", "Insomnio": "#6248B0", "TOC": "#9145A8"}
PADECIMIENTOS = ["Ansiedad", "Depresión", "Insomnio", "TOC"]


def rueda(n, inicio=0, saturacion=0.55, luminosidad=0.52):
    colores = []
    for i in range(n):
        h = ((inicio + i * (360 / n)) % 360) / 360.0
        r, g, b = colorsys.hls_to_rgb(h, luminosidad, saturacion)
        colores.append(f"#{int(r * 255):02x}{int(g * 255):02x}{int(b * 255):02x}")
    return colores


pio.templates["mxmh"] = go.layout.Template(
    layout=dict(
        font=dict(family="Segoe UI, Arial, sans-serif", size=13, color="#2B2B2B"),
        title=dict(x=0.02, font=dict(size=18, color="#1F1F1F")),
        hoverlabel=dict(bgcolor="white", font_size=12, bordercolor="#D0D0D0"),
        margin=dict(l=70, r=40, t=80, b=60),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
)
pio.templates.default = "plotly_white+mxmh"


# 3. Funciones de gráficos y descripciones
def grafica_edad(df):
    datos = df.dropna(subset=["Edad"])
    mediana = datos["Edad"].median()
    fig = px.histogram(
        datos, x="Edad", nbins=40, marginal="rug",
        color_discrete_sequence=[MONO[4]],
        title="Edad de las personas que respondieron la encuesta",
    )
    fig.update_traces(hovertemplate="Edad: %{x} años<br>Personas: %{y}<extra></extra>", selector=dict(type="histogram"))
    fig.update_traces(hovertemplate="Edad: %{x} años<extra></extra>", marker_color=MONO[5], selector=dict(type="box"))
    fig.add_vline(x=mediana, line_dash="dash", line_color=AMBAR, line_width=2, row=1, col=1)
    fig.add_annotation(
        x=mediana, y=1, yref="y domain", xref="x", text=f"Mediana: {mediana:.0f} años",
        showarrow=False, xanchor="left", xshift=6, font=dict(color=AMBAR, size=13),
    )
    fig.update_layout(yaxis_title="Personas", bargap=0.05)
    return fig


DESCRIPCION_EDAD = """
**Observaciones:** Histograma con la edad de cada persona. Encima va un *rug*: cada rayita es una respuesta, así se ven las edades poco comunes que en las barras casi no se notan. La línea punteada marca la mediana.

**Conclusión:** La mediana es de 21 años y 509 de las 736 personas (69%) tienen 25 años o menos. La encuesta representa sobre todo a gente joven. Solo 73 personas tienen más de 40 años, y en el rug se ve qué tan dispersas están, así que lo que se diga de ese grupo tiene menos respaldo.
"""


def grafica_generos(df):
    conteo = df["Género favorito"].value_counts().sort_values()
    datos = conteo.rename("Personas").reset_index()
    datos["Porcentaje"] = datos["Personas"] / datos["Personas"].sum()
    fig = px.bar(
        datos, x="Personas", y="Género favorito", orientation="h", text="Personas",
        color="Personas", color_continuous_scale=MONO[1:], custom_data=["Porcentaje"],
        title="Género favorito de cada persona",
    )
    fig.update_traces(
        textposition="outside",
        hovertemplate="%{y}<br>Personas: %{x}<br>%{customdata[0]:.1%} del total<extra></extra>",
    )
    top = datos.iloc[-1]
    fig.add_annotation(
        xref="paper", yref="paper", x=0.98, y=0.06, xanchor="right",
        text=f"{top['Género favorito']} es el favorito de {top['Porcentaje']:.0%} de las personas",
        showarrow=False, font=dict(color=MONO[5], size=14),
    )
    fig.update_layout(coloraxis_showscale=False, yaxis_title=None, xaxis_title="Personas", height=560)
    return fig


DESCRIPCION_GENEROS = """
**Observaciones:** Cuántas personas eligieron cada género como su favorito, de mayor a menor. El color va de claro a oscuro según el número de personas (esquema monocromático).

**Conclusión:** Rock es por mucho el favorito (188 personas, 26%), seguido de Pop (114) y Metal (88). Entre los tres suman el 53% de las respuestas. Latina (3), Gospel (6) y Lofi (10) casi no aparecen, así que en los siguientes gráficos esos grupos se toman con cuidado.
"""


def grafica_efecto(df):
    conteo = df["Efecto de la música"].value_counts().reindex(["Mejora", "Sin efecto", "Empeora"])
    fig = go.Figure(go.Pie(
        labels=conteo.index, values=conteo.values, hole=0.58, sort=False,
        marker=dict(colors=[TRIADICO[k] for k in conteo.index], line=dict(color="white", width=2)),
        texttemplate="%{label}<br>%{percent:.1%}", textposition="outside",
        hovertemplate="%{label}<br>Personas: %{value}<br>%{percent:.1%}<extra></extra>",
    ))
    pct = conteo["Mejora"] / conteo.sum()
    fig.add_annotation(
        text=f"<b>{pct:.1%}</b><br>dice que la música<br>le ayuda", showarrow=False,
        font=dict(size=16, color=TRIADICO["Mejora"]),
    )
    fig.update_layout(title="¿Cómo sienten que la música afecta su salud mental?", showlegend=False)
    return fig


DESCRIPCION_EFECTO = """
**Observaciones:** Proporción de personas que dicen que la música mejora, no cambia o empeora su salud mental. Se usa el esquema triádico: cada respuesta tiene un tono bien distinto.

**Conclusión:** 542 personas (74.5%) dicen que la música les ayuda y solo 17 (2.3%) dicen que las empeora. Casi una de cada cuatro no nota ningún efecto. Para la mayoría de quienes respondieron, la música es algo positivo. Ocho personas no contestaron esta pregunta.
"""


def grafica_padecimientos(df):
    largo = df.melt(value_vars=PADECIMIENTOS, var_name="Padecimiento", value_name="Calificación")
    fig = px.box(
        largo, x="Padecimiento", y="Calificación", color="Padecimiento",
        color_discrete_map=ANALOGO, points="outliers",
        title="Cómo califican su ansiedad, depresión, insomnio y TOC (escala 0 a 10)",
    )
    fig.update_traces(boxmean=True, hovertemplate="%{x}<br>Calificación: %{y}<extra></extra>")
    promedios = df[PADECIMIENTOS].mean()
    for pad, prom in promedios.items():
        fig.add_annotation(x=pad, y=10.9, text=f"Promedio {prom:.1f}", showarrow=False,
                           font=dict(color=ANALOGO[pad]))
    fig.update_layout(showlegend=False, yaxis=dict(range=[-0.5, 11.5], dtick=2), xaxis_title=None)
    return fig


DESCRIPCION_PADECIMIENTOS = """
**Observaciones:** Cada caja resume cómo calificaron las personas su ansiedad, depresión, insomnio y TOC del 0 al 10. La línea dentro de la caja es la mediana y la punteada el promedio. Se usa un esquema análogo porque las cuatro son variables del mismo tipo.

**Conclusión:** La ansiedad es la que califican más alto: promedio de 5.8, y la mitad de las personas se pone 6 o más. Le siguen depresión (4.8), insomnio (3.7) y TOC (2.6). El 49% se califica con 7 o más en ansiedad, mientras que en TOC solo el 13% llega a ese nivel.
"""


def grafica_heatmap(df):
    tabla = df.groupby("Género favorito")[PADECIMIENTOS].mean()
    n = df["Género favorito"].value_counts()
    tabla = tabla.sort_values("Ansiedad", ascending=False)
    tabla.index = [f"{g} ({n[g]})" for g in tabla.index]
    fig = px.imshow(
        tabla, text_auto=".1f", aspect="auto", zmin=0, zmax=10,
        color_continuous_scale=MONO, labels=dict(x="Padecimiento", y="Género favorito", color="Promedio"),
        title="Promedio de cada padecimiento según el género favorito",
    )
    fig.update_traces(hovertemplate="Género: %{y}<br>%{x}: %{z:.1f}<extra></extra>")
    fig.update_xaxes(side="top", title=None)
    fig.add_annotation(
        text="Entre paréntesis, cuántas personas eligieron ese género. Los que tienen menos de 20 se leen con cuidado.",
        xref="paper", yref="paper", x=0, y=-0.06, showarrow=False, xanchor="left", font=dict(size=11, color="#666"),
    )
    fig.update_layout(height=620, margin=dict(t=120))
    return fig


DESCRIPCION_HEATMAP = """
**Observaciones:** Mapa de calor con el promedio de cada padecimiento para las personas de cada género favorito. Más oscuro significa calificación más alta. Los géneros están ordenados de mayor a menor ansiedad.

**Conclusión:** Entre los géneros con suficientes personas, Folk tiene la ansiedad promedio más alta (6.6), Hip hop la depresión más alta (5.8) y Metal el insomnio más alto (4.6). Clásica es el grupo con menos ansiedad (4.9), junto con R&B y Rap. Lofi sale alto en casi todo, pero son solo 10 personas. Las diferencias entre géneros son de uno o dos puntos y los grupos tienen tamaños muy distintos.
"""


def grafica_horas(df):
    rangos = pd.cut(
        df["Horas al día"], bins=[-0.01, 1, 2, 3, 5, 8, 24],
        labels=["1 o menos", "1 a 2", "2 a 3", "3 a 5", "5 a 8", "Más de 8"],
    )
    tabla = df.groupby(rangos, observed=True)[PADECIMIENTOS].mean()
    n = df.groupby(rangos, observed=True).size()
    largo = tabla.reset_index().melt(id_vars="Horas al día", var_name="Padecimiento", value_name="Promedio")
    largo["Personas"] = largo["Horas al día"].map(n).astype(int)
    fig = px.line(
        largo, x="Horas al día", y="Promedio", color="Padecimiento", markers=True,
        color_discrete_map=ANALOGO, custom_data=["Personas"],
        title="Promedio de cada padecimiento según las horas de música al día",
    )
    fig.update_traces(
        line_width=3, marker_size=9,
        hovertemplate="%{fullData.name}<br>Horas al día: %{x}<br>Promedio: %{y:.1f}<br>Personas en el grupo: %{customdata[0]}<extra></extra>",
    )
    maximo = tabla["Ansiedad"].idxmax()
    fig.add_annotation(
        x=maximo, y=tabla.loc[maximo, "Ansiedad"], text=f"Ansiedad más alta: {tabla.loc[maximo, 'Ansiedad']:.1f}",
        showarrow=True, arrowhead=2, ay=-40, font=dict(color=ANALOGO["Ansiedad"]),
    )
    fig.update_layout(yaxis=dict(range=[0, 10], title="Promedio (0 a 10)"), xaxis_title="Horas de música al día")
    return fig


DESCRIPCION_HORAS = """
**Observaciones:** Promedio de cada padecimiento agrupando a las personas por cuántas horas escuchan música al día. Al pasar el cursor se ve cuántas personas hay en cada grupo.

**Conclusión:** Mientras más horas de música al día, los promedios tienden a subir. Quienes escuchan una hora o menos califican su ansiedad en 5.4 y su depresión en 4.2; quienes escuchan más de 8 horas llegan a 6.4 y 6.1. El grupo de 5 a 8 horas rompe un poco la tendencia y el de más de 8 horas tiene solo 43 personas. Con estos datos no se puede saber si escuchar más música va de la mano con sentirse peor o si quien se siente peor busca más la música.
"""


def grafica_musicos(df):
    largo = df.melt(id_vars="Toca un instrumento", value_vars=PADECIMIENTOS,
                    var_name="Padecimiento", value_name="Calificación").dropna()
    fig = px.violin(
        largo, x="Padecimiento", y="Calificación", color="Toca un instrumento", box=True,
        color_discrete_map=COMPLEMENTARIO, category_orders={"Toca un instrumento": ["Sí", "No"]},
        violinmode="group", points=False,
        title="Músicos y no músicos: cómo califican cada padecimiento",
    )
    fig.update_traces(meanline_visible=True, hoverinfo="y", spanmode="hard")
    promedios = df.groupby("Toca un instrumento")[PADECIMIENTOS].mean()
    for pad in PADECIMIENTOS:
        dif = promedios.loc["Sí", pad] - promedios.loc["No", pad]
        fig.add_annotation(x=pad, y=11.2, text=f"Diferencia {dif:+.1f}", showarrow=False, font=dict(size=12))
    fig.update_layout(yaxis=dict(range=[-0.5, 11.8], dtick=2), xaxis_title=None,
                      legend_title_text="¿Toca un instrumento?")
    return fig


DESCRIPCION_MUSICOS = """
**Observaciones:** Distribución de cada padecimiento separando a quienes tocan un instrumento (ámbar) de quienes no (azul), con un esquema complementario para que los dos grupos contrasten. Arriba de cada par va la diferencia de promedios (músicos menos no músicos).

**Conclusión:** Las diferencias van de 0.0 a 0.2 puntos en los cuatro padecimientos y las formas de los violines casi se enciman. En esta encuesta, tocar un instrumento no se asocia con calificar distinto la salud mental. Hay 235 personas que tocan y 497 que no.
"""


def grafica_frecuencia(df):
    orden = ["Nunca", "Rara vez", "A veces", "Muy seguido"]
    filas = []
    for genero in GENEROS.values():
        pct = df[f"Frecuencia: {genero}"].value_counts(normalize=True).reindex(orden, fill_value=0)
        for frec, valor in pct.items():
            filas.append({"Género": genero, "Frecuencia": frec, "Porcentaje": valor})
    largo = pd.DataFrame(filas)
    orden_generos = (largo[largo["Frecuencia"] == "Muy seguido"]
                     .sort_values("Porcentaje", ascending=False)["Género"].tolist())
    fig = px.bar(
        largo, x="Porcentaje", y="Género", color="Frecuencia", orientation="h",
        category_orders={"Frecuencia": orden, "Género": orden_generos},
        color_discrete_map=dict(zip(orden, [MONO[1], MONO[2], MONO[4], MONO[6]])),
        title="Qué tan seguido escuchan cada género",
    )
    fig.update_traces(hovertemplate="%{y}<br>%{fullData.name}: %{x:.0%}<extra></extra>")
    top = orden_generos[0]
    valor = largo.query("Género == @top and Frecuencia == 'Muy seguido'")["Porcentaje"].iloc[0]
    fig.add_annotation(x=1.0, y=top, text=f"{valor:.0%} escucha {top}<br>muy seguido", showarrow=False,
                       xanchor="left", xshift=8, font=dict(color=MONO[6]))
    fig.update_layout(barmode="stack", xaxis=dict(tickformat=".0%", title=None, range=[0, 1]), yaxis_title=None,
                      legend=dict(orientation="h", y=1.08, x=0, title=None), height=600,
                      margin=dict(r=150))
    return fig


DESCRIPCION_FRECUENCIA = """
**Observaciones:** Para cada género, qué porcentaje de las personas lo escucha nunca, rara vez, a veces o muy seguido. Es una escala ordenada, por eso va en tonos del mismo morado. Los géneros están ordenados por el porcentaje de "muy seguido".

**Conclusión:** Rock y Pop son los que más se escuchan: el 45% escucha Rock muy seguido y el 38% Pop. En el otro extremo, Gospel (73% nunca), Latina (60%) y K-pop (57%) son los que más personas nunca escuchan. Coincide con el gráfico 2: la muestra está cargada hacia rock y pop.
"""


def grafica_plataformas(df):
    datos = df.dropna(subset=["Plataforma", "Género favorito"])
    plataformas = datos["Plataforma"].value_counts().index.tolist()
    colores = dict(zip(plataformas, rueda(len(plataformas), inicio=225)))
    fig = px.sunburst(
        datos, path=["Plataforma", "Género favorito"], color="Plataforma",
        color_discrete_map=colores,
        title="Plataforma que usan y género favorito dentro de cada una",
    )
    fig.update_traces(
        hovertemplate="%{label}<br>Personas: %{value}<br>%{percentParent:.0%} de %{parent}<extra></extra>",
        insidetextorientation="radial",
    )
    fig.update_layout(height=620, uniformtext=dict(minsize=10, mode="hide"))
    return fig


DESCRIPCION_PLATAFORMAS = """
**Observaciones:** El anillo interior es la plataforma que usa cada persona y el exterior su género favorito dentro de esa plataforma. Se puede dar clic en una plataforma para verla sola.

**Conclusión:** Spotify es la plataforma de 458 personas (62%). Le siguen YouTube Music (13%) y quienes no usan streaming (10%). Rock, Pop y Metal son los favoritos en Spotify y en YouTube Music; entre quienes no usan streaming, la música de videojuegos aparece en segundo lugar. Pandora tiene solo 11 personas, con una mediana de 60 años.
"""


def grafica_radar(df):
    datos = df.dropna(subset=["Efecto de la música"])
    promedios = datos.groupby("Efecto de la música")[PADECIMIENTOS].mean()
    n = datos["Efecto de la música"].value_counts()
    fig = go.Figure()
    for efecto in ["Mejora", "Sin efecto", "Empeora"]:
        valores = promedios.loc[efecto].tolist()
        fig.add_trace(go.Scatterpolar(
            r=valores + valores[:1], theta=PADECIMIENTOS + PADECIMIENTOS[:1],
            name=f"{efecto} ({n[efecto]} personas)", fill="toself", opacity=0.55,
            line=dict(color=TRIADICO[efecto], width=2),
            hovertemplate=f"{efecto}<br>" + "%{theta}: %{r:.1f}<extra></extra>",
        ))
    fig.update_layout(
        title="Perfil promedio de salud mental según el efecto que reportan de la música",
        polar=dict(radialaxis=dict(range=[0, 10], dtick=2, angle=45, tickfont=dict(size=10))),
        legend=dict(title="La música...", orientation="h", y=-0.12),
        height=600,
    )
    return fig


DESCRIPCION_RADAR = """
**Observaciones:** Promedio de los cuatro padecimientos para cada grupo: quienes dicen que la música les ayuda, que no les cambia nada o que los empeora. Usa los mismos colores del gráfico 3.

**Conclusión:** Las 17 personas que dicen que la música las empeora tienen los promedios más altos en los cuatro padecimientos, sobre todo en depresión (7.2, contra 4.9 de quienes dicen que les ayuda). Quienes no notan efecto son los que califican más bajo su ansiedad (5.1). El grupo de "empeora" es muy pequeño, pero es el que más se separa del resto.
"""

# 4. Aplicación Dash y estilos
app = Dash(__name__)

GRAFICOS = {
    "1. Edad de las personas que respondieron la encuesta": (grafica_edad, DESCRIPCION_EDAD),
    "2. Género favorito de cada persona": (grafica_generos, DESCRIPCION_GENEROS),
    "3. ¿Cómo sienten que la música afecta su salud mental?": (grafica_efecto, DESCRIPCION_EFECTO),
    "4. Cómo califican su ansiedad, depresión, insomnio y TOC (escala 0 a 10)": (grafica_padecimientos, DESCRIPCION_PADECIMIENTOS),
    "5. Promedio de cada padecimiento según el género favorito": (grafica_heatmap, DESCRIPCION_HEATMAP),
    "6. Promedio de cada padecimiento según las horas de música al día": (grafica_horas, DESCRIPCION_HORAS),
    "7. Músicos y no músicos: cómo califican cada padecimiento": (grafica_musicos, DESCRIPCION_MUSICOS),
    "8. Qué tan seguido escuchan cada género": (grafica_frecuencia, DESCRIPCION_FRECUENCIA),
    "9. Plataforma que usan y género favorito dentro de cada una": (grafica_plataformas, DESCRIPCION_PLATAFORMAS),
    "10. Perfil promedio de salud mental según el efecto que reportan de la música": (grafica_radar, DESCRIPCION_RADAR),
}

TARJETA_ESTILO = {
    "backgroundColor": "#FFFFFF",
    "borderRadius": "12px",
    "padding": "24px",
    "marginBottom": "20px",
    "boxShadow": "0 2px 10px rgba(0, 0, 0, 0.05)",
    "border": "1px solid #EAEAEA",
}

app.layout = html.Div([
    html.Div([
        # Encabezado
        html.Div([
            html.Span(
                "ENCUESTA MXMH · MÚSICA Y SALUD MENTAL",
                style={"fontSize": "12px", "fontWeight": "bold", "letterSpacing": "1px", "color": MONO[4]}
            ),
            html.H2(
                "Actividad Dashboard con Dash y Plotly",
                style={"margin": "6px 0 14px 0", "color": "#1F1F1F", "fontSize": "26px"}
            ),
            html.Div([
                html.Span("Frida Arcadia Luna · A01711615", style={"marginRight": "24px"}),
                html.Span("Hyrum Reyes Jimenez · A01711914"),
            ], style={"fontSize": "14px", "color": "#555555"}),
        ], style={**TARJETA_ESTILO, "borderTop": f"5px solid {MONO[4]}"}),

        # Selector de gráfico
        html.Div([
            html.Label(
                "Selecciona una visualización:",
                style={"display": "block", "fontWeight": "600", "marginBottom": "8px", "color": "#333333", "fontSize": "14px"}
            ),
            dcc.Dropdown(
                id="graphs",
                options=list(GRAFICOS.keys()),
                value=list(GRAFICOS.keys())[0],
                clearable=False,
                style={"fontSize": "15px"},
            ),
        ], style={**TARJETA_ESTILO, "padding": "18px 24px"}),

        # Contenedor del gráfico
        html.Div([
            dcc.Graph(id="grafico-salida", config={"displaylogo": False}),
        ], style={**TARJETA_ESTILO, "padding": "16px"}),

        # Contenedor de observaciones y conclusión
        html.Div([
            dcc.Markdown(
                id="descripcion-salida",
                style={"fontSize": "15px", "lineHeight": "1.65", "color": "#2B2B2B", "margin": "0"}
            ),
        ], style={**TARJETA_ESTILO, "borderLeft": f"5px solid {MONO[4]}", "backgroundColor": "#FCFAFF"}),

    ], style={"maxWidth": "1020px", "margin": "0 auto", "padding": "28px 16px"}),
], style={
    "backgroundColor": "#F4F5F8",
    "minHeight": "100vh",
    "fontFamily": "Segoe UI, Arial, sans-serif",
})


@app.callback(
    Output("grafico-salida", "figure"),
    Output("descripcion-salida", "children"),
    Input("graphs", "value"),
)
def actualizar_dashboard(grafico_seleccionado):
    funcion_grafica, descripcion = GRAFICOS.get(grafico_seleccionado, (None, ""))
    if funcion_grafica:
        return funcion_grafica(df), descripcion
    return go.Figure(), ""


if __name__ == "__main__":
    app.run(debug=True, port=8051)