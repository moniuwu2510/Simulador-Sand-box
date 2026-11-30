import matriz as mz
import Elementos_de_sonido as sonido
# variables globales para el control de los estados de los animales
DERECHA = 1
IZQUIERDA = -1
VELOCIDAD_MOVIMIENTO = 5
TIEMPO_COMIENDO = 20
TIEMPO_MUERTO = 40
# Dimensiones aproximadas del sprite en celdas
ANCHO_ANIMAL = 3
ALTO_ANIMAL = 2
contador = 0
estados = {}
# Plantas que puede consumir el animal
PLANTAS = (
    mz.PLANTA_1,
    mz.PLANTA_2,
    mz.PLANTA_3,
    mz.GIRASOL_1,
    mz.GIRASOL_2,
    mz.GIRASOL_3,
    mz.TOMATE_1,
    mz.TOMATE_2,
    mz.TOMATE_3
)

# validaciones
def dentro_mapa(matriz, fila, columna):
    return mz.en_limites(matriz, fila, columna)

def espacio_libre(matriz, fila, columna):
    return mz.obtener(matriz, fila, columna) == mz.AIRE

def area_animal(fila, columna):

    posiciones = []
    mitad = ANCHO_ANIMAL // 2

    for f in range(fila - ALTO_ANIMAL + 1, fila + 1):
        for c in range(columna - mitad, columna + mitad + 1):
            posiciones.append((f, c))

    return posiciones

# conjunto de celdas ocupadas por el dibujo de un animal se guarda en una sola casilla pero el dibujo ocupa varias
# para que arena, agua, semillas, plantas y otros animales no se superpongan con el dibujo
def celdas_ocupadas(matriz, excluir=None):
    ocupadas = set()
    n = len(matriz)

    for f in range(n):
        for c in range(n):
            if matriz[f][c] == mz.ANIMAL and (f, c) != excluir:
                for posicion in area_animal(f, c):
                    ocupadas.add(posicion)

    return ocupadas

# comprobamos que el area destino este libre de materiales, obstaculos y de otros animales
def puede_moverse(matriz, fila, columna, nueva_fila, nueva_columna,
                  ocupadas_otros=None):
    if ocupadas_otros is None:
        ocupadas_otros = set()
    for f, c in area_animal(nueva_fila, nueva_columna):
        if not dentro_mapa(matriz, f, c):
            return False
        # No superponerse con el dibujo de otro animal
        if (f, c) in ocupadas_otros:
            return False
        # Ignorar la posición lógica del propio animal
        if (f, c) == (fila, columna):
            continue
        if matriz[f][c] != mz.AIRE:
            return False
    return True
# estados 
def crear_estado():
    return {
        "direccion": DERECHA,
        "fotograma": 0,
        "accion": "quieto",
        "tiempo": 0
    }
# interacciones con el entorno comprueba que hay fuego, agua o plantas en el area del animal o en sus casillas vecinas
def detectar_fuego(matriz, fila, columna):
    for f, c in area_animal(fila, columna):
        if mz.obtener(matriz, f, c) == mz.FUEGO:
            return True
        if mz.tiene_vecino(matriz, f, c, mz.FUEGO):
            return True
    return False

# deteccion de plantas y agua en el area del animal o en sus casillas vecinas
def detectar_planta(matriz, fila, columna, direccion):
    distancia = ANCHO_ANIMAL // 2 + 1 # si el animal tiene 3 celdas de ancho, la pata delantera esta a 2 celdas de distancia del centro, y se revisa la columna siguiente
    c = columna + direccion * distancia
    for f in range(fila - ALTO_ANIMAL + 1, fila + 1):
        if mz.obtener(matriz, f, c) in PLANTAS:
            return (f, c)
    return None

# deteccion de agua en el area del animal o en sus casillas vecinas
def detectar_agua(matriz, fila, columna):
    mitad = ANCHO_ANIMAL // 2
    for c in range(columna - mitad, columna + mitad + 1):
        if mz.obtener(matriz, fila + 1, c) == mz.AGUA:
            return True
    return False
