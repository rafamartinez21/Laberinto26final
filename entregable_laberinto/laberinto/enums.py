from enum import Enum

class Orientacion(Enum):
    NORTE = "Norte"
    SUR = "Sur"
    ESTE = "Este"
    OESTE = "Oeste"
    NORESTE = "Noreste" # Para el rombo
    NOROESTE = "Noroeste"
    SURESTE = "Sureste"
    SUROESTE = "Suroeste"

class Forma(Enum):
    CUADRADO = "Cuadrado"
    ROMBO = "Rombo"
