import random
import matriz as mz
import animales

# casilla libre, si es aire y no está ocupada por un animal
def libre(matriz, f, c, ocupadas):
    return mz.obtener(matriz, f, c) == mz.AIRE and (f, c) not in ocupadas

# actualizacion de arena y agua 
def actualizar(matriz):
    n = len(matriz)
    movido = [[False] * n for _ in range(n)]
    # Casillas del dibujo de los animales (no se pueden ocupar)
    ocupadas = animales.celdas_ocupadas(matriz)   # para no mover algo 2 veces en el mismo tick
    #De ABAJO hacia ARRIBA: lo que cae no se vuelve a procesar en este tick
    for f in range(n - 1, -1, -1):
        columnas = list(range(n))
        random.shuffle(columnas)               # evita que todo se cargue a un lado
        for c in columnas:
            if movido[f][c]:
                continue
            codigo = matriz[f][c]
            if codigo == mz.ARENA:
                mover_arena(matriz, f, c, movido, ocupadas)
            elif codigo == mz.AGUA:
                mover_agua(matriz, f, c, movido, ocupadas)

# movimiento de la arena, que puede caer verticalmente o diagonalmente
def mover_arena(matriz, f, c, movido, ocupadas):
    # 1. Intentar caer verticalmente.
    if libre(matriz, f + 1, c, ocupadas):
        mz.intercambiar(matriz, f, c, f + 1, c)
        movido[f + 1][c] = True
        return
    # 2. Intentar caer diagonalmente.
    lados = [-1, 1]
    random.shuffle(lados)
    for d in lados:
        diagonal_libre = (
            libre(matriz, f + 1, c + d, ocupadas)
        )
        lado_libre = (
            libre(matriz, f, c + d, ocupadas)
        )
        if diagonal_libre and lado_libre:
            mz.intercambiar(matriz, f, c, f + 1, c + d)
            movido[f + 1][c + d] = True
            return
# movimiento del agua, que puede caer verticalmente, diagonalmente o desplazarse lateralmente
def mover_agua(matriz, f, c, movido, ocupadas):

    # 1. Intentar caer verticalmente.
    if libre(matriz, f + 1, c, ocupadas):
        mz.intercambiar(matriz, f, c, f + 1, c)
        movido[f + 1][c] = True
        return

    # 2. Intentar caer diagonalmente.
    lados = [-1, 1]
    random.shuffle(lados)

    for d in lados:
        if (
            libre(matriz, f + 1, c + d, ocupadas)
            and libre(matriz, f, c + d, ocupadas)
        ):
            mz.intercambiar(matriz, f, c, f + 1, c + d)
            movido[f + 1][c + d] = True
            return

    # 3. Intentar desplazarse lateralmente.
    for d in lados:
        if libre(matriz, f, c + d, ocupadas):
            mz.intercambiar(matriz, f, c, f, c + d)
            movido[f][c + d] = True
            return
# reiniciamos estados del modulo
def reiniciar():
    return None