# deteccion de agua en la columna que el animal va a pisar por primera vez, para que no pueda entrar al agua pero si pueda alejarse si quedo con las patas traseras sobre ella
def agua_adelante(matriz, fila, columna, direccion):
    columna_delantera = columna + direccion * (ANCHO_ANIMAL // 2)
    return mz.obtener(matriz, fila + 1, columna_delantera) == mz.AGUA


# actualizacion de estados
def actualizar(matriz):
    global contador
    contador += 1
    n = len(matriz)
    mover = contador >= VELOCIDAD_MOVIMIENTO
    if mover:
        contador = 0
    posiciones = []
    nuevos_estados = {}
    # Registrar los animales existentes
    for f in range(n):
        for c in range(n):

            if matriz[f][c] == mz.ANIMAL:
                posiciones.append((f, c))
    # Actualizar cada animal
    for f, c in posiciones:
        if matriz[f][c] != mz.ANIMAL:
            continue
        estado = estados.get((f, c), crear_estado())
        # Casillas ocupadas por los demás animales
        ocupadas_otros = celdas_ocupadas(matriz, excluir=(f, c))
        direccion = estado["direccion"]
        nueva_fila = f
        nueva_columna = c
        # animal muerto, se mantiene en la misma posición hasta que desaparezca
        if estado["accion"] == "muerto":
            estado["tiempo"] -= 1
            if estado["tiempo"] <= 0:
                matriz[f][c] = mz.AIRE
            else:
                nuevos_estados[(f, c)] = estado
            continue
# muerte por fuego, si el animal esta en contacto con fuego o con una casilla vecina que tenga fuego, se activa la animacion de muerte y se reproduce el sonido de muerte
        if detectar_fuego(matriz, f, c):
            estado["accion"] = "muerto"
            estado["tiempo"] = TIEMPO_MUERTO
            sonido.reproducir("muerte")
            nuevos_estados[(f, c)] = estado
            continue
        # animal comiendo, si el animal esta comiendo, se reduce el tiempo de la accion y cuando llega a 0, se cambia a quieto
        if estado["accion"] == "comiendo":
            estado["tiempo"] -= 1
            if estado["tiempo"] <= 0:
                estado["accion"] = "quieto"
            nuevos_estados[(f, c)] = estado
            continue
# gravedad 
        if (
            espacio_libre(matriz, f + 1, c)
            and puede_moverse(matriz, f, c, f + 1, c, ocupadas_otros)
            and not detectar_agua(matriz, f + 1, c)
        ):
            nueva_fila = f + 1
            estado["accion"] = "quieto"
        # movimiento horizontal, si el animal no esta comiendo ni muerto, se calcula la nueva posicion y se actualiza el estado del animal
        elif mover:
            planta = detectar_planta(matriz, f, c, direccion)
            if planta is not None:
                pf, pc = planta
                matriz[pf][pc] = mz.AIRE
                estado["accion"] = "comiendo"
                estado["tiempo"] = TIEMPO_COMIENDO
                sonido.reproducir("comiendo")
                nuevos_estados[(f, c)] = estado
                continue
            # Calcular la siguiente posición del gato
            destino = c + direccion
            if (
                puede_moverse(matriz, f, c, f, destino, ocupadas_otros)
                and not agua_adelante(matriz, f, destino, direccion)
            ):
                nueva_columna = destino
                estado["accion"] = "caminar"
                estado["fotograma"] = 1 - estado["fotograma"]
            else:
                estado["direccion"] *= -1
                estado["accion"] = "quieto"
                estado["fotograma"] = 0
        # actualizar la posición del animal en la matriz si ha cambiado, y actualizar el estado del animal en la nueva posición
        if (nueva_fila, nueva_columna) != (f, c):
            mz.intercambiar(
                matriz,
                f,
                c,
                nueva_fila,
                nueva_columna
            )
        nuevos_estados[
            (nueva_fila, nueva_columna)
        ] = estado
    # Conservar únicamente los animales existentes
    estados.clear()
    estados.update(nuevos_estados)
# obtenemos los sprites del animal dependiendo de su estado, direccion y fotograma, si esta comiendo o muerto se muestran los sprites correspondientes
def obtener_sprite(fila, columna):
    estado = estados.get(
        (fila, columna),
        crear_estado()
    )
    if estado["accion"] == "muerto":
        return "michi_muerto.png"
    if estado["accion"] == "comiendo":
        return "michi_comiendo.png"
    if estado["direccion"] == DERECHA:
        direccion = "derecha"
    else:
        direccion = "izquierda"
    if estado["fotograma"] == 1:
        return "michi_camina_" + direccion + ".png"

    return "michi_" + direccion + ".png"
# reset 
def reiniciar():
    global contador
    contador = 0
    estados.clear()
