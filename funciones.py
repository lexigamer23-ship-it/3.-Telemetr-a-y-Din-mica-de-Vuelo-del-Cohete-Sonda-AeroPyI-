
#Funciones comunes utilizadas en mas de un apartado

import numpy as np
import matplotlib.pyplot as plt

from datos import (h_atm, T_atm, t_vuelo, v_vuelo,
                   matriz_estatica, vector_cargas)


#Apartado 1

#función para calcular las soluciones del sistema de ecuaciones de la matriz estática y vector cargas
def balance_masas (A,b):

    #calcula el determinante de la matriz para saber si el sistema tiene solución única 
    determinante = np.linalg.det(A)

    #epsilon de máquina, para comparar con cero teniendo en cuenta los errores de redondeo
    epsilon = np.finfo("float").eps

    #si el determinante no es prácticamente cero, el sistema tiene solución única y se puede resolver
    if abs(determinante) > epsilon:

        #resuelve el sistema que da las tres reacciones de los apoyos
        solucion = np.linalg.solve(A,b)
        #suma las reaccione
        suma_reacciones = np.sum(solucion)
        # Muestran las reacciones y su suma en N
        print(f"Las reacciones de los apoyos son: R1 = {solucion[0]}N, R2 = {solucion[1]}N, R3 = {solucion[2]}N")
        print(f"La suma total de reacciones es = {suma_reacciones}N, peso total = {b[0]}N")
        
        #la suma de reacciones tiene que ser igual al peso que es la primera ecuación
        if suma_reacciones == b[0]:
            print("El valor de las reacciones es igual al peso total del cohete")
        else:
            print("El valor de las reacciones no es igual al peso total del cohete")
        #si la reacción más pequeña es negativa, ese apoyo tendría que tirar
        #del cohete hacia abajo. Si todas son positivas, los tres apoyos lo sostienen
        if np.min(solucion)<0:
            print(f"Por ser negativo su valor, la reacción con valor {np.min(solucion)} debe de estar tirando hacia abajo del cohete.")
        else:
            print("Por ser positivas todas las reacciones, los tres apoyos estan sosteniendo el cohete en el suelo.")
        #devuelve las reacciones para usarlas en la gráfica
        return solucion
    #si el determinante es cero, el sistema no tiene solución única y no se resuelve
    else:
        print("El sistema no tiene solución única")


#dibuja la posición de los apoyos y el valor de sus reacciones
def dibujar_apartado1(ax, A, solucion):
    ax.clear()
    x_apoyos = A[1,:]
    y_apoyos = A[2,:]
    ax.scatter(x_apoyos,y_apoyos, color = "blue", label = "Apoyos del cohete")
    ax.text(x_apoyos[0] - 1, y_apoyos[0] - 0.2, f"Apoyo 1 = {round(solucion[0], 2)}N")
    ax.text(x_apoyos[1] - 0.9, y_apoyos[1] + 0.1, f"Apoyo 2 = {round(solucion[1], 2)}N")
    ax.text(x_apoyos[2] + 0.1 , y_apoyos[2] + 0.1, f"Apoyo 3 = {round(solucion[2], 2)}N")
    ax.set_title('Ubicación de los apoyos del cohete y sus fuerzas de reacción')
    ax.set_xlabel("x [m]")
    ax.set_ylabel("y [m]")
    ax.grid()
    ax.legend(loc = "upper right")
    x_linea = np.append(x_apoyos, x_apoyos[0])
    y_linea = np.append(y_apoyos, y_apoyos[0])
    ax.plot(x_linea, y_linea, linestyle=":", color="gray")


#Apartado 2

