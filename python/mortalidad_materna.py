import argparse
import re
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
RUTA_DATOS = RAIZ / "data" / "maternal-mortality-2027.csv"
RUTA_GRAFICA = RAIZ / "media" / "analisis_mortalidad_corregido.png"

MODELOS = [
    {"nombre": "Modelo 1: Colombia (1985-2020)", "pais": "Colombia", "inicio": 1985, "fin": 2020,
     "grado_maximo": 6, "color": "tab:blue"},
    {"nombre": "Modelo 2: Colombia (2019-2023)", "pais": "Colombia", "inicio": 2019, "fin": 2023,
     "grado_maximo": 4, "color": "tab:orange"},
    {"nombre": "Modelo 3: Suecia (1985-2023)", "pais": "Suecia", "inicio": 1985, "fin": 2023,
     "grado_maximo": 6, "color": "tab:green"},
]

PAISES = {"Colombia": "Colombia", "Sweden": "Suecia"}

warnings.filterwarnings("ignore", message="Polyfit may be poorly conditioned")


def cargar_datos(ruta=RUTA_DATOS):
    crudo = pd.read_csv(ruta)
    datos = crudo.iloc[:, [0, 2, 3]].copy()
    datos.columns = ["pais", "anio", "mortalidad"]
    datos = datos[datos["pais"].isin(PAISES) & datos["anio"].between(1985, 2023)].copy()
    datos["pais"] = datos["pais"].map(PAISES)
    return datos.dropna().sort_values(["pais", "anio"]).reset_index(drop=True)


def seleccionar_mejor_modelo(tiempo, mortalidad, grado_maximo=6):

    mejor_polinomio = None
    mejor_r2 = -np.inf # Iniciamos con valor bajo
    mejor_grado = 0
    
    for grado in range(1, grado_maximo + 1): 
        # 1. Ajuste (Minimos Cuadrados)
        coeficientes = np.polyfit(tiempo, mortalidad, grado)
        polinomio = np.poly1d(coeficientes)
        
        # 2. Calculo de R^2 
        mortalidad_predicha = polinomio(tiempo)
        suma_residuos = np.sum((mortalidad - mortalidad_predicha)**2)
        suma_total = np.sum((mortalidad - np.mean(mortalidad))**2)
        r2 = 1 - (suma_residuos / suma_total)
        
        # Solo aumentamos la complejidad si la precision mejora significativamente
        if r2 > mejor_r2 + 0.001:
            mejor_r2 = r2
            mejor_polinomio = polinomio
            mejor_grado = grado
            
    return mejor_polinomio, mejor_grado, mejor_r2


def analizar_puntos_criticos(polinomio, tiempo_minimo, tiempo_maximo):

    # 1. Calculo de derivada
    primera_derivada = polinomio.deriv()
    segunda_derivada = primera_derivada.deriv()
    
    # 2. Hallar donde la derivada es cero
    raices = primera_derivada.roots
    # Filtrar solo numeros reales
    raices_reales = raices[np.isreal(raices)].real
    
    lista_puntos = []
    
    for tiempo in raices_reales:
        # Analizar solo puntos dentro del dominio
        if tiempo_minimo <= tiempo <= tiempo_maximo:
            valor_mortalidad = polinomio(tiempo)
            
            # Criterio de la segunda derivada
            concavidad = segunda_derivada(tiempo)
            tipo_punto = "Minimo" if concavidad > 0 else "Maximo"
            
            lista_puntos.append({
                't': tiempo,
                'valor': valor_mortalidad,
                'tipo': tipo_punto
            })
            
    return lista_puntos


def graficar_modelo(tiempo_datos, mortalidad_datos, polinomio, r2):

    # Crear linea para suavizar la curva
    tiempo_continuo = np.linspace(tiempo_datos.min(), tiempo_datos.max(), 200)
    mortalidad_continua = polinomio(tiempo_continuo)
    
    plt.figure(figsize=(10, 6))
    
    # 1. Graficar datos reales
    plt.scatter(tiempo_datos, mortalidad_datos, color='black', label='Datos Reales')
    
    # 2. Graficar la funcion
    plt.plot(tiempo_continuo, mortalidad_continua, color='blue', linewidth=2, 
             label=f'Modelo Ajustado ($R^2={r2:.4f}$)')
    
    plt.xlabel("Tiempo (años)")
    plt.ylabel("Mortalidad Materna")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.show()


def generar_ecuacion_latex(coeficientes, variable="t"):

    terminos = []
    grado_total = len(coeficientes) - 1
    
    for indice, coeficiente in enumerate(coeficientes):
        potencia = grado_total - indice
        
        # Ignorar coeficientes extremadamente pequeños
        if abs(coeficiente) < 1e-9: continue
        
        valor_absoluto = abs(coeficiente)
        
        # Usar notacion cientifica
        if valor_absoluto < 0.01 or valor_absoluto > 1000:
            texto_valor = f"{valor_absoluto:.4e}"
        else:
            texto_valor = f"{valor_absoluto:.4f}"
            
        signo = "+" if coeficiente >= 0 else "-"
        
        # Construye la ecuacion
        termino = f"{signo} {texto_valor}{variable}^{{{potencia}}}"
        terminos.append(termino)
            
    return "".join(terminos)


