from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from laberinto.orientaciones import Norte, Sur, Este, Oeste
from laberinto.estados import EstadoPuerta, Cerrada
from laberinto.excepciones import ParedException, PuertaCerradaException

from laberinto.formas import Forma, Cuadrado

# --- COMPONENT ---
class ElementoMapa(ABC):
    @abstractmethod
    def entrar(self, ente) -> None:
        pass
    
    @abstractmethod
    def aceptar(self, visitor) -> None:
        pass
    
    @abstractmethod
    def es_habitacion(self) -> bool:
        return False

# --- COMPOSITE ---
class Contenedor(ElementoMapa):
    def __init__(self):
        self.hijos: List[ElementoMapa] = []
        self.forma: Forma = Cuadrado()
        self.id_contenedor: int = 0

    def poner_en_orientacion(self, elemento: ElementoMapa, orientacion):
        self.forma.poner_en_orientacion(elemento, orientacion)

    def obtener_elemento_en(self, orientacion) -> Optional[ElementoMapa]:
        return self.forma.obtener_elemento(orientacion)

    def agregar_hijo(self, elemento: ElementoMapa):
        self.hijos.append(elemento)

    def aceptar(self, visitor) -> None:
        visitor.visitar_contenedor(self)
        for hijo in self.hijos:
            hijo.aceptar(visitor)
        for orientacion in self.forma.orientaciones:
            elemento = self.obtener_elemento_en(orientacion)
            if elemento and not elemento.es_habitacion(): # Evitar recursión infinita
                elemento.aceptar(visitor)

    def es_habitacion(self) -> bool:
        return False

class Habitacion(Contenedor):
    def __init__(self, id_hab: int):
        super().__init__()
        self.id_contenedor = id_hab
        self.visitada = False # Para la Niebla de Guerra (Avanzada)
        self.objetos = [] # Lista de objetos en el suelo

    def entrar(self, ente) -> None:
        self.visitada = True
        print(f"{ente.nombre} ha entrado en la Habitación {self.id_contenedor}.")
        ente.posicion = self
        
        # Si hay objetos y el ente es Personaje, los recoge
        if hasattr(ente, 'inventario') and self.objetos:
            for obj in self.objetos:
                ente.inventario.append(obj)
                print(f"{ente.nombre} ha recogido: {obj.__class__.__name__}!")
            self.objetos = [] # Vaciamos el suelo

    def es_habitacion(self) -> bool:
        return True

class Armario(Contenedor):
    def __init__(self, id_armario: int):
        super().__init__()
        self.id_contenedor = id_armario
        self.forma = Cuadrado()

    def entrar(self, ente) -> None:
        print(f"{ente.nombre} ha entrado en el Armario {self.id_contenedor}.")
        ente.posicion = self

# --- LEAF ---
class Hoja(ElementoMapa):
    def aceptar(self, visitor) -> None:
        visitor.visitar_hoja(self)
        
    def es_habitacion(self) -> bool:
        return False

class Pared(Hoja):
    def entrar(self, ente) -> None:
        raise ParedException()

class ParedBomba(Pared):
    def entrar(self, ente) -> None:
        print(f"¡Has tocado una Pared Bomba! {ente.nombre} recibe daño.")
        ente.recibir_dano(1)
        raise ParedException("Pared explosiva.")

class Tunel(Hoja):
    def __init__(self, laberinto):
        self.laberinto = laberinto

    def entrar(self, ente) -> None:
        print(f"{ente.nombre} entra por un túnel misterioso.")
        # Lógica de túnel puede ser teletransportar aleatoriamente
        pass