#------------------------------------------------------------------------------
#función calibracion_motor
#Esta función calibra el sensor de empuje del motor. El sensor piezoeléctrico de
#la tobera no mide la fuerza directamente, sino un voltaje, y hay que saber qué
#fuerza corresponde a cada voltaje. Con los datos de calibración del profesor
#(voltaje_sensor y fuerza_real, sacados de datos.py) buscamos la recta de mejor
#ajuste F(V) = m*V + c por mínimos cuadrados, es decir, la recta que hace mínimo
#el error cuadrático entre la fuerza real y la que da la recta. Para hacerlo de
#forma vectorial se monta la matriz A con una columna de voltajes y otra de unos
#y se resuelve el sistema de ecuaciones normales (A^T·A)·[m, c] = A^T·F con
#np.linalg.solve, como en la regresión lineal de la clase 16. Con la recta ya
#calculada se estima el empuje para una lectura de 3.0 V y se escribe en la
#terminal la recta, ese empuje y lo que significa la pendiente.
#Recibe: los voltajes del sensor, las fuerzas reales y el voltaje que queremos
#evaluar (3.0 V por defecto).
#Devuelve: la pendiente m, la ordenada c y el empuje estimado para ese voltaje.
#------------------------------------------------------------------------------
def calibracion_motor(voltaje_sensor, fuerza_real, v_eval=3.0):
    # Ajuste por mínimos cuadrados de forma vectorial: F(V) = m*V + c
    # Matriz con columna de voltajes y columna de unos
    A = np.column_stack((voltaje_sensor, np.ones_like(voltaje_sensor)))

    # Resolvemos el sistema normal (A^T @ A) * [m, c] = A^T @ fuerza_real
    m, c = np.linalg.solve(A.T @ A, A.T @ fuerza_real)

    # Empuje estimado para V = 3.0 V
    f_3v = m * v_eval + c

    # Interpretación física
    print(
        f"Recta de calibración: F(V) = {m:.4f}*V + {c:.4f} | "
        f"Empuje a {v_eval:.1f} V: {f_3v:.2f} kN. "
        f"Cada voltio del sensor equivale a {m:.2f} kN de empuje."
    )

    return m, c, f_3v


#------------------------------------------------------------------------------
#función dibujar_apartado2
#Esta es la gráfica del apartado 2, la que llama la interfaz gráfica al pulsar el
#botón del apartado 2. Dibuja en el eje que le pasa la interfaz los datos
#experimentales de calibración como puntos, la recta de ajuste que ha calculado
#calibracion_motor por encima de ellos y un punto con el empuje estimado a 3.0 V.
#También escribe en la esquina un recuadro con la pendiente, la ordenada y el
#empuje a 3.0 V. No abre ninguna ventana nueva: dibuja en el eje de la interfaz.
#Recibe: el eje (ax), los voltajes y fuerzas de calibración, la pendiente m, la
#ordenada c, el voltaje evaluado y el empuje estimado en ese voltaje.
#Devuelve: nada, solo dibuja.
#------------------------------------------------------------------------------
def dibujar_apartado2(ax, voltaje_sensor, fuerza_real, m, c, v_eval, f_3v):
    # Puntos de la recta de ajuste entre el voltaje mínimo y el máximo
    v_linea = np.linspace(np.min(voltaje_sensor), np.max(voltaje_sensor), 100)
    f_linea = m * v_linea + c

    # Representar la recta superpuesta a los datos experimentales
    ax.scatter(voltaje_sensor, fuerza_real, label="Datos experimentales")
    ax.plot(v_linea, f_linea, label=f"Recta ajuste: F = {m:.2f}V + {c:.2f}")
    ax.scatter([v_eval], [f_3v], label=f"V = {v_eval:.1f} V -> {f_3v:.2f} kN")

    # Recuadro con los resultados en la esquina de la gráfica
    ax.text(
        0.05,
        0.95,
        f"m = {m:.3f}\nc = {c:.3f}\nF(3.0 V) = {f_3v:.2f}",
        transform=ax.transAxes,
        va="top",
        bbox=dict(boxstyle="round", alpha=0.8),
    )

    ax.set_title("Apartado 2: Calibración del Motor")
    ax.set_xlabel("Voltaje [V]")
    ax.set_ylabel("Empuje [kN]")
    ax.legend(loc="lower right")
    ax.grid(True)


#Apartado 3

#------------------------------------------------------------------------------
#función perfil_atmosferico
#Esta función calcula la temperatura del aire que va notando el cohete a lo largo
#de todo el vuelo. El enunciado nos dice que supongamos que la altura del cohete
#crece de forma lineal con el tiempo, h(t) = 300·t (una aproximación para los
#primeros instantes), así que primero se calcula la altura en cada instante de
#t_vuelo multiplicando el vector de tiempos por 300. Después, como la tabla de la
#atmósfera estándar del profesor (h_atm y T_atm, de datos.py) solo da la
#temperatura cada 2000 m, se interpola la temperatura en todas esas alturas a la
#vez con numpy.interp, que es lo que pide el enunciado. Por encima de la última
#altura de la tabla (14000 m) np.interp deja la última temperatura, 216.65 K,
#que coincide con la zona isoterma de la baja estratosfera. Al final escribe en la
#terminal la altura y la temperatura al principio y al final del vuelo y la frase
#con la interpretación física.
#Recibe: el vector de tiempos de vuelo, las alturas de la tabla y las
#temperaturas de la tabla.
#Devuelve: el vector de alturas y el vector de temperaturas durante el vuelo
#(también sirven para comparar con el apartado 4).
#------------------------------------------------------------------------------
def perfil_atmosferico(t_vuelo, h_atm, T_atm):
    #calculo de la altitud
    h_vuelo = 300 * t_vuelo

    #interpolacion de la temperatura para conseguir la grafica
    T_vuelo = np.interp(h_vuelo, h_atm, T_atm)

    #resultados al principio y al final del vuelo
    print(f"Altitud inicial: {h_vuelo[0]:.1f} m -> Temperatura: {T_vuelo[0]:.2f} K")
    print(f"Altitud final: {h_vuelo[-1]:.1f} m -> Temperatura: {T_vuelo[-1]:.2f} K")

    #interpretación física del resultado
    interpretacion = (
        "Interpretación física: La temperatura desciende linealmente en la troposfera "
        "hasta alcanzar la tropopausa (~11-12 km), donde se estabiliza en 216.65 K "
        "(región isoterma de la baja estratosfera)."
    )
    print(interpretacion)

    #return vectores. sirven para el Apartado 4
    return h_vuelo, T_vuelo


