# -*- coding: utf-8 -*-
# =============================================================================
# INTERFAZ GRAFICA (GUI) - Telemetria y Dinamica de Vuelo del Cohete Sonda "AeroPy-I"
#
# En este archivo se construye la unica ventana interactiva del trabajo, hecha
# con matplotlib.widgets como pide el enunciado:
#     - Panel izquierdo : RadioButtons (botones) para elegir el apartado (1 a 6)
#     - Eje principal   : la grafica del apartado elegido
#     - Abajo           : Slider con el parametro fisico (solo si el apartado lo usa)
# La interfaz no calcula nada ni dibuja nada por su cuenta: al pulsar un boton
# llama a la funcion de grafica que cada uno ha hecho en funciones.py.
# =============================================================================

import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, RadioButtons

from datos import matriz_estatica, t_vuelo, voltaje_sensor, fuerza_real, h_atm, T_atm
from funciones import (dibujar_apartado1, dibujar_apartado2, dibujar_apartado3,
                       dibujar_apartado4, dibujar_apartado5, dibujar_apartado6)


#------------------------------------------------------------------------------
#funciones vista_apartado1 ... vista_apartado6
#La interfaz llama a todos los apartados de la misma forma: vista(ax, valor,
#resultados), donde ax es el eje principal, valor es lo que marca el Slider y
#resultados es el diccionario con los cálculos que main.py ha hecho al principio.
#Pero cada compañero ha hecho su función de gráfica con sus propios argumentos
#(por ejemplo, dibujar_apartado1 necesita la matriz y las reacciones). Estas
#funciones hacen de "enchufe": reciben siempre lo mismo y llaman a la gráfica de
#cada apartado con los argumentos que esa gráfica necesita. Así la interfaz no
#tiene que saber cómo está hecho cada apartado por dentro.
#Recibe: el eje (ax), el valor del Slider y el diccionario de resultados.
#Devuelve: nada, solo dibujan.
#------------------------------------------------------------------------------
def vista_apartado1(ax, valor, resultados):
    #si balance_masas no encontró solución única devuelve None y no hay nada que dibujar
    if resultados['apartado1'] is None:
        ax.set_title('Apartado 1: Reacciones en la plataforma de lanzamiento')
        ax.text(0.5, 0.5, 'El sistema no tiene solución única',
                ha='center', va='center')
        ax.set_xticks([])
        ax.set_yticks([])
    else:
        dibujar_apartado1(ax, matriz_estatica, resultados['apartado1'])


def vista_apartado2(ax, valor, resultados):
    m, c, f_3v = resultados['apartado2']
    dibujar_apartado2(ax, voltaje_sensor, fuerza_real, m, c, 3.0, f_3v)


def vista_apartado3(ax, valor, resultados):
    h_vuelo, T_vuelo = resultados['apartado3']
    dibujar_apartado3(ax, t_vuelo, h_vuelo, T_vuelo, h_atm, T_atm)


def vista_apartado4(ax, valor, resultados):
    #el apartado 4 usa el Slider: valor es el Mach crítico
    dibujar_apartado4(ax, valor)


def vista_apartado5(ax, valor, resultados):
    a, t_max, a_max = resultados['apartado5']
    dibujar_apartado5(ax, t_vuelo, a, t_max, a_max)


def vista_apartado6(ax, valor, resultados):
    dibujar_apartado6(ax, t_vuelo, resultados['apartado6'])