class Puerta(Hoja):
    def __init__(self, lado1: Habitacion, lado2: Habitacion):
        self.lado1 = lado1
        self.lado2 = lado2
        self.estado: EstadoPuerta = Cerrada()

    def abrir(self):
        self.estado.abrir(self)

    def cerrar(self):
        self.estado.cerrar(self)

    def entrar(self, ente) -> None:
        if self.estado.esta_abierta():
            # Si el ente está en lado1, pasa al lado2 y viceversa
            if ente.posicion == self.lado1:
                self.lado2.entrar(ente)
            else:
                self.lado1.entrar(ente)
        else:
            raise PuertaCerradaException()

# --- DECORATOR ---
class Decorator(ElementoMapa):
    def __init__(self, componente: ElementoMapa):
        self.componente = componente

    def entrar(self, ente) -> None:
        self.componente.entrar(ente)

    def aceptar(self, visitor) -> None:
        visitor.visitar_decorator(self)
        self.componente.aceptar(visitor)

    def es_habitacion(self) -> bool:
        return self.componente.es_habitacion()

class Bomba(Decorator):
    def __init__(self, componente: ElementoMapa):
        super().__init__(componente)
        self.activa = True

    def entrar(self, ente) -> None:
        super().entrar(ente)
        if self.activa:
            print(f"¡BOMBA! La bomba ha explotado sobre {ente.nombre}.")
            self.activa = False
            ente.recibir_dano(1)

# --- EXTENSIONES BÁSICAS (Hojas y Decoradores) ---

class EspejoMagico(Hoja):
    """Extensión Básica 1: Teletransporta al inicio."""
    def __init__(self, laberinto):
        self.laberinto = laberinto # Referencia al lab para saber el inicio

    def entrar(self, ente) -> None:
        print(f"¡Magia! {ente.nombre} atraviesa el espejo y es teletransportado.")
        # Se requiere que el laberinto tenga definida una habitacion_inicial
        if hasattr(self.laberinto, 'habitacion_inicial'):
            self.laberinto.habitacion_inicial.entrar(ente)
        else:
            print("El espejo no sabe a dónde llevarte.")

class PuertaUnidireccional(Puerta):
    """Extensión Básica 2: Solo abre desde el lado1."""
    def abrir(self, lado_origen: Habitacion = None):
        if lado_origen == self.lado1:
            super().abrir()
        else:
            print("Esta puerta no tiene manivela de este lado. No se puede abrir.")

    def entrar(self, ente) -> None:
        if self.estado.esta_abierta():
            # Cruza normalmente
            if ente.posicion == self.lado1:
                self.lado2.entrar(ente)
                # Al cruzar desde lado 1, se cierra sola a tus espaldas
                self.cerrar()
            elif ente.posicion == self.lado2:
                self.lado1.entrar(ente)
        else:
            raise PuertaCerradaException("La puerta unidireccional está cerrada.")

class PuertaConCerradura(Puerta):
    """Nueva Extensión Avanzada: Requiere una Llave en el inventario para abrir."""
    def abrir(self, ente=None):
        if not ente or not hasattr(ente, 'inventario'):
            print("Nadie intenta abrir la puerta.")
            return

        tiene_llave = any(isinstance(obj, Llave) for obj in ente.inventario)
        
        if tiene_llave:
            # Consumimos una llave (Opcional, Binding of Isaac consume llaves)
            for obj in ente.inventario:
                if isinstance(obj, Llave):
                    ente.inventario.remove(obj)
                    break
            print(f"{ente.nombre} usa una Llave para abrir la cerradura.")
            super().abrir()
        else:
            print(f"{ente.nombre} necesita una Llave para abrir esta puerta.")

class Llave:
    """Objeto recogible (Llave)."""
    def __init__(self, x=2, y=2):
        self.x = x
        self.y = y

class HabitacionPegajosa(Decorator):
    """Extensión Básica 5: Cuesta un turno salir (implementado como un flag en el ente)."""
    def entrar(self, ente) -> None:
        super().entrar(ente)
        print(f"La habitación está llena de telarañas. {ente.nombre} se queda atrapado un turno.")
        ente.turnos_atrapado = 1 # Requiere atributo en el Ente