#------------------------------------------------------------------------------
#función dibujar_apartado3
#Esta es la gráfica del apartado 3, la que llama la interfaz gráfica al pulsar el
#botón del apartado 3. Dibuja en el eje que le pasa la interfaz cómo cambia la
#temperatura que nota el cohete a lo largo del tiempo de vuelo (la curva que ha
#calculado perfil_atmosferico) y, encima, los puntos de la tabla de la atmósfera
#estándar puestos en el instante en que el cohete pasa por cada altura
#(t = h/300), para que se vea que la curva pasa por los datos tabulados. También
#escribe en la gráfica un texto resumen con la temperatura inicial y final. No
#abre ninguna ventana nueva: dibuja en el eje de la interfaz.
#Recibe: el eje (ax), el vector de tiempos, las alturas y temperaturas durante el
#vuelo, y las alturas y temperaturas de la tabla.
#Devuelve: nada, solo dibuja.
#------------------------------------------------------------------------------
def dibujar_apartado3(ax, t_vuelo, h_vuelo, T_vuelo, h_atm, T_atm):
    #Con ax.clear limpiamos la gráfica cada vez que cambiamos de apartado
    ax.clear()

    #Aquí creamos los detalles de nuestar grafica (fondo, ejes, color...)
    ax.plot(t_vuelo, T_vuelo, color='tab:blue', linewidth=2, label='Temperatura interpolada T(t)')

    # Aqui definimos el espacio de la gráfica, es decir hasta donde llega a representar (por ejemplo de 0 a 1000 m)
    t_tabla = h_atm / 300.0
    ax.scatter(t_tabla, T_atm, color='tab:red', zorder=5, label='Datos tabulados atmósfera')

    # 4. Formato de ejes, título y cuadrícula
    ax.set_title('Apartado 3: Evolución Térmica durante el Ascenso')
    ax.set_xlabel('Tiempo de vuelo t [s]')
    ax.set_ylabel('Temperatura ambiente T [K]')
    ax.grid(True, linestyle='--', alpha=0.6)
    ax.legend(loc='upper right')

    # 5. Texto resumen para el dashboard (reporte numérico en la gráfica)
    resumen = (
        f"T inicial (0 km): {T_vuelo[0]:.2f} K\n"
        f"T final ({h_vuelo[-1]/1000:.1f} km): {T_vuelo[-1]:.2f} K"
    )
    ax.text(30, 270, resumen)


#Apartado 4 

#constantes del aire en el S.I

gamma = 1.4      # [-]
R_aire = 287.0   # [J/(kg K)]

#------------------------------------------------------------------------------
#función trapecio_acumulado
#Esta función calcula la altura del cohete en cada instante del vuelo a partir de
#su velocidad. La altura es la integral de la velocidad respecto del tiempo, y como
#solo tenemos la velocidad medida en 1200 instantes (no una fórmula que integrar),
#la integral se hace con el método del trapecio de la clase 18: entre cada dos
#medidas seguidas se forma un trapecio cuya área es lo que sube el cohete en ese
#intervalo. Para tener la altura en cada instante hay que ir sumando las áreas de
#todos los trapecios anteriores (integral acumulada). Esa suma se hace de golpe
#multiplicando una matriz triangular inferior de unos por el vector de áreas, igual
#que en el apartado 6, así no hace falta ningún bucle.
#Recibe: el vector de tiempos y el vector de velocidades (mismo tamaño).
#Devuelve: un vector con la altura en cada instante (empieza en 0 m).
#------------------------------------------------------------------------------
def trapecio_acumulado(tiempo, velocidad):
    #tiempo entre dos medidas seguidas, como están equiespaciadas vale siempre lo mismo
    paso_tiempo = tiempo[1] - tiempo[0]
    #área de cada trapecio usando el lado izquierdo velocidad[:-1] y el derecho velocidad[1:]
    #así se calculan todos los trapecios a la vez, sin for
    areas_trapecios = paso_tiempo / 2 * (velocidad[:-1] + velocidad[1:])
    #matriz triangular inferior de unos. Al multiplicarla por el vector de áreas,
    #cada fila suma las áreas hasta esa posición, así tenemos la integral hasta ahí
    matriz_triangular = np.tril(np.ones((len(areas_trapecios), len(areas_trapecios))))
    #se añade un 0 al principio porque en el primer punto todavía no hay área
    return np.append(0.0, matriz_triangular.dot(areas_trapecios))