def evaluar_grados(tiempo, mortalidad, grado_maximo=6):
    grado_tope = min(grado_maximo, len(tiempo) - 1)
    mejor_r2 = -np.inf
    candidatos = []
    for grado in range(1, grado_tope + 1):
        polinomio = np.poly1d(np.polyfit(tiempo, mortalidad, grado))
        mortalidad_predicha = polinomio(tiempo)
        suma_residuos = np.sum((mortalidad - mortalidad_predicha) ** 2)
        suma_total = np.sum((mortalidad - np.mean(mortalidad)) ** 2)
        r2 = 1 - (suma_residuos / suma_total)
        aceptado = r2 > mejor_r2 + 0.001
        if aceptado:
            mejor_r2 = r2
        candidatos.append({"grado": grado, "r2": r2, "aceptado": aceptado, "polinomio": polinomio})
    return candidatos


def limpiar_ecuacion(texto):
    texto = texto.strip()
    texto = re.sub(r"t\^\{1\}", "t", texto)
    texto = re.sub(r"t\^\{0\}", "", texto)
    if texto.startswith("+ "):
        texto = texto[2:]
    elif texto.startswith("- "):
        texto = "-" + texto[2:]
    return texto


def analizar_modelo(datos, modelo):
    subconjunto = datos[(datos["pais"] == modelo["pais"])
                        & datos["anio"].between(modelo["inicio"], modelo["fin"])]
    if len(subconjunto) < 2:
        return None
    tiempo = (subconjunto["anio"] - modelo["inicio"]).to_numpy(dtype=float)
    mortalidad = subconjunto["mortalidad"].to_numpy(dtype=float)
    grado_maximo = min(modelo["grado_maximo"], len(tiempo) - 1)

    polinomio, grado, r2 = seleccionar_mejor_modelo(tiempo, mortalidad, grado_maximo)
    puntos = analizar_puntos_criticos(polinomio, tiempo.min(), tiempo.max())

    return {
        **modelo,
        "anio_min": int(subconjunto["anio"].min()),
        "anio_max": int(subconjunto["anio"].max()),
        "tiempo": tiempo,
        "mortalidad": mortalidad,
        "polinomio": polinomio,
        "grado": grado,
        "r2": r2,
        "puntos": puntos,
        "candidatos": evaluar_grados(tiempo, mortalidad, grado_maximo),
        "ecuacion": limpiar_ecuacion(generar_ecuacion_latex(polinomio.coeffs)),
        "derivada": limpiar_ecuacion(generar_ecuacion_latex(polinomio.deriv().coeffs)),
    }


def analizar_todo(ruta=RUTA_DATOS):
    datos = cargar_datos(ruta)
    resultados = []
    for modelo in MODELOS:
        resultado = analizar_modelo(datos, modelo)
        if resultado is not None:
            resultados.append(resultado)
    return resultados


def imprimir_reporte(resultado):
    linea = "=" * 60
    print(linea)
    print(f"ANALIZANDO: {resultado['nombre']} [{resultado['anio_min']} - {resultado['anio_max']}]")
    print(linea)
    print(f"--> Grado seleccionado: {resultado['grado']} (R^2 = {resultado['r2']:.5f})")
    print("--> Puntos Críticos (f'(t)=0):")
    if not resultado["puntos"]:
        print("    * Ninguno en el intervalo")
    for punto in resultado["puntos"]:
        anio = resultado["inicio"] + punto["t"]
        print(f"    * t = {punto['t']:.4f} (Año {anio:.2f}) -> {punto['tipo']} en M={punto['valor']:.2f}")
    print()
    print(f"Ecuación M(t) [t = Año - {resultado['inicio']}]:")
    print(f"M(t) = {resultado['ecuacion']}")
    print()
    print("Derivada M'(t):")
    print(f"dM/dt = {resultado['derivada']}")
    print()


def dibujar_resultado(ax, resultado):
    tiempo_continuo = np.linspace(resultado["tiempo"].min(), resultado["tiempo"].max(), 200)
    inicio = resultado["inicio"]
    ax.scatter(resultado["tiempo"] + inicio, resultado["mortalidad"], color="black", label="Datos Reales", zorder=3)
    ax.plot(tiempo_continuo + inicio, resultado["polinomio"](tiempo_continuo), color=resultado["color"],
            linewidth=2, label=f"Modelo Grado {resultado['grado']}")
    if resultado["puntos"]:
        ax.scatter([p["t"] + inicio for p in resultado["puntos"]], [p["valor"] for p in resultado["puntos"]],
                   color="red", s=60, zorder=4, label="Puntos Críticos")
    ax.text(0.02, 0.04, f"$R^2 = {resultado['r2']:.4f}$", transform=ax.transAxes, fontsize=11,
            bbox=dict(boxstyle="round", facecolor="white", edgecolor="gray"))
    ax.set_title(resultado["nombre"])
    ax.set_xlabel("Año")
    ax.set_ylabel("Razón de Mortalidad Materna")
    ax.legend(loc="upper right")
    ax.grid(True, linestyle="--", alpha=0.3)


def guardar_grafica(resultados, ruta=RUTA_GRAFICA):
    fig, ejes = plt.subplots(len(resultados), 1, figsize=(10, 6 * len(resultados)))
    for ax, resultado in zip(np.atleast_1d(ejes), resultados):
        dibujar_resultado(ax, resultado)
    fig.tight_layout()
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta, dpi=150)
    plt.close(fig)
    return ruta


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mostrar", action="store_true")
    args = parser.parse_args()

    resultados = analizar_todo()
    for resultado in resultados:
        imprimir_reporte(resultado)

    ruta = guardar_grafica(resultados)
    print(f"Gráfica guardada exitosamente como '{ruta.name}'")

    if args.mostrar:
        matplotlib.use("TkAgg", force=True)
        for resultado in resultados:
            graficar_modelo(resultado["tiempo"], resultado["mortalidad"], resultado["polinomio"], resultado["r2"])


if __name__ == "__main__":
    main()
