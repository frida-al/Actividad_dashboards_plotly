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
AMBAR = "#D99A2B"

pio.templates["mxmh"] = go.layout.Template(
    layout=dict(
        font=dict(family="Arial", size=13, color="#2B2B2B"),
        title=dict(x=0.02, font=dict(size=18)),
        hoverlabel=dict(bgcolor="white", font_size=12),
        margin=dict(l=70, r=40, t=80, b=60),
    )
)
pio.templates.default = "plotly_white+mxmh"


# 3. Función del Gráfico 1 (del notebook)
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


# Descripción correspondiente al Gráfico 1
DESCRIPCION_EDAD = """
**Observaciones:** Histograma con la edad de cada persona. Encima va un *rug*: cada rayita es una respuesta, así se ven las edades poco comunes que en las barras casi no se notan. La línea punteada marca la mediana.

**Conclusión:** La mediana es de 21 años y 509 de las 736 personas (69%) tienen 25 años o menos. La encuesta representa sobre todo a gente joven. Solo 73 personas tienen más de 40 años, y en el rug se ve qué tan dispersas están, así que lo que se diga de ese grupo tiene menos respaldo.
"""

# 4. Aplicación Dash
app = Dash(__name__)

TITULO_GRAFICO_1 = "Edad de las personas que respondieron la encuesta"

app.layout = html.Div([
    html.H3("Actividad Dashboard con Dash y Plotly"),
    html.H5("Frida Arcadia Luna | A01711615"),
    html.H5("Hyrum Reyes Jimenez | A01711914"),
    dcc.Dropdown(
        id="graphs",
        options=[TITULO_GRAFICO_1],
        value=TITULO_GRAFICO_1,
        clearable=False,
    ),
    dcc.Graph(id="grafico-salida"),
    dcc.Markdown(id="descripcion-salida"),
], style={"maxWidth": "1000px", "margin": "0 auto", "fontFamily": "Arial"})


@app.callback(
    Output("grafico-salida", "figure"),
    Output("descripcion-salida", "children"),
    Input("graphs", "value"),
)
def actualizar_dashboard(grafico_seleccionado):
    if grafico_seleccionado == TITULO_GRAFICO_1:
        return grafica_edad(df), DESCRIPCION_EDAD
    return go.Figure(), ""


if __name__ == "__main__":
    app.run(debug=True, port=8051)