#------------------------------------------------------------------------------
#función interpolacion_lineal
#Esta función sirve para saber la temperatura del aire a cualquier altura. La tabla
#de la atmósfera estándar que da el profesor solo tiene la temperatura cada 2000 m,
#pero el cohete pasa por todas las alturas intermedias. Para cada altura del cohete
#buscamos entre qué dos puntos de la tabla está (su tramo) y calculamos la
#temperatura con el polinomio interpolador de Lagrange de dos puntos de la clase 15,
#que es la recta que une esos dos puntos. Como la tabla va de 2000 en 2000 m, el
#tramo se saca dividiendo la altura entre 2000 y quedándonos con la parte entera,
#así se hace para todas las alturas a la vez. Si el cohete sube por encima de la
#tabla (más de 14000 m) se le da la temperatura del último punto, 216.65 K, que es
#lo correcto porque entre 11 y 20 km la temperatura de la atmósfera es constante.
#Recibe: las alturas de la tabla, las temperaturas de la tabla y las alturas del
#cohete en las que queremos saber la temperatura.
#Devuelve: un vector con la temperatura en cada altura del cohete.
#------------------------------------------------------------------------------
def interpolacion_lineal(alturas_tabla, temperaturas_tabla, alturas_cohete):
    #número de puntos de la tabla y separación entre ellos (todos están igual de separados)
    num_puntos_tabla = np.size(alturas_tabla)
    salto_altura = alturas_tabla[1] - alturas_tabla[0]

    #copia de las alturas del cohete para no cambiar el vector original
    alturas_limitadas = np.copy(alturas_cohete)
    #si alguna altura se sale de la tabla se le pone el valor del extremo
    #(por encima de 14000 m la temperatura ya es constante, 216.65 K)
    alturas_limitadas[alturas_limitadas > alturas_tabla[-1]] = alturas_tabla[-1]
    alturas_limitadas[alturas_limitadas < alturas_tabla[0]] = alturas_tabla[0]

    #tramo de la tabla en el que cae cada altura, como la tabla va de salto_altura en salto_altura
    #basta con dividir y quedarnos con la parte entera
    tramo = np.floor((alturas_limitadas - alturas_tabla[0]) / salto_altura).astype(int)
    #el último punto de la tabla se calcula con el último tramo para no salirnos del vector
    tramo[tramo > num_puntos_tabla - 2] = num_puntos_tabla - 2

    #alturas y temperaturas de los dos extremos del tramo de cada punto
    altura_inicio, altura_fin = alturas_tabla[tramo], alturas_tabla[tramo + 1]
    temp_inicio, temp_fin = temperaturas_tabla[tramo], temperaturas_tabla[tramo + 1]
    #polinomio de Lagrange de dos puntos, que es la recta que une los dos extremos
    return (temp_inicio * (alturas_limitadas - altura_fin) / (altura_inicio - altura_fin)
            + temp_fin * (alturas_limitadas - altura_inicio) / (altura_fin - altura_inicio))


