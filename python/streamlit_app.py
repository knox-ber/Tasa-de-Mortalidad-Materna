import re

import numpy as np
import plotly.graph_objects as go
import streamlit as st

import mortalidad_materna as mm

TINTA = "#191919"
TINTA_2 = "#6b6b6b"
TINTA_3 = "#a3a3a3"
BORDE = "#e8e8e6"
REJILLA = "#f0f0ee"
COLORES = ["#257de0", "#f47230", "#00a888"]
FUENTE = "Inter, -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
CONFIG_PLOTLY = {"displaylogo": False, "displayModeBar": False}

st.set_page_config(
    page_title="Mortalidad materna · Cálculo diferencial",
    page_icon="📉",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, .stText, button, label {{ font-family: {FUENTE}; }}
#MainMenu, footer, header, [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"] {{ display: none !important; }}
.block-container {{ padding-top: 2.4rem; padding-bottom: 3rem; max-width: 1120px; }}
.eyebrow {{ font-size: .72rem; letter-spacing: .14em; text-transform: uppercase;
           color: {TINTA_2}; font-weight: 600; margin-bottom: .35rem; }}
.titulo {{ font-size: 2.05rem; font-weight: 700; letter-spacing: -.02em;
          color: {TINTA}; line-height: 1.15; margin: 0 0 .5rem 0; }}
.bajada {{ color: {TINTA_2}; font-size: .98rem; max-width: 760px; line-height: 1.55; margin-bottom: 1.4rem; }}
.subtitulo {{ font-size: 1.15rem; font-weight: 600; color: {TINTA}; margin: 1.1rem 0 .8rem 0; }}
.kpis {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: .75rem; margin: .2rem 0 1.2rem 0; }}
.kpi {{ border: 1px solid {BORDE}; border-radius: 12px; padding: .85rem 1rem; background: white; }}
.kpi .k {{ font-size: .7rem; letter-spacing: .1em; text-transform: uppercase; color: {TINTA_2}; font-weight: 600; }}
.kpi .v {{ font-size: 1.6rem; font-weight: 600; color: {TINTA}; margin-top: .15rem;
          font-variant-numeric: tabular-nums; letter-spacing: -.01em; }}
.kpi .s {{ font-size: .78rem; color: {TINTA_2}; margin-top: .1rem; }}
.punto {{ display: inline-block; width: .6rem; height: .6rem; border-radius: 50%; margin-right: .4rem;
          vertical-align: middle; }}
.seccion {{ font-size: .78rem; letter-spacing: .1em; text-transform: uppercase; color: {TINTA_2};
            font-weight: 600; margin: 1.8rem 0 .3rem 0; padding-top: 1.2rem; border-top: 1px solid {BORDE}; }}
.nota {{ border-left: 2px solid {BORDE}; padding: .15rem 0 .15rem .9rem; color: {TINTA_2};
         font-size: .88rem; line-height: 1.5; margin: .4rem 0 1rem 0; }}
