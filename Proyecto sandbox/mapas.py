import matriz as mz

# guarda el tamaño y elementos de la matriz en un archivo de texto donde la primera linea es el tamaño N y las siguientes N líneas contienen los códigos de los elementos separados por espacios
def guardar_mapa(matriz, ruta):
    valida, mensaje = mz.validar_matriz(matriz)

    if not valida:
        raise ValueError("No se puede guardar el mapa: " + mensaje)

    with open(ruta, "w", encoding="utf-8") as archivo:
        archivo.write(str(len(matriz)) + "\n")

        # Leyenda de códigos de los elementos
        archivo.write("# Codigos de los elementos:\n")
        for codigo, nombre in mz.NOMBRES.items():
            archivo.write(f"# {codigo} = {nombre}\n")

        for fila in matriz:
            archivo.write(" ".join(str(x) for x in fila) + "\n")

# cargamos TXT 
def cargar_mapa(ruta):
    try:
        with open(ruta, "r", encoding="utf-8") as archivo:
            # Se ignoran líneas vacías y comentarios (leyenda).
            lineas = [
                linea.strip() for linea in archivo
                if linea.strip() and not linea.strip().startswith("#")
            ]
    except OSError:
        raise OSError("No se pudo abrir el archivo del mapa.")
    if not lineas:
        raise ValueError("El archivo está vacío.")
    # Comprobar el tamaño N.
    if not lineas[0].isdigit():
        raise ValueError("La primera línea debe contener el tamaño N.")
    n = int(lineas[0])
    if not mz.validar_n(n):
        raise ValueError(
            f"El tamaño del mapa debe estar entre {mz.N_MIN} y {mz.N_MAX}."
        )
    # Comprobar la cantidad de filas.
    if len(lineas) - 1 != n:
        raise ValueError(
            f"Se esperaban {n} filas y se encontraron {len(lineas) - 1}."
        )
    matriz = []
    # Leer los códigos de cada fila.
    for i in range(1, n + 1):
        valores = lineas[i].split()
        if len(valores) != n:
            raise ValueError(
                f"La fila {i} debe contener exactamente {n} valores."
            )
        fila = []
        for valor in valores:
            if not valor.isdigit():
                raise ValueError(
                    f"Valor no numérico '{valor}' en la fila {i}."
                )
            fila.append(int(valor))
        matriz.append(fila)
    # Validar la matriz completa.
    valida, mensaje = mz.validar_matriz(matriz)
    if not valida:
        raise ValueError(mensaje)
    return matriz

# convertimos a celdas de aire las celdas que no son aire, para reiniciar el mapa
def limpiar_mapa(matriz):
    mz.limpiar(matriz)
