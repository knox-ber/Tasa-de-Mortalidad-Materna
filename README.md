# Mortalidad Materna

Aplicación del cálculo diferencial al análisis del comportamiento de la razón de mortalidad materna (RMM) en Colombia y Suecia.

**Estudio principal:** [Aplicación del Cálculo Diferencial al Análisis del Comportamiento de la Tasa de Mortalidad Materna](Aplicacion_del_Calculo_Diferencial_Mortalidad_Materna.pdf)


## Dataset

**Our World in Data** (*Maternal mortality ratio, per 100,000 live births*)

- Our World in Data, "Maternal mortality ratio (per 100,000 live births)".
- https://ourworldindata.org/grapher/maternal-mortality

## Resultados

> El código de este repositorio es una nueva versión que usa la base de datos actualizada, por lo que puede haber discrepancias con los datos y el análisis del estudio, realizado en 2025.

<p align="center">
  <img src="media/app_modelo.png" alt="Modelo" width="880">
</p>

<p align="center">
  <img src="media/app_derivada.png" alt="Derivada" width="880">
</p>

<p align="center">
  <img src="media/app_seleccion.png" alt="Selección del grado" width="880">
</p>

| Archivo | Qué hace |
|---|---|
| `Aplicacion_del_Calculo_Diferencial_Mortalidad_Materna.pdf` | Estudio principal. |
| `python/mortalidad_materna.py` | Selecciona el grado del polinomio con la regla de la parsimonia, deriva el modelo, halla y caracteriza los puntos críticos y genera las ecuaciones y las gráficas de Colombia (1985–2020), Colombia (2019–2023) y Suecia (1985–2023). |
| `python/streamlit_app.py` | Visualizador web. |
| `data/` | Base de datos de Our World in Data. |
| `media/` | Gráficas y capturas del visualizador. |

## Ejecución

```bash
pip install -r requirements.txt
```

### Visualizador web

```bash
streamlit run python/streamlit_app.py
```

### Análisis

```bash
python python/mortalidad_materna.py
```

Imprime el grado seleccionado, el R², los puntos críticos, la ecuación y la derivada de cada modelo, y guarda la gráfica en `media/analisis_mortalidad_corregido.png`.