from abc import ABC, abstractmethod

class Orientacion(ABC):
    _instancias = {}

    def __new__(cls, *args, **kwargs):
        # Implementar Singleton para las orientaciones si se desea, o simplemente instancias normales
        if cls not in cls._instancias:
            cls._instancias[cls] = super(Orientacion, cls).__new__(cls, *args, **kwargs)
        return cls._instancias[cls]

    @abstractmethod
    def poner_elemento_en_forma(self, elemento, forma):
        pass

    @abstractmethod
    def obtener_elemento_de_forma(self, forma):
        pass

class Norte(Orientacion):
    def poner_elemento_en_forma(self, elemento, forma):
        forma.norte = elemento

    def obtener_elemento_de_forma(self, forma):
        return forma.norte

class Sur(Orientacion):
    def poner_elemento_en_forma(self, elemento, forma):
        forma.sur = elemento

    def obtener_elemento_de_forma(self, forma):
        return forma.sur

class Este(Orientacion):
    def poner_elemento_en_forma(self, elemento, forma):
        forma.este = elemento

    def obtener_elemento_de_forma(self, forma):
        return forma.este

class Oeste(Orientacion):
    def poner_elemento_en_forma(self, elemento, forma):
        forma.oeste = elemento

    def obtener_elemento_de_forma(self, forma):
        return forma.oeste

class Noreste(Orientacion):
    def poner_elemento_en_forma(self, elemento, forma):
        forma.noreste = elemento

    def obtener_elemento_de_forma(self, forma):
        return forma.noreste

class Noroeste(Orientacion):
    def poner_elemento_en_forma(self, elemento, forma):
        forma.noroeste = elemento

    def obtener_elemento_de_forma(self, forma):
        return forma.noroeste

class Sureste(Orientacion):
    def poner_elemento_en_forma(self, elemento, forma):
        forma.sureste = elemento

    def obtener_elemento_de_forma(self, forma):
        return forma.sureste

class Suroeste(Orientacion):
    def poner_elemento_en_forma(self, elemento, forma):
        forma.suroeste = elemento

    def obtener_elemento_de_forma(self, forma):
        return forma.suroeste
