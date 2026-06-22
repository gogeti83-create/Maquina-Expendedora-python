# Autor: Danilo Aaron Peñalver Martinez
# Archivo: clases.py

class Producto:
    """
    Representa un producto físico dentro de la máquina expendedora.
    """
    def __init__(self, codigo, nombre, precio, despedida, coordenada=None, cantidad=0):
        self.codigo = codigo
        self.nombre = nombre
        self.precio = precio
        self.despedida = despedida
        self.coordenada = coordenada
        self.cantidad = cantidad
        self.ventas_totales = 0
    
    def registrar_venta(self):
        """Incrementa el contador de ventas de este producto."""
        self.ventas_totales += 1

    def actualizar_stock(self, cantidad_vendida):
        """Descuenta la cantidad vendida del stock actual."""
        if self.cantidad >= cantidad_vendida:
            self.cantidad -= cantidad_vendida
            return True
        return False
    
class Tarjeta:
    """
    Representa una tarjeta prepagada de un cliente.
    Almacena el ID cifrado y gestiona el saldo disponible.
    """
    def __init__(self, id_hash, saldo):
        self.id_hash = id_hash
        self.saldo = saldo

    def descontar_saldo(self, monto):
        """
        Descuenta el monto de la compra si hay saldo suficiente.
        Retorna True si la operación fue exitosa, False en caso contrario.
        Eficiencia: O(1)
        """
        if self.saldo >= monto:
            self.saldo -= monto
            return True
        return False

