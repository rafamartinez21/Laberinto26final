from laberinto.estados import EstadoEnte, Vivo, Muerto
from laberinto.modos import Modo
from typing import Optional

class Ente:
    def __init__(self, vidas: int, poder: int):
        self.vidas = vidas
        self.poder = poder
        self.estado: EstadoEnte = Vivo()
        self.posicion = None  # Instancia de Habitacion
        self.nombre = "Ente"
        self.turnos_atrapado = 0 # Extensión Básica 5 (HabitacionPegajosa)
        self.x = 2 # Posición central en grid 5x5
        self.y = 2

    def esta_vivo(self) -> bool:
        return self.estado.esta_vivo()

    def recibir_dano(self, dano: int):
        self.vidas -= dano
        if self.vidas <= 0:
            self.vidas = 0
            self.estado = Muerto()
            print(f"{self.nombre} ha muerto.")

    def actuar(self, personaje=None):
        if self.turnos_atrapado > 0:
            print(f"{self.nombre} está atrapado en telarañas y pierde su turno.")
            self.turnos_atrapado -= 1
            return
            
        if self.esta_vivo():
            self.estado.actuar(self, personaje)

    def crear_memento(self) -> dict:
        """Para el Patrón Memento (Extensión Media 1)"""
        return {
            'vidas': self.vidas,
            'poder': self.poder,
            'estado': self.estado.__class__.__name__,
            'posicion': self.posicion,
            'turnos_atrapado': self.turnos_atrapado,
            'x': self.x,
            'y': self.y
        }

    def restaurar_memento(self, memento: dict):
        """Para el Patrón Memento (Extensión Media 1)"""
        self.vidas = memento['vidas']
        self.poder = memento['poder']
        self.turnos_atrapado = memento['turnos_atrapado']
        if 'posicion' in memento:
            self.posicion = memento['posicion']
        self.x = memento.get('x', 2)
        self.y = memento.get('y', 2)
        if memento['estado'] == 'Vivo':
            self.estado = Vivo()
        else:
            self.estado = Muerto()
        print(f"Estado de {self.nombre} restaurado.")


class Personaje(Ente):
    def __init__(self, nombre: str, vidas: int, poder: int):
        super().__init__(vidas, poder)
        self.nombre = nombre
        self.inventario = []

    def hacer_dano(self) -> int:
        return self.poder

class Bicho(Ente):
    def __init__(self, vidas: int, poder: int, modo: Modo, id_bicho: int):
        super().__init__(vidas, poder)
        self.modo = modo
        self.id_bicho = id_bicho
        self.nombre = f"Bicho-{self.id_bicho}"

    def hacer_dano(self) -> int:
        return self.poder

    def actuar(self, personaje=None):
        if self.esta_vivo():
            if self.estado.__class__.__name__ == "Vivo":
                self.modo.actuar(self, personaje)
