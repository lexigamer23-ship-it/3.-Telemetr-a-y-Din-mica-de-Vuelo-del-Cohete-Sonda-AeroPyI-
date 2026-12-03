# -*- coding: utf-8 -*-
"""
FUNCIONES COMUNES - Telemetria y Dinamica de Vuelo del Cohete Sonda "AeroPy-I"

Cada apartado anade aqui sus funciones en su propia seccion.
Uso desde main.py:
    import funciones as fn
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider

from datos import h_atm, T_atm, t_vuelo, v_vuelo, gamma, R_aire


# #############################################################################
# APARTADO 4: BUSQUEDA DEL REGIMEN TRANSONICO (ECUACION NO LINEAL)
#   M(t) = v(t) / a(t),  a(t) = sqrt(gamma * R * T(t))
#   Todo vectorizado con NumPy, sin bucles for/while.
# #############################################################################

# --- Metodos numericos -------------------------------------------------------
def trapecio_acumulado(x, f):
    """
    Formula del trapecio (Clase 18) acumulada: A_i = h/2 * (f(x_i) + f(x_i+1)).
    La integral desde x[0] hasta cada x_k es la suma de las areas anteriores
    (cumsum, chuleta de NumPy). Devuelve un array del mismo tamano que x.
    """
    h = x[1] - x[0]                              # Diametro de la particion
    areas = h / 2 * (f[:-1] + f[1:])             # Area de cada trapecio
    return np.append(0.0, areas.cumsum())        # Integral acumulada (0 en x[0])


def interpolacion_lineal(x_i, y_i, x):
    """
    Interpolacion lineal a trozos de la tabla (x_i, y_i) evaluada en x.
    En cada tramo [x_k, x_k+1] se usa el polinomio de Lagrange de 2 puntos:
        I_1(x) = y_k * (x - x_k+1)/(x_k - x_k+1) + y_k+1 * (x - x_k)/(x_k+1 - x_k)
    Los nodos de la tabla estan equiespaciados, asi que el tramo es
    k = floor((x - x_0) / dx). Por encima del ultimo nodo se mantiene su
    valor (la tabla ya es isoterma a 216.65 K desde 12 km).
    """
    n = np.size(x_i)
    dx = x_i[1] - x_i[0]

    x_c = np.copy(x)
    x_c[x_c > x_i[-1]] = x_i[-1]                 # Mascara: fuera de tabla
    x_c[x_c < x_i[0]] = x_i[0]

    k = np.floor((x_c - x_i[0]) / dx).astype(int)
    k[k > n - 2] = n - 2                         # El ultimo nodo usa el ultimo tramo

    x0, x1 = x_i[k], x_i[k + 1]
    y0, y1 = y_i[k], y_i[k + 1]
    return y0 * (x_c - x1) / (x0 - x1) + y1 * (x_c - x0) / (x1 - x0)


def numero_mach(t, v):
    """Calcula h(t), T(t), a(t) y M(t) de forma vectorizada."""
    h = trapecio_acumulado(t, v)                 # Altitud [m]
    T = interpolacion_lineal(h_atm, T_atm, h)    # Temperatura [K]
    a = np.sqrt(gamma * R_aire * T)              # Velocidad del sonido [m/s]
    M = v / a                                    # Numero de Mach [-]
    return h, T, a, M


def cruces_por_cero(t, f):
    """
    Detecta los cambios de signo de f entre muestras consecutivas
    (como en el metodo de la biseccion, Clase 19) usando mascaras booleanas
    (Clase 9), y estima cada raiz con la formula de la secante entre los dos
    instantes adyacentes:
        t_c = t_i - f(t_i) * (t_i+1 - t_i) / (f(t_i+1) - f(t_i))
    Devuelve dos arrays: cruces subiendo (f pasa de - a +) y bajando (+ a -).
    """
    t0, t1 = t[:-1], t[1:]
    f0, f1 = f[:-1], f[1:]

    mascara_subida = (f0 < 0) & (f1 >= 0)
    mascara_bajada = (f0 >= 0) & (f1 < 0)

    t_c = t0 - f0 * (t1 - t0) / (f1 - f0)        # Secante en cada intervalo
    return t_c[mascara_subida], t_c[mascara_bajada]


def resolver_apartado4(M_c):
    """
    Resuelve el apartado completo para un Mach critico M_c.
    Devuelve: h, T, a, M, t_c_subida, t_c_bajada
    """
    h, T, a, M = numero_mach(t_vuelo, v_vuelo)
    t_c_subida, t_c_bajada = cruces_por_cero(t_vuelo, M - M_c)
    return h, T, a, M, t_c_subida, t_c_bajada


def mostrar_resultados_apartado4(M_c):
    """Escribe por pantalla los resultados numericos del apartado."""
    h, T, a, M, t_sub, t_baj = resolver_apartado4(M_c)
    print("=" * 62)
    print(" APARTADO 4 - Busqueda del regimen transonico")
    print("=" * 62)
    print(f" Mach maximo alcanzado : M = {np.max(M):.4f} "
          f"en t = {t_vuelo[np.argmax(M)]:.2f} s")
    print(f" Altitud final (t=60s) : h = {h[-1]:.1f} m")
    print(f" Mach critico M_c = {M_c}")
    if np.size(t_sub) == 0:
        print(f"   El cohete no alcanza M = {M_c}")
    else:
        print(f"   t_c (ascenso, M creciente)    = {t_sub[0]:.4f} s")
    if np.size(t_baj) > 0:
        print(f"   t_c (descenso, M decreciente) = {t_baj[0]:.4f} s")
    print("=" * 62)


# --- Grafica interactiva (Clase 14 + Slider y ax.text del enunciado) ---------
def dibujar_apartado4(ax, M_c):
    """Dibuja M(t), el Mach critico M_c y los cruces (Clase 14)."""
    h, T, a, M, t_sub, t_baj = resolver_apartado4(M_c)
    t_c = np.append(t_sub, t_baj)                # Todos los cruces
    linea_Mc = M_c * np.ones(np.size(t_vuelo))   # Recta horizontal M = M_c

    ax.plot(t_vuelo, M, color='tab:blue', label='M(t) = v(t) / a(t)')
    ax.plot(t_vuelo, linea_Mc, color='r', linestyle='dashed',
            label='Mach crítico $M_c$')
    ax.scatter(t_c, M_c * np.ones(np.size(t_c)), color='r', marker='o',
               s=80, label='Cruce $M(t) = M_c$')
    ax.set_title('Número de Mach del AeroPy-I')
    ax.set_xlabel('Tiempo [s]')
    ax.set_ylabel('Número de Mach [-]')
    ax.set_xlim([0, 60])
    ax.set_ylim([0, 2.6])
    ax.grid(linestyle='dashed')
    ax.legend(loc='upper right')

    # Reporte numerico superpuesto en la figura
    texto = (f"M_c = {M_c:.2f}    M_max = {np.max(M):.3f} "
             f"(t = {t_vuelo[np.argmax(M)]:.2f} s)\n")
    if np.size(t_sub) == 0:
        texto = texto + "El cohete NO alcanza el Mach crítico"
    else:
        texto = texto + f"t_c (ascenso)  = {t_sub[0]:8.4f} s"
    if np.size(t_baj) > 0:
        texto = texto + f"\nt_c (descenso) = {t_baj[0]:8.4f} s"
    ax.text(1, 2.1, texto)


def dashboard_apartado4(M_c):
    """
    Crea la figura interactiva del apartado 4.
    Devuelve (fig, slider). Guarda el slider en una variable al llamarla,
    si no Python lo borra y deja de responder.
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    fig.suptitle('AeroPy-I  ·  Apartado 4: Búsqueda del régimen transónico')
    fig.subplots_adjust(bottom=0.2)              # Hueco para el Slider

    dibujar_apartado4(ax, M_c)

    # Slider del Mach critico entre 0.8 y 2.5 (exigido en el enunciado)
    ax_slider = fig.add_axes([0.15, 0.05, 0.70, 0.03])
    slider = Slider(ax_slider, 'Mach crítico $M_c$', 0.8, 2.5,
                    valinit=M_c, valstep=0.01)

    def actualizar(valor):
        """Borra la grafica y la vuelve a dibujar con el nuevo M_c."""
        ax.clear()
        dibujar_apartado4(ax, valor)
        fig.canvas.draw_idle()

    slider.on_changed(actualizar)
    return fig, slider
