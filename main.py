# -*- coding: utf-8 -*-
"""
PROGRAMA PRINCIPAL - Telemetria y Dinamica de Vuelo del Cohete Sonda "AeroPy-I"

Ejecuta todos los apartados llamando a las funciones de funciones.py.
Estructura del proyecto:
    datos.py      -> datos de partida del enunciado
    funciones.py  -> funciones de todos los apartados
    main.py       -> este archivo (ejecutar este)
"""

import matplotlib.pyplot as plt

import funciones as fn


if __name__ == '__main__':

    # =========================================================================
    # APARTADO 4: Busqueda del regimen transonico
    # =========================================================================
    M_critico = 1.2   # Mach critico inicial (el Slider lo cambia entre 0.8 y 2.5)
    fn.mostrar_resultados_apartado4(M_critico)
    fig4, slider4 = fn.dashboard_apartado4(M_critico)   # guardar el slider en una variable

    # =========================================================================
    # Mostrar todas las figuras (dejar siempre al final)
    # block=True: las ventanas se quedan abiertas hasta que se cierren
    # =========================================================================
    plt.show(block=True)