#------------------------------------------------------------------------------
#función numero_mach
#Esta función junta los pasos anteriores para calcular el número de Mach del cohete
#en todo el vuelo. El Mach es la velocidad del cohete dividida entre la velocidad
#del sonido, pero la velocidad del sonido no es fija: depende de la temperatura del
#aire, a = raíz(gamma*R*T), y la temperatura depende de la altura. Por eso primero
#saca la altura integrando la velocidad (trapecio_acumulado), después la temperatura
#a esa altura (interpolacion_lineal), luego la velocidad del sonido y por último el
#Mach. Todo se hace con vectores, así que se calculan los 1200 instantes de una vez.
#Recibe: el vector de tiempos y el vector de velocidades del cohete.
#Devuelve: la altura, la temperatura, la velocidad del sonido y el Mach en cada
#instante (cuatro vectores).
#------------------------------------------------------------------------------
def numero_mach(tiempo, velocidad):
    #altura en cada instante integrando la velocidad con el trapecio
    altura = trapecio_acumulado(tiempo, velocidad)
    #temperatura del aire a esa altura sacada de la tabla de la atmósfera estándar
    temperatura = interpolacion_lineal(h_atm, T_atm, altura)
    #velocidad del sonido a esa temperatura, a = raíz(gamma*R*T)
    vel_sonido = np.sqrt(gamma * R_aire * temperatura)
    #número de Mach, velocidad del cohete entre velocidad del sonido
    mach = velocidad / vel_sonido
    #devuelve la altura, la temperatura, la velocidad del sonido y el Mach
    return altura, temperatura, vel_sonido, mach


#------------------------------------------------------------------------------
#función cruces_por_cero
#Esta función busca los instantes en los que unos valores pasan por cero, que es lo
#que hace falta para resolver la ecuación no lineal M(t) = Mach crítico (se le pasa
#M(t) - Mach crítico y se buscan sus ceros). Como en el método de la bisección de la
#clase 19, sabemos que hay un cero entre dos medidas seguidas si los valores cambian
#de signo. Con máscaras de NumPy comparamos todos los intervalos a la vez y
#separamos los cruces de subida (pasa de negativo a positivo, el cohete supera el
#Mach crítico) y los de bajada (pasa de positivo a negativo, el cohete vuelve a estar
#por debajo). Para saber el instante exacto dentro del intervalo se traza la recta
#entre los dos puntos y se mira dónde corta el cero, como en el método de la secante.
#Recibe: el vector de tiempos y el vector de valores de la función.
#Devuelve: dos vectores, los instantes de los cruces de subida y los de bajada.
#------------------------------------------------------------------------------
def cruces_por_cero(tiempo, valores):
    #instante y valor de la izquierda y de la derecha de cada intervalo
    #así se comparan todos los intervalos a la vez, sin for
    tiempo_izq, tiempo_der = tiempo[:-1], tiempo[1:]
    valor_izq, valor_der = valores[:-1], valores[1:]

    #máscaras de los intervalos donde la función cambia de signo, como en la bisección
    #subida: pasa de negativo a positivo / bajada: pasa de positivo a negativo
    mascara_subida = (valor_izq < 0) & (valor_der >= 0)
    mascara_bajada = (valor_izq >= 0) & (valor_der < 0)

    #en cada intervalo se traza la recta entre los dos puntos (como en la secante)
    #y se calcula dónde corta el cero
    tiempos_corte = tiempo_izq - valor_izq * (tiempo_der - tiempo_izq) / (valor_der - valor_izq)
    #devuelve solo los cortes de los intervalos donde de verdad cambia el signo
    return tiempos_corte[mascara_subida], tiempos_corte[mascara_bajada]


#------------------------------------------------------------------------------
#función resolver_apartado4
#Esta es la función principal del apartado 4. Con los datos de vuelo del profesor
#(t_vuelo y v_vuelo, sacados de datos.py) calcula el Mach del cohete en todo el vuelo
#con numero_mach y después busca los instantes en los que el Mach es igual al Mach
#crítico con cruces_por_cero. El enunciado pide el instante t_c en el que el cohete
#alcanza Mach 1.2, que es el primer cruce de subida, pero también devolvemos el de
#bajada porque el cohete acelera, supera ese Mach y luego frena por debajo de él.
#Recibe: el Mach crítico que queremos buscar (el Slider de la GUI lo cambia).
#Devuelve: la altura, la temperatura, la velocidad del sonido, el Mach, los
#instantes de subida y los instantes de bajada.
#------------------------------------------------------------------------------
def resolver_apartado4(mach_critico):
    #altura, temperatura, velocidad del sonido y Mach en todo el vuelo
    altura, temperatura, vel_sonido, mach = numero_mach(t_vuelo, v_vuelo)
    #instantes en los que mach - mach_critico pasa por cero, es decir, cuando mach = mach_critico
    tiempo_subida, tiempo_bajada = cruces_por_cero(t_vuelo, mach - mach_critico)
    #devuelve todo para poder usarlo en los print y en la gráfica
    return altura, temperatura, vel_sonido, mach, tiempo_subida, tiempo_bajada


