from laberinto.orientaciones import Norte, Sur, Este, Oeste, Noreste, Noroeste, Sureste, Suroeste
import random

class Forma:
    def __init__(self):
        self.orientaciones = []

    def agregar_orientacion(self, orientacion):
        self.orientaciones.append(orientacion)

    def obtener_elemento(self, orientacion):
        return orientacion.obtener_elemento_de_forma(self)

    def poner_en_orientacion(self, elemento, orientacion):
        orientacion.poner_elemento_en_forma(elemento, self)

    def obtener_orientacion_aleatoria(self):
        if self.orientaciones:
            return random.choice(self.orientaciones)
        return None

class Cuadrado(Forma):
    def __init__(self):
        super().__init__()
        self.norte = None
        self.sur = None
        self.este = None
        self.oeste = None
        self.agregar_orientacion(Norte())
        self.agregar_orientacion(Sur())
        self.agregar_orientacion(Este())
        self.agregar_orientacion(Oeste())

class Rombo(Forma):
    def __init__(self):
        super().__init__()
        self.noreste = None
        self.noroeste = None
        self.sureste = None
        self.suroeste = None
        self.agregar_orientacion(Noreste())
        self.agregar_orientacion(Noroeste())
        self.agregar_orientacion(Sureste())
        self.agregar_orientacion(Suroeste())
