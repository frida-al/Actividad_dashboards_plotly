# Actividad: DASHboards y Plotly

## Integrantes
| Nombre | Matrícula |
|---|---|
| Frida Arcadia Luna | A01711615 |
| Hyrum Reyes Jimenez | A01711914 |

## Dataset
Music & Mental Health Survey Results
https://www.kaggle.com/datasets/catherinerasgaitis/mxmh-survey-results

Encuesta levantada en 2022 a 736 personas. Registra sus hábitos musicales
(géneros que escuchan, horas al día, si tocan algún instrumento) y cómo
califican su ansiedad, depresión, insomnio y TOC en una escala de 0 a 10.

## Archivos
- `analisis_mxmh.ipynb`: análisis exploratorio y los 10 gráficos en Plotly.
- `dashboard.py`: dashboard en Dash para elegir y ver cada gráfico con su descripción.
- `data/mxmh_survey_results.csv`: datos descargados de Kaggle.
- `requirements.txt`: librerías necesarias.

## Cómo correr el dashboard
    pip install -r requirements.txt
    python dashboard.py

Abrir http://127.0.0.1:8051 en el navegador.
