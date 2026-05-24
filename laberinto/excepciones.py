class LaberintoException(Exception):
    pass

class ParedException(LaberintoException):
    def __init__(self, mensaje="No puedes atravesar una pared."):
        super().__init__(mensaje)

class PuertaCerradaException(LaberintoException):
    def __init__(self, mensaje="La puerta está cerrada."):
        super().__init__(mensaje)

class JuegoTerminadoException(LaberintoException):
    def __init__(self, ganaste=False, mensaje="El juego ha terminado."):
        self.ganaste = ganaste
        super().__init__(mensaje)
