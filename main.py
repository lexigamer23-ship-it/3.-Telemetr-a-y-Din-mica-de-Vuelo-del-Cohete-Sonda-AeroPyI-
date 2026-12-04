import matplotlib.pyplot as plt

import funciones as fn
from datos import (matriz_estatica, vector_cargas, voltaje_sensor,
                   fuerza_real, h_atm, T_atm, t_vuelo, v_vuelo)
from gui import interfaz


if __name__ == '__main__':

    # Apartado 1: reacciones en los apoyos de la plataforma
    reacciones = fn.balance_masas(matriz_estatica, vector_cargas)

    # Apartado 2: recta de calibración del sensor de empuje
    m, c, f_3v = fn.calibracion_motor(voltaje_sensor, fuerza_real, 3.0)

    # Apartado 3: temperatura del aire durante el ascenso
    h_vuelo, T_vuelo = fn.perfil_atmosferico(t_vuelo, h_atm, T_atm)

    # Apartado 4: instante en que el cohete alcanza Mach 1.2
    fn.mostrar_resultados_apartado4(1.2)

    # Apartado 5: aceleración del cohete y su máximo
    aceleracion, t_max, a_max = fn.acelerometro_virtual(t_vuelo, v_vuelo)

    # Apartado 6: altura del cohete durante el vuelo
    altura_total, altura_acumulada, altura_intervalos = fn.altitud_apogeo(t_vuelo, v_vuelo)

    # Resultados que necesitan las graficas de la interfaz
    resultados = {
        'apartado1': reacciones,
        'apartado2': (m, c, f_3v),
        'apartado3': (h_vuelo, T_vuelo),
        'apartado5': (aceleracion, t_max, a_max),
        'apartado6': altura_acumulada,
    }

    # Unica ventana interactiva (guardar radio y slider en variables)
    fig, radio, slider = interfaz.crear_interfaz(resultados, 'Apartado 4')

    # block=True: la ventana se queda abierta hasta que se cierre
    plt.show(block=True)