#------------------------------------------------------------------------------
#diccionario APARTADOS (diccionarios, clase 7)
#Aquí se dice qué hace cada botón. La clave es el texto del botón y el valor es
#una tupla con: la función vista de ese apartado, la etiqueta del Slider, su valor
#mínimo, su valor máximo, su valor inicial y el paso. Si un apartado no necesita
#Slider se pone None en la etiqueta y el Slider se esconde al pulsar su botón.
#Para añadir el apartado de un compañero solo hay que cambiar su línea.
#------------------------------------------------------------------------------
APARTADOS = {
    'Apartado 1': (vista_apartado1, None, 0.0, 1.0, 0.0, 0.01),
    'Apartado 2': (vista_apartado2, None, 0.0, 1.0, 0.0, 0.01),
    'Apartado 3': (vista_apartado3, None, 0.0, 1.0, 0.0, 0.01),
    'Apartado 4': (vista_apartado4, 'Mach crítico $M_c$', 0.8, 2.5, 1.2, 0.01),
    'Apartado 5': (vista_apartado5, None, 0.0, 1.0, 0.0, 0.01),
    'Apartado 6': (vista_apartado6, None, 0.0, 1.0, 0.0, 0.01),
}


#------------------------------------------------------------------------------
#función crear_interfaz
#Esta es la función de la interfaz gráfica que se llama desde main.py. Crea UNA
#sola ventana con tres zonas: a la izquierda los botones (RadioButtons) para
#elegir el apartado, en el centro el eje principal donde se dibuja la gráfica y
#abajo el Slider. Cuando se pulsa un botón, se borra lo que había en el eje y se
#dibuja la gráfica del apartado elegido, así nunca se superponen gráficas ni se
#abren ventanas nuevas. El Slider también se cambia: toma la etiqueta y el rango
#del apartado elegido, o se esconde si ese apartado no lo usa. Al mover el Slider
#se vuelve a dibujar la gráfica con el nuevo valor.
#Recibe: el diccionario resultados que ha preparado main.py con los cálculos de
#cada apartado, y el apartado que se ve al abrir la ventana.
#Devuelve: la figura, los botones y el Slider. Hay que guardarlos en variables al
#llamarla, porque si no Python los borra y dejan de responder.
#------------------------------------------------------------------------------
def crear_interfaz(resultados, apartado_inicial='Apartado 4'):
    fig = plt.figure(figsize=(13, 7))
    fig.suptitle('AeroPy-I  ·  Telemetría y Dinámica de Vuelo')

    #las tres zonas de la ventana: botones, gráfica y Slider
    ax_radio = fig.add_axes([0.02, 0.35, 0.13, 0.35])
    ax = fig.add_axes([0.24, 0.22, 0.72, 0.66])
    ax_slider = fig.add_axes([0.30, 0.07, 0.55, 0.03])

    #un botón por cada apartado del diccionario
    nombres = list(APARTADOS.keys())
    ax_radio.set_title('Apartado')
    radio = RadioButtons(ax_radio, nombres, active=nombres.index(apartado_inicial))

    #apartado que se está viendo y Slider actual (en un diccionario para poder
    #cambiarlos desde las funciones de abajo)
    estado = {'apartado': apartado_inicial, 'slider': None}

    #borra el eje principal y dibuja el apartado actual con el valor del Slider
    def redibujar(valor):
        ax.clear()
        APARTADOS[estado['apartado']][0](ax, valor, resultados)
        fig.canvas.draw_idle()

    #crea el Slider con la etiqueta y el rango del apartado, o lo esconde si no
    #tiene; devuelve el valor inicial con el que hay que dibujar
    def crear_slider(nombre):
        funcion, etiqueta, v_min, v_max, v_ini, paso = APARTADOS[nombre]
        ax_slider.clear()
        if etiqueta is None:
            ax_slider.set_visible(False)
            estado['slider'] = None
            return v_ini
        ax_slider.set_visible(True)
        slider = Slider(ax_slider, etiqueta, v_min, v_max,
                        valinit=v_ini, valstep=paso)
        slider.on_changed(redibujar)
        estado['slider'] = slider
        return v_ini

    #al pulsar un botón: se cambia de apartado, se prepara su Slider y se dibuja
    def cambiar_apartado(nombre):
        estado['apartado'] = nombre
        redibujar(crear_slider(nombre))

    radio.on_clicked(cambiar_apartado)
    redibujar(crear_slider(apartado_inicial))
    slider = estado['slider']
    return fig, radio, slider
