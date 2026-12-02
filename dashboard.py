from dash import Dash, Input, Output, dcc, html
 
app = Dash(__name__)
 
app.layout = html.Div([
    html.H3("Actividad Dashboard con Dash y Plotly"),
    html.H5("Frida Arcadia Luna | A01711615"),
    html.H5("Hyrum Reyes Jimenez | A01711914"),
    dcc.Dropdown(
        id="graphs",
        options=["TODO", "TODO"],
        value="TODO",
    ),
    html.Div(id="salida"),
])
 
 
@app.callback(
    Output("salida", "children"),
    Input("graphs", "options"),
)
def mostrar(graphs):
    return f"Elegiste: {graphs}"
 
 
if __name__ == "__main__":
    app.run(debug=True, port=8051)
