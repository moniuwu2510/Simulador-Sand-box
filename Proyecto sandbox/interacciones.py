# Colisiones y transformaciones:
# agua + tierra = pasto
# fuego + pasto = fuego (propagación)
# fuego que quemó pasto = tierra al apagarse
# fuego colocado en el aire = aire al apagarse
# agua + fuego = extinción.
# main.py llama a actualizar(matriz) en cada tick.

import matriz as mz
import random
DURACION_FUEGO = 20
PROBABILIDAD_PROPAGACION = 0.15

# Guarda el tiempo restante de cada fuego.
# La clave es su posición (fila, columna).
tiempos_fuego = {}

# Posiciones de fuego que provienen de pasto quemado.
# Solo estas se convierten en tierra al apagarse;
# el fuego colocado en el aire desaparece (vuelve a aire).
fuego_de_pasto = set()

# Estado del mundo al final del tick anterior.
# Sirve para saber si el usuario pintó fuego encima de pasto.
matriz_anterior = None

# actualiza la matriz según las interacciones entre elementos|
def actualizar(matriz):
    n = len(matriz)
    # Copia del estado inicial del tick.
    original = mz.copiar_matriz(matriz)
    # Identificar las posiciones que contienen fuego.
    posiciones_fuego = []
    for f in range(n):
        for c in range(n):
            if original[f][c] == mz.FUEGO:
                posiciones_fuego.append((f, c))
    # Registrar fuegos nuevos y eliminar estados antiguos.
    posiciones_actuales = set(posiciones_fuego)
    global matriz_anterior
    misma_dimension = (
        matriz_anterior is not None and len(matriz_anterior) == n
    )
    for posicion in posiciones_fuego:
        if posicion not in tiempos_fuego:
            tiempos_fuego[posicion] = DURACION_FUEGO

            # Fuego pintado por el usuario encima de pasto
            f, c = posicion
            if misma_dimension and matriz_anterior[f][c] == mz.PASTO:
                fuego_de_pasto.add(posicion)

    for posicion in list(tiempos_fuego):
        if posicion not in posiciones_actuales:
            del tiempos_fuego[posicion]
            fuego_de_pasto.discard(posicion)

    for posicion in list(fuego_de_pasto):
        if posicion not in posiciones_actuales:
            fuego_de_pasto.discard(posicion)

    # 1. Agua transforma tierra en pasto.
    for f in range(n):
        for c in range(n):

            if original[f][c] == mz.TIERRA:
                if tiene_vecino_en(original, f, c, mz.AGUA):
                    matriz[f][c] = mz.PASTO

    # 2. Actualizar los fuegos existentes.
    for f, c in posiciones_fuego:

        # Comprobar que el fuego siga existiendo.
        if matriz[f][c] != mz.FUEGO:
            continue

        # El agua extingue el fuego.
        if tiene_vecino_en(original, f, c, mz.AGUA):
            # El pasto que se estaba quemando queda como tierra.
            if (f, c) in fuego_de_pasto:
                matriz[f][c] = mz.TIERRA
            else:
                matriz[f][c] = mz.AIRE
            tiempos_fuego.pop((f, c), None)
            fuego_de_pasto.discard((f, c))
            continue

        # Reducir el tiempo de vida.
        tiempos_fuego[(f, c)] -= 1

        # Si termina su duración: el pasto quemado queda como tierra
        # y el fuego colocado en el aire simplemente desaparece.
        if tiempos_fuego[(f, c)] <= 0:
            if (f, c) in fuego_de_pasto:
                matriz[f][c] = mz.TIERRA
            else:
                matriz[f][c] = mz.AIRE
            tiempos_fuego.pop((f, c), None)
            fuego_de_pasto.discard((f, c))
            continue

        # 3. Intentar propagar el fuego.
        if random.random() < PROBABILIDAD_PROPAGACION:

            pastos = []

            for nf, nc in mz.vecinos(original, f, c):

                if (
                    original[nf][nc] == mz.PASTO
                    and matriz[nf][nc] == mz.PASTO
                ):
                    pastos.append((nf, nc))

            # Propagar hacia un pasto aleatorio.
            if pastos:
                nf, nc = random.choice(pastos)

                matriz[nf][nc] = mz.FUEGO
                tiempos_fuego[(nf, nc)] = DURACION_FUEGO
                fuego_de_pasto.add((nf, nc))

    # Guardar el estado para comparar en el siguiente tick.
    matriz_anterior = mz.copiar_matriz(matriz)

# comprobamos que tenemos en la matriz vecina del animal si hay fuego, agua o plantas
def tiene_vecino_en(matriz, fila, col, codigo):
    for f, c in mz.vecinos(matriz, fila, col):
        if matriz[f][c] == codigo:
            return True

    return False

# reinicia los contadores de fuego y el estado del mundo
def reiniciar():
    global matriz_anterior
    tiempos_fuego.clear()
    fuego_de_pasto.clear()
    matriz_anterior = None