.stTabs [data-baseweb="tab-list"] {{ gap: 1.8rem; border-bottom: 1px solid {BORDE}; }}
.stTabs [data-baseweb="tab"] {{ padding: .45rem 0; font-weight: 500; color: {TINTA_2}; }}
.stTabs [aria-selected="true"] {{ color: {TINTA}; }}
.katex {{ font-size: 1.02em; }}
@media (max-width: 800px) {{ .kpis {{ grid-template-columns: 1fr; }} }}
</style>
""",
    unsafe_allow_html=True,
)


@st.cache_resource
def resultados():
    return mm.analizar_todo()


def estilo(fig, alto, titulo_y="Razón de Mortalidad Materna"):
    fig.update_layout(
        template="none",
        height=alto,
        margin=dict(l=8, r=8, t=36, b=8),
        font=dict(family=FUENTE, color=TINTA, size=13),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hovermode="closest",
        hoverlabel=dict(bgcolor="white", bordercolor=BORDE, font=dict(family=FUENTE, color=TINTA, size=12)),
        legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom", xanchor="left",
                    font=dict(size=12, color=TINTA_2), bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(showgrid=False, showline=True, linecolor=BORDE, ticks="", zeroline=False, automargin=True,
                     tickfont=dict(color=TINTA_2))
    fig.update_yaxes(showgrid=True, gridcolor=REJILLA, showline=False, ticks="", zeroline=False, automargin=True,
                     tickfont=dict(color=TINTA_2),
                     title=dict(text=titulo_y, font=dict(size=12, color=TINTA_2), standoff=12))
    return fig


def rgba(hex_color, alpha):
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


def a_latex(texto):
    texto = re.sub(r"(\d+\.\d+)e([+-]\d+)", lambda m: rf"{m.group(1)}\times10^{{{int(m.group(2))}}}", texto)
    texto = texto.replace("+ ", " + ").replace("- ", " - ")
    return texto


def kpi(etiqueta, valor, sub=""):
    return f'<div class="kpi"><div class="k">{etiqueta}</div><div class="v">{valor}</div><div class="s">{sub}</div></div>'


def paso_x(r):
    return 5 if r["tiempo"].max() > 10 else 1


def grafica_modelo(r, color, t_fino):
    inicio = r["inicio"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=t_fino + inicio, y=r["polinomio"](t_fino), mode="lines", name=f"Modelo Grado {r['grado']}",
        line=dict(color=color, width=2.5),
        hovertemplate="Año %{x:.1f}<br>Modelo %{y:.2f}<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=r["tiempo"] + inicio, y=r["mortalidad"], mode="markers", name="Datos Reales",
        marker=dict(color=TINTA, size=8, line=dict(color="white", width=1.5)),
        hovertemplate="<b>%{x:.0f}</b><br>RMM %{y:.2f}<extra></extra>",
    ))
    if r["puntos"]:
        fig.add_trace(go.Scatter(
            x=[p["t"] + inicio for p in r["puntos"]], y=[p["valor"] for p in r["puntos"]],
            mode="markers+text", name="Puntos Críticos",
            text=[f"{p['tipo'][:3]}. {p['t'] + inicio:.1f}" for p in r["puntos"]],
            textposition=["top center" if p["tipo"] == "Maximo" else "bottom center" for p in r["puntos"]],
            textfont=dict(size=11, color=TINTA),
            marker=dict(color=color, size=14, line=dict(color="white", width=2.5)),
            customdata=[p["tipo"] for p in r["puntos"]],
            hovertemplate="%{customdata}<br>Año %{x:.2f}<br>RMM %{y:.2f}<extra></extra>",
        ))
    estilo(fig, 460)
    fig.update_xaxes(dtick=paso_x(r))
    return fig


def grafica_derivada(r, color, t_fino):
    inicio = r["inicio"]
    anios = t_fino + inicio
    y = np.atleast_1d(r["polinomio"].deriv()(t_fino)) * np.ones_like(t_fino)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=anios, y=np.maximum(y, 0), mode="lines", line=dict(width=0),
                             fill="tozeroy", fillcolor=rgba(color, 0.14), name="Crece", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=anios, y=np.minimum(y, 0), mode="lines", line=dict(width=0),
                             fill="tozeroy", fillcolor="rgba(25,25,25,0.07)", name="Decrece", hoverinfo="skip"))
    fig.add_hline(y=0, line=dict(color=TINTA_3, width=1))
    fig.add_trace(go.Scatter(x=anios, y=y, mode="lines", line=dict(color=color, width=2.5), name="M′(t)",
                             hovertemplate="Año %{x:.1f}<br>%{y:.3f}<extra></extra>"))
    if r["puntos"]:
        fig.add_trace(go.Scatter(
            x=[p["t"] + inicio for p in r["puntos"]], y=[0] * len(r["puntos"]), mode="markers",
            name="M′(t) = 0", marker=dict(color=TINTA, size=10, line=dict(color="white", width=2)),
            customdata=[p["tipo"] for p in r["puntos"]],
            hovertemplate="%{customdata}<br>Año %{x:.2f}<extra></extra>",
        ))
    estilo(fig, 380, "Cambio de la RMM por año")
    fig.update_xaxes(dtick=paso_x(r))
    return fig


def grafica_r2(r, color):
    candidatos = r["candidatos"]
    grados = [c["grado"] for c in candidatos]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=grados, y=[c["r2"] for c in candidatos], mode="lines+markers", name="R²",
        line=dict(color=color, width=2.5),
        marker=dict(size=[16 if c["grado"] == r["grado"] else 9 for c in candidatos],
                    color=[color if c["aceptado"] else "white" for c in candidatos],
                    line=dict(color=color, width=2)),
        hovertemplate="Grado %{x}<br>R² %{y:.5f}<extra></extra>",
    ))
    fig.add_annotation(x=r["grado"], y=r["r2"], text=f"Seleccionado · {r['grado']}", showarrow=False,
                       yshift=20, font=dict(size=12, color=TINTA))
    estilo(fig, 340, "R²")
    fig.update_xaxes(dtick=1, title=dict(text="Grado", font=dict(size=12, color=TINTA_2)))
    return fig


def grafica_candidatos(r, color, t_fino):
    inicio = r["inicio"]
    fig = go.Figure()
    for c in r["candidatos"]:
        if c["grado"] == r["grado"]:
            continue
        fig.add_trace(go.Scatter(
            x=t_fino + inicio, y=c["polinomio"](t_fino), mode="lines",
            line=dict(color="rgba(25,25,25,0.16)", width=1.5), showlegend=False,
            hovertemplate=f"Grado {c['grado']}<br>Año %{{x:.1f}}<br>%{{y:.2f}}<extra></extra>",
        ))
    fig.add_trace(go.Scatter(
        x=r["tiempo"] + inicio, y=r["mortalidad"], mode="markers", showlegend=False,
        marker=dict(color=TINTA, size=6), hovertemplate="<b>%{x:.0f}</b><br>RMM %{y:.2f}<extra></extra>",
    ))
    ganador = r["polinomio"](t_fino)
    fig.add_trace(go.Scatter(
        x=t_fino + inicio, y=ganador, mode="lines", name=f"Seleccionado · grado {r['grado']}",
        line=dict(color=color, width=3), hovertemplate="Seleccionado<br>Año %{x:.1f}<br>%{y:.2f}<extra></extra>",
    ))
    lo = min(r["mortalidad"].min(), ganador.min())
    hi = max(r["mortalidad"].max(), ganador.max())
    margen = (hi - lo) * 0.15 or 1
    estilo(fig, 340)
    fig.update_yaxes(range=[lo - margen, hi + margen])
    fig.update_xaxes(dtick=paso_x(r))
    return fig


def panel(r, color, clave):
    t_fino = np.linspace(r["tiempo"].min(), r["tiempo"].max(), 600)
    criticos = " · ".join(f"{p['t'] + r['inicio']:.1f}" for p in sorted(r["puntos"], key=lambda p: p["t"]))

    st.markdown(f'<div class="subtitulo">{r["nombre"]}</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="kpis">'
        + kpi("Grado seleccionado", f"Grado {r['grado']}",
              f'<span class="punto" style="background:{color}"></span>{r["anio_min"]}–{r["anio_max"]}, '
              f'{len(r["tiempo"])} años')
        + kpi("R²", f"{r['r2']:.5f}", "regla de la parsimonia")
        + kpi("Puntos críticos", str(len(r["puntos"])), criticos or "ninguno en el intervalo")
        + "</div>",
        unsafe_allow_html=True,
    )

    st.markdown('<div class="seccion">Modelo</div>', unsafe_allow_html=True)
    st.plotly_chart(grafica_modelo(r, color, t_fino), width="stretch", theme=None,
                    config=CONFIG_PLOTLY, key=f"{clave}_modelo")
    st.latex(rf"M(t) = {a_latex(r['ecuacion'])}")
    st.caption(f"t = Año − {r['inicio']}")

    st.markdown('<div class="seccion">Derivada</div>', unsafe_allow_html=True)
    st.plotly_chart(grafica_derivada(r, color, t_fino), width="stretch", theme=None,
                    config=CONFIG_PLOTLY, key=f"{clave}_derivada")
    st.latex(rf"\frac{{dM}}{{dt}} = {a_latex(r['derivada'])}")

    st.markdown('<div class="seccion">Selección del grado</div>', unsafe_allow_html=True)
    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        st.plotly_chart(grafica_r2(r, color), width="stretch", theme=None,
                        config=CONFIG_PLOTLY, key=f"{clave}_r2")
    with col_b:
        st.plotly_chart(grafica_candidatos(r, color, t_fino), width="stretch", theme=None,
                        config=CONFIG_PLOTLY, key=f"{clave}_candidatos")
    st.markdown(
        '<div class="nota">Un grado mayor solo reemplaza al anterior si mejora R² en más de 0.001. '
        'Los puntos llenos son los grados que mejoraron; los vacíos no mejoraron lo suficiente.</div>',
        unsafe_allow_html=True,
    )


st.markdown('<div class="eyebrow">Cálculo diferencial · Mortalidad materna</div>', unsafe_allow_html=True)
st.markdown('<div class="titulo">Razón de mortalidad materna</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="bajada">Modelos polinómicos de la razón de mortalidad materna en Colombia y Suecia, '
    'seleccionados por la regla de la parsimonia y analizados con la primera derivada.</div>',
    unsafe_allow_html=True,
)

modelos = resultados()
pestanas = st.tabs([r["nombre"].split(": ")[1] for r in modelos])
for i, (pestana, r) in enumerate(zip(pestanas, modelos)):
    with pestana:
        panel(r, COLORES[i % len(COLORES)], f"m{i}")