#------------------------------------------------------------------------------
#función interpretacion_apartado4
#Esta función escribe la frase que explica el sentido físico del resultado, que es
#lo que pide el enunciado además de los números. Mira si el cohete llega al Mach
#crítico o no, y si llega, cuánto tiempo va por encima de él. También indica si en
#ese tramo el cohete va más rápido que el sonido (supersónico, si el Mach crítico es
#1 o más) o cerca de la velocidad del sonido (transónico, si es menor que 1).
#Recibe: el vector de Mach, los instantes de subida y de bajada y el Mach crítico.
#Devuelve: un texto con la interpretación, para imprimirlo en la terminal.
#------------------------------------------------------------------------------
def interpretacion_apartado4(mach, tiempo_subida, tiempo_bajada, mach_critico):
    #se redondea el Mach crítico porque el Slider a veces da valores como 1.2000000000000002
    mach_critico = round(mach_critico, 2)
    #si no hay cruce de subida, el cohete nunca llega al Mach crítico
    if np.size(tiempo_subida) == 0:
        return (f"Como el Mach máximo del cohete es {round(np.max(mach), 3)}, que es menor que {mach_critico}, "
                f"el cohete nunca llega a ir tan rápido.")
    #si el Mach crítico es mayor o igual que 1, por encima de él el cohete va más rápido que el sonido
    #si es menor que 1, el cohete va un poco más lento que el sonido (transónico)
    if mach_critico >= 1:
        regimen = "va más rápido que el sonido (supersónico)"
    else:
        regimen = "va como mínimo casi a la velocidad del sonido (transónico)"
    #si también hay cruce de bajada, el cohete supera el Mach crítico durante un tiempo y luego frena
    if np.size(tiempo_bajada) > 0:
        return (f"El cohete va por encima de Mach {mach_critico} durante {round(tiempo_bajada[0] - tiempo_subida[0], 2)}s, "
                f"entre los {round(tiempo_subida[0], 2)}s y los {round(tiempo_bajada[0], 2)}s,\ny en ese tiempo {regimen}.\n"
                f"Primero acelera hasta pasar de Mach {mach_critico} y luego va frenando hasta bajar otra vez de él.")
    #si solo hay cruce de subida, a partir de ese instante ya no vuelve a bajar del Mach crítico
    return (f"A partir de los {round(tiempo_subida[0], 2)}s el cohete va por encima de Mach {mach_critico} "
            f"hasta el final, y en ese tiempo {regimen}.")


#------------------------------------------------------------------------------
#función mostrar_resultados_apartado4
#Esta función es la que se llama desde main.py para enseñar en la terminal los
#resultados del apartado 4. Resuelve el apartado para el Mach crítico que se le pasa
#y escribe el Mach máximo que alcanza el cohete y cuándo, el instante t_c en el que
#llega al Mach crítico, el instante en el que vuelve a bajar de él y, al final, la
#frase con la interpretación física que da interpretacion_apartado4.
#Recibe: el Mach crítico (en el enunciado, 1.2).
#Devuelve: nada, solo escribe los resultados por pantalla.
#------------------------------------------------------------------------------
def mostrar_resultados_apartado4(mach_critico):
    #resuelve el apartado con el Mach crítico que le pasamos
    altura, temperatura, vel_sonido, mach, tiempo_subida, tiempo_bajada = resolver_apartado4(mach_critico)
    #Mach máximo que alcanza el cohete y el instante en el que lo alcanza
    print(f"El Mach máximo que alcanza el cohete es {round(np.max(mach), 3)} a los {round(t_vuelo[np.argmax(mach)], 2)}s")
    #si no hay ningún cruce de subida el cohete no llega a ese Mach
    if np.size(tiempo_subida) == 0:
        print(f"El cohete no llega a alcanzar el Mach crítico de {mach_critico}")
    else:
        print(f"El cohete alcanza el Mach crítico de {mach_critico} a los {round(tiempo_subida[0], 4)}s")
    #si hay cruce de bajada, es cuando el cohete vuelve a bajar de ese Mach
    if np.size(tiempo_bajada) > 0:
        print(f"El cohete vuelve a bajar del Mach crítico de {mach_critico} a los {round(tiempo_bajada[0], 4)}s")
    #frase con la interpretación física del resultado
    print(interpretacion_apartado4(mach, tiempo_subida, tiempo_bajada, mach_critico))


