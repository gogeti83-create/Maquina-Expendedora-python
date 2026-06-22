# Autor: Danilo Aaron Peñalver Martinez
# Archivo: main.py

import json
from clases import Producto

import requests

def actualizar_precios_github(inventario):
    """
    Consulta el JSON en GitHub para detectar cambios de precios.
    Actualiza el inventario local si encuentra diferencias.
    Eficiencia: O(n) donde n es la cantidad de productos.
    """
    # Usamos la URL del archivo crudo (raw) para obtener el JSON directamente
    url = "https://raw.githubusercontent.com/FernandoSapient/BPTSP05/main/productos.json"
    
    try:
        print("\nSincronizando precios con GitHub...")
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            datos_remotos = response.json()
            
            # Comparamos cada producto remoto con nuestro inventario actual
            for prod_remoto in datos_remotos:
                for prod_local in inventario:
                    if prod_remoto['cod'] == prod_local.codigo:
                        if prod_remoto['precio'] != prod_local.precio:
                            print(f"Actualizando precio de {prod_local.nombre}: ${prod_local.precio} -> ${prod_remoto['precio']}")
                            prod_local.precio = prod_remoto['precio']
            print("Sincronización completada.")
        else:
            print("No se pudo conectar a GitHub (Error al acceder al archivo).")
    except Exception as e:
        print(f"No se pudo conectar a GitHub: {e}. Usando precios locales.")

def cargar_inventario_local(ruta_archivo):
    """
    Carga la lista de productos desde un archivo JSON.
    """
    lista_productos = []
    
    try:
        with open(ruta_archivo, 'r', encoding='utf-8') as archivo:
            datos_json = json.load(archivo)
            
            # Recorremos cada elemento del JSON y creamos un objeto Producto
            for item in datos_json:
                nuevo_producto = Producto(
                    codigo=item['cod'],
                    nombre=item['prod'],
                    precio=item['precio'],
                    despedida=item['despedida'],
                    # Usamos .get() por si es la primera vez que leemos el archivo base de GitHub
                    # y estos campos aún no existen.
                    coordenada=item.get('coordenada', None),
                    cantidad=item.get('cantidad', 0)
                )
                # Si guardaste ventas previas, también las recuperamos
                nuevo_producto.ventas_totales = item.get('ventas_totales', 0)
                
                lista_productos.append(nuevo_producto)
                
            print(f"Éxito: Se cargaron {len(lista_productos)} productos desde el catálogo.")
            return lista_productos
            
    except FileNotFoundError:
        print("Archivo local no encontrado. Asumiendo máquina vacía.")
        return []
    
from clases import Producto, Tarjeta

def cargar_clientes_local(ruta_archivo):
    """
    Carga la lista de clientes desde el archivo JSON.
    Eficiencia: O(c) donde c es la cantidad de clientes.
    """
    lista_tarjetas = []
    try:
        with open(ruta_archivo, 'r', encoding='utf-8') as archivo:
            datos_json = json.load(archivo)
            
            for item in datos_json:
                # El 'id' del JSON ya viene como un número que usaremos como identificador
                nueva_tarjeta = Tarjeta(id_hash=item['id'], saldo=item['saldo'])
                lista_tarjetas.append(nueva_tarjeta)
                
            print(f"Éxito: Se cargaron {len(lista_tarjetas)} tarjetas válidas.")
            return lista_tarjetas
    except FileNotFoundError:
        print("Archivo de clientes no encontrado. No se podrán realizar ventas.")
        return []

def mostrar_catalogo(inventario):
    """
    Dibuja la matriz de productos disponibles en la consola.
    Se adapta dinámicamente a las coordenadas existentes.
    Eficiencia: O(p + f*c) donde p son los productos, f las filas y c las columnas.
    """
    matriz = {}
    columnas_usadas = set()
    filas_usadas = set()

    # Extraer solo los productos que están en la máquina y tienen stock
    for prod in inventario:
        if prod.coordenada is not None and prod.cantidad > 0:
            matriz[prod.coordenada] = prod.codigo # Guardamos el código de 5 letras [cite: 33]
            columnas_usadas.add(prod.coordenada[0].upper()) # La letra (A, B, C...)
            filas_usadas.add(int(prod.coordenada[1:]))      # El número (1, 2, 3...)

    if not matriz:
        print("\n[La máquina está vacía actualmente]")
        return

    # Ordenar para que la cuadrícula tenga sentido (A, B, C... y 1, 2, 3...)
    columnas = sorted(list(columnas_usadas))
    filas = sorted(list(filas_usadas))

    # 1. Imprimir el encabezado de las letras (centrado a 5 espacios por el código)
    encabezado = "   " # Espacio inicial para la columna de los números
    for col in columnas:
        encabezado += f" {col:^5} "
    print(encabezado)

    # 2. Imprimir cada fila con su número y los códigos
    for f in filas:
        fila_str = f"{f} |"
        for c in columnas:
            coord = f"{c}{f}"
            # Si no hay producto en esa coordenada, dejamos 5 espacios en blanco 
            codigo = matriz.get(coord, "     ") 
            fila_str += f" {codigo} "
        print(fila_str)

