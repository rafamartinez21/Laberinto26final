class Observador:
    def actualizar(self, evento: str, datos: dict = None):
        pass

class Sujeto:
    def __init__(self):
        self._observadores = []

    def suscribir(self, observador: Observador):
        if observador not in self._observadores:
            self._observadores.append(observador)

    def desuscribir(self, observador: Observador):
        if observador in self._observadores:
            self._observadores.remove(observador)

    def notificar(self, evento: str, datos: dict = None):
        for observador in self._observadores:
            observador.actualizar(evento, datos)