#------------------------------------------------------------------------------
#función dibujar_apartado4
#Esta es la gráfica del apartado 4, la que llama la interfaz gráfica cuando se pulsa
#el botón del apartado 4 y cada vez que se mueve el Slider. Dibuja en el eje que le
#pasa la interfaz la curva del Mach del cohete a lo largo del vuelo, una línea
#horizontal discontinua con el Mach crítico y un punto rojo en cada cruce entre las
#dos, que son los instantes que buscamos. Además pone encima de la gráfica un texto
#con el Mach crítico, el Mach máximo y los instantes de los cruces, que cambia solo
#al mover el Slider. No abre ninguna ventana nueva: dibuja en el eje de la interfaz.
#Recibe: el eje donde dibujar (ax) y el Mach crítico que marca el Slider.
#Devuelve: nada, solo dibuja.
#------------------------------------------------------------------------------
def dibujar_apartado4(ax, mach_critico):
    #resuelve el apartado con el Mach crítico que marca el Slider
    altura, temperatura, vel_sonido, mach, tiempo_subida, tiempo_bajada = resolver_apartado4(mach_critico)
    #junta los cruces de subida y de bajada para dibujarlos todos
    todos_los_cruces = np.append(tiempo_subida, tiempo_bajada)
    #vector con el valor del Mach crítico en todos los instantes para dibujar la línea horizontal
    linea_mach_critico = mach_critico * np.ones(np.size(t_vuelo))

    ax.plot(t_vuelo, mach, color='tab:blue', label='M(t) = v(t) / a(t)')
    ax.plot(t_vuelo, linea_mach_critico, color='r', linestyle='dashed',
            label='Mach crítico $M_c$')
    #puntos rojos en los cruces, todos a la altura del Mach crítico
    ax.scatter(todos_los_cruces, mach_critico * np.ones(np.size(todos_los_cruces)), color='r', marker='o',
               s=80, label='Cruce $M(t) = M_c$')
    ax.set_title('Apartado 4: Búsqueda del régimen transónico')
    ax.set_xlabel('Tiempo [s]')
    ax.set_ylabel('Número de Mach [-]')
    ax.set_xlim([0, 60])
    ax.set_ylim([0, 2.6])
    ax.grid(linestyle='dashed')
    ax.legend(loc='upper right')

    #texto con los resultados que se pone encima de la gráfica
    #y se actualiza cada vez que se mueve el Slider
    texto = (f"M_c = {mach_critico:.2f}    M_max = {np.max(mach):.3f} "
             f"(t = {t_vuelo[np.argmax(mach)]:.2f} s)\n")
    if np.size(tiempo_subida) == 0:
        texto = texto + "El cohete NO alcanza el Mach crítico"
    else:
        texto = texto + f"t_c (ascenso)  = {tiempo_subida[0]:8.4f} s"
    if np.size(tiempo_bajada) > 0:
        texto = texto + f"\nt_c (descenso) = {tiempo_bajada[0]:8.4f} s"
    ax.text(1, 2.1, texto)


#Apartado 5

#------------------------------------------------------------------------------
#función acelerometro_virtual
#Esta función hace de acelerómetro: calcula la aceleración longitudinal del cohete
#a partir de su velocidad, ya que la aceleración es la derivada de la velocidad
#respecto del tiempo, a = dv/dt. Como solo tenemos la velocidad medida en 1200
#instantes, la derivada se calcula con diferencias finitas (clase 17). En los
#puntos interiores se usan diferencias centradas de segundo orden, que restan la
#velocidad del punto siguiente y la del anterior y dividen entre el tiempo entre
#ellos; así se calculan todos los puntos interiores a la vez con slicing, sin for.
#En el primer punto no hay punto anterior, así que se usa la diferencia
#adelantada, y en el último no hay siguiente, así que se usa la atrasada (las dos
#de primer orden). Por último busca el instante de máxima aceleración, que es
#cuando el motor da el empuje neto máximo, y lo escribe en la terminal.
#Recibe: el vector de tiempos y el vector de velocidades (de datos.py).
#Devuelve: el vector de aceleraciones, el instante de aceleración máxima y el valor
#de esa aceleración máxima.
#------------------------------------------------------------------------------
def acelerometro_virtual(t_vuelo, v_vuelo):
    t = np.asarray(t_vuelo, dtype=float)
    v = np.asarray(v_vuelo, dtype=float)

    a = np.zeros_like(v)

    # Puntos interiores: diferencias centradas de segundo orden
    a[1:-1] = (v[2:] - v[:-2]) / (t[2:] - t[:-2])

    # Extremos: diferencias adelantada (inicio) y atrasada (final) de primer orden
    a[0] = (v[1] - v[0]) / (t[1] - t[0])
    a[-1] = (v[-1] - v[-2]) / (t[-1] - t[-2])

    # Instante de máxima aceleración (empuje máximo del motor)
    idx_max = np.argmax(a)
    t_max = t[idx_max]
    a_max = a[idx_max]

    print(
        f"Aceleración máxima de {a_max:.2f} m/s^2 en t = {t_max:.2f} s "
        "(instante de máximo empuje neto del motor)."
    )

    return a, t_max, a_max