def modulo_restock(inventario):
    """
    Gestiona el reabastecimiento de productos en la máquina.
    Permite asignar coordenadas y sumar cantidades a productos existentes.
    """
    print("\n" + "-"*30)
    print("      MODO RESTOCK INICIADO      ")
    print("-"*30)
    
    codigo = input("Ingresa el código del producto (5 letras) o 'X' para salir: ").strip()
    
    if codigo.upper() == 'X':
        print("Saliendo del modo Restock...")
        return

    # Buscar el producto en nuestro inventario
    producto_encontrado = None
    for prod in inventario:
        if prod.codigo == codigo: # Compara respetando mayúsculas/minúsculas del JSON
            producto_encontrado = prod
            break

    if producto_encontrado:
        print(f"\nProducto encontrado: {producto_encontrado.nombre} (Stock actual: {producto_encontrado.cantidad})")
        
        # 1. Pedir y validar la coordenada
        coordenada = input("Ingresa la coordenada para colocarlo (Ej. A1, B3): ").strip().upper()
        if len(coordenada) >= 2 and coordenada[0].isalpha() and coordenada[1:].isdigit():
            # 2. Pedir y validar la cantidad
            try:
                cantidad_str = input("Ingresa la cantidad a agregar: ")
                cantidad = int(cantidad_str)
                
                if cantidad > 0:
                    producto_encontrado.coordenada = coordenada
                    producto_encontrado.cantidad += cantidad
                    print(f"\n¡Éxito! Se ubicaron {producto_encontrado.cantidad} unidades...")
                    
                    # GUARDAR CAMBIOS AQUÍ
                    guardar_inventario_local('productos.json', inventario)
                else:
                    print("Error: La cantidad debe ser mayor a 0.")
            except ValueError:
                print("Error: Debes ingresar un número entero válido.")
        else:
            print("Error: Formato de coordenada inválido. Debe ser una letra seguida de un número.")
    else:
        # Aquí más adelante irá la lógica para conectarse a GitHub si no está en el local
        print("\nEl producto no existe en el catálogo local.")
        print("(Nota: La conexión al repositorio para buscar productos nuevos se programará más adelante).")

def procesar_venta(codigo_ingresado, inventario, clientes):
    """
    Maneja el proceso de venta de un producto.
    Verifica stock, valida la tarjeta, descuenta saldos y registra ventas.
    Eficiencia: O(n + c) donde n es el inventario y c el número de clientes.
    """
    # 1. Buscar el producto
    producto = None
    for prod in inventario:
        if prod.codigo == codigo_ingresado:
            producto = prod
            break

    # 2. Validaciones iniciales del producto
    if not producto:
        print("\nError: El código ingresado no existe en el catálogo.")
        return

    if producto.cantidad <= 0:
        print(f"\nLo sentimos, '{producto.nombre}' está agotado en este momento.")
        return

    # 3. Iniciar proceso de compra
    print("\n" + "="*40)
    print(f"Producto seleccionado: {producto.nombre}")
    print(f"Precio a pagar: ${producto.precio}")
    print("="*40)

    # 4. Bucle para pedir la tarjeta
    while True:
        entrada_tarjeta = input("\nIngresa tu número de tarjeta (o 'X' para cancelar): ").strip()
        
        if entrada_tarjeta.upper() == 'X':
            print("Compra cancelada. Regresando al menú principal...")
            return

        # Intentamos convertir la entrada a entero
        try:
            tarjeta_input = int(entrada_tarjeta)
        except ValueError:
            print("Error: El número de tarjeta debe ser numérico.")
            continue

        # Buscar el cliente
        cliente_valido = None
        for cliente in clientes:
            if cliente.id_hash == tarjeta_input:
                cliente_valido = cliente
                break
        
        if cliente_valido.descontar_saldo(producto.precio):
            producto.actualizar_stock(1) 
            producto.registrar_venta()   
            
            print("\n" + "*"*40)
            print(f"¡Compra exitosa!...")
            
            # GUARDAR CAMBIOS AQUÍ
            guardar_inventario_local('productos.json', inventario)
            
            break
        
        # 5. Proceso de cobro centralizado
        if cliente_valido.descontar_saldo(producto.precio):
            # Actualizar estado de la máquina
            producto.actualizar_stock(1) 
            producto.registrar_venta()   
            
            print("\n" + "*"*40)
            print(f"¡Compra exitosa! Saldo restante: ${cliente_valido.saldo:.2f}")
            print(f"Mensaje: {producto.despedida}")
            print("*"*40)
            
            break # Salimos del bucle al terminar la venta
            
        else:
            print(f"\nError: Saldo insuficiente. Tu saldo es ${cliente_valido.saldo:.2f}")
            break # Salimos si no hay dinero

