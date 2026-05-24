from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from laberinto.enums import Orientacion, Forma
from laberinto.estados import EstadoPuerta, Cerrada
from laberinto.excepciones import ParedException, PuertaCerradaException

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
        self.orientaciones: Dict[Orientacion, ElementoMapa] = {}
        self.forma: Optional[Forma] = None
        self.id_contenedor: int = 0

    def poner_en_orientacion(self, elemento: ElementoMapa, orientacion: Orientacion):
        self.orientaciones[orientacion] = elemento

    def obtener_elemento_en(self, orientacion: Orientacion) -> Optional[ElementoMapa]:
        return self.orientaciones.get(orientacion)

    def agregar_hijo(self, elemento: ElementoMapa):
        self.hijos.append(elemento)

    def aceptar(self, visitor) -> None:
        visitor.visitar_contenedor(self)
        for hijo in self.hijos:
            hijo.aceptar(visitor)
        for orientacion, elemento in self.orientaciones.items():
            if not elemento.es_habitacion(): # Evitar recursión infinita
                elemento.aceptar(visitor)

    def es_habitacion(self) -> bool:
        return False

class Habitacion(Contenedor):
    def __init__(self, id_hab: int):
        super().__init__()
        self.id_contenedor = id_hab
        self.visitada = False # Para la Niebla de Guerra (Avanzada)

    def entrar(self, ente) -> None:
        self.visitada = True
        print(f"{ente.nombre} ha entrado en la Habitación {self.id_contenedor}.")
        ente.posicion = self

    def es_habitacion(self) -> bool:
        return True

# --- LEAF ---
class Hoja(ElementoMapa):
    def aceptar(self, visitor) -> None:
        visitor.visitar_hoja(self)
        
    def es_habitacion(self) -> bool:
        return False

class Pared(Hoja):
    def entrar(self, ente) -> None:
        raise ParedException()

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

class HabitacionPegajosa(Decorator):
    """Extensión Básica 5: Cuesta un turno salir (implementado como un flag en el ente)."""
    def entrar(self, ente) -> None:
        super().entrar(ente)
        print(f"La habitación está llena de telarañas. {ente.nombre} se queda atrapado un turno.")
        ente.turnos_atrapado = 1 # Requiere atributo en el Ente