#------------------------------------------------------------------------------
#función dibujar_apartado5
#Esta es la gráfica del apartado 5, la que llama la interfaz gráfica al pulsar el
#botón del apartado 5. Dibuja en el eje que le pasa la interfaz cómo cambia la
#aceleración longitudinal del cohete a lo largo del vuelo, marca con un punto el
#instante de aceleración máxima y escribe en la esquina un recuadro con el valor
#de esa aceleración y el instante en que ocurre. No abre ninguna ventana nueva:
#dibuja en el eje de la interfaz.
#Recibe: el eje (ax), el vector de tiempos, el vector de aceleraciones, el
#instante de aceleración máxima y el valor de la aceleración máxima.
#Devuelve: nada, solo dibuja.
#------------------------------------------------------------------------------
def dibujar_apartado5(ax, t, a, t_max, a_max):
    ax.plot(t, a, label="Aceleración longitudinal a_long(t)")
    ax.scatter(
        [t_max], [a_max], label=f"Máximo: {a_max:.2f} m/s^2 en t = {t_max:.2f} s"
    )

    # Recuadro con los resultados en la esquina de la gráfica
    # (en el centro de arriba para no tapar el máximo, que está en t = 0)
    ax.text(
        0.35,
        0.95,
        f"a_max = {a_max:.2f} m/s^2\nt_max = {t_max:.2f} s",
        transform=ax.transAxes,
        va="top",
        bbox=dict(boxstyle="round", alpha=0.8),
    )

    ax.set_title("Apartado 5: Acelerómetro Virtual")
    ax.set_xlabel("Tiempo [s]")
    ax.set_ylabel("Aceleración [m/s^2]")
    ax.legend(loc="upper right")
    ax.grid(True)


#Apartado 6
 
def altitud_apogeo (t_vuelo, v_vuelo):
    #lado izquierdo de cada trapecio
    v_vuelo_izquierda = v_vuelo[:-1]
    #lado derecho de cada trapecio (v_i+1)
    #así se tienen los dos lados de los 1199 trapecios a la vez, sin for
    v_vuelo_derecha = v_vuelo[1:]
    #media de los dos lados de cada trapecio
    suma_velocidades = v_vuelo_izquierda + v_vuelo_derecha
    velocidad_media = suma_velocidades/2
    #incremento del tiempo calculado a partir de los datos
    intervalo_tiempo = t_vuelo[1]-t_vuelo[0]


    # Área de cada trapecio que es lo que sube el cohete en cada intervalo
    altura_intervalos_vector = (velocidad_media)*(intervalo_tiempo)

    # Matriz triangular inferior de unos. Al multiplicarla por un vector, cada fila suma
    # los elementos hasta esa posición
    M = np.tril(np.ones((len(altura_intervalos_vector), len(altura_intervalos_vector))))

    #altura en cada instante: suma de los trapecios hasta ese instante.
    #se añade un 0 al principio porque en t = 0 el cohete aún no ha subido,
    #y así el vector tiene 1200 valores
    altura_acumulada = np.append(0, M.dot(altura_intervalos_vector))
    
    #altura a los 60 s que es el último valor de la altura acumulada
    altura_total = altura_acumulada[-1]

    #Resultado con unidades e interpretación física
    print(f"La altura total alcanzada por el cohete a los 60s es: {round(altura_total, 2)}m")

    print("La velocidad es positiva todo el rato, a si que el cohete no deja de subir en ningún momento dentro de este intervalo de 60s")

    #Devuelve la altura total, el vector de alturas y lo que sube en cada intervalo
    return altura_total, altura_acumulada, altura_intervalos_vector


# Dibuja la trayectoria.
def dibujar_apartado6 (ax,t_vuelo,altura_total):
    ax.set_title("Trayectoria del cohete")
    ax.clear()
    ax.plot(t_vuelo, altura_total, color = "blue", label = "Trayectoria del cohete")
    ax.scatter(t_vuelo[-1],altura_total[-1], color ="orange", label = "Cohete")
    ax.text(64 , altura_total[-1]-300, "altura máxima")
    ax.text(64 , altura_total[-1]-1300, f"{round(altura_total[-1], 2)} m")
    ax.set_xlabel("tiempo de vuelo (s)")
    ax.set_ylabel("altura (m)")
    ax.grid()
    ax.legend(loc = "upper left")