def generar_reporte(inventario):
    """
    Calcula y muestra el reporte de ventas totales y dinero recaudado.
    """
    print("\n" + "="*40)
    print("      REPORTE DE VENTAS TOTALES      ")
    print("="*40)
    
    total_recaudado = 0
    ventas_globales = 0
    
    print(f"{'Producto':<20} | {'Vendidos':<10} | {'Recaudado':<10}")
    print("-" * 45)
    
    for prod in inventario:
        if prod.ventas_totales > 0:
            recaudado_producto = prod.ventas_totales * prod.precio
            total_recaudado += recaudado_producto
            ventas_globales += prod.ventas_totales
            print(f"{prod.nombre[:18]:<20} | {prod.ventas_totales:<10} | ${recaudado_producto:<10.2f}")
            
    print("-" * 45)
    print(f"TOTAL GENERAL: {ventas_globales} unidades vendidas.")
    print(f"TOTAL RECAUDADO: ${total_recaudado:.2f}")
    print("="*40)

def guardar_inventario_local(ruta_archivo, inventario):
    """
    Guarda el estado actual del inventario (incluyendo stock y coordenadas) en el archivo JSON.
    Eficiencia: O(n) donde n es el número de productos.
    """
    datos_a_guardar = []
    
    for prod in inventario:
        # Reconstruimos el diccionario para el JSON
        producto_dict = {
            "cod": prod.codigo,
            "prod": prod.nombre,
            "precio": prod.precio,
            "despedida": prod.despedida,
            "coordenada": prod.coordenada,
            "cantidad": prod.cantidad,
            "ventas_totales": prod.ventas_totales
        }
        datos_a_guardar.append(producto_dict)

    try:
        # Usamos 'w' para sobreescribir el archivo con los datos más recientes
        with open(ruta_archivo, 'w', encoding='utf-8') as archivo:
            # indent=4 hace que el archivo se guarde ordenado y legible, no en una sola línea
            json.dump(datos_a_guardar, archivo, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"\nError crítico al intentar guardar el inventario: {e}")

def main():
    """Función principal de la máquina expendedora."""
    
    # 1. Carga inicial de datos
    inventario = cargar_inventario_local('productos.json')
    actualizar_precios_github(inventario)
    clientes = cargar_clientes_local('clientes.json')

    # 2. Bucle principal de la máquina
    while True:
        print("\n" + "="*40)
        print("--- CATÁLOGO DE PRODUCTOS ---")
        mostrar_catalogo(inventario)
        print("="*40)
        
        print("\nIntroduce el código de un producto, 'RS' para Restock, o 'RP' para Reporte.")
        
        # Validación de entrada para evitar que el programa se caiga

        try:
            opcion = input("\nPrompt> ").strip()
            
            if opcion.upper() == 'RS':
                modulo_restock(inventario)
            elif opcion.upper() == 'RP':
                generar_reporte(inventario) #LLAMADA AQUÍ
                # Lógica del reporte
            elif len(opcion) == 5: 
                # LLAMAMOS A LA FUNCIÓN DE VENTA AQUÍ
                procesar_venta(opcion, inventario, clientes)
            elif opcion.upper() == 'RP':
                generar_reporte(inventario) #LLAMADA AQUÍ    
            else:
                print("\nError: Entrada no válida. Ingresa un código de 5 letras, 'RS' o 'RP'.")
                
        except Exception as e:
            print(f"\nOcurrió un error inesperado: {e}. Intenta de nuevo.")

if __name__ == "__main__":
    main()