from abc import ABC, abstractmethod

# --- Estado Ente ---
class EstadoEnte(ABC):
    @abstractmethod
    def esta_vivo(self) -> bool:
        pass

    @abstractmethod
    def actuar(self, ente) -> None:
        pass

class Vivo(EstadoEnte):
    def esta_vivo(self) -> bool:
        return True

    def actuar(self, ente) -> None:
        pass # Un ente vivo puede actuar según su modo

class Muerto(EstadoEnte):
    def esta_vivo(self) -> bool:
        return False

    def actuar(self, ente) -> None:
        pass # Un ente muerto no actúa

# --- Estado Puerta ---
class EstadoPuerta(ABC):
    @abstractmethod
    def abrir(self, puerta) -> None:
        pass

    @abstractmethod
    def cerrar(self, puerta) -> None:
        pass

    @abstractmethod
    def esta_abierta(self) -> bool:
        pass

class Abierta(EstadoPuerta):
    def abrir(self, puerta) -> None:
        print("La puerta ya está abierta.")

    def cerrar(self, puerta) -> None:
        print("Cerrando la puerta.")
        puerta.estado = Cerrada()

    def esta_abierta(self) -> bool:
        return True

class Cerrada(EstadoPuerta):
    def abrir(self, puerta) -> None:
        print("Abriendo la puerta.")
        puerta.estado = Abierta()

    def cerrar(self, puerta) -> None:
        print("La puerta ya está cerrada.")

    def esta_abierta(self) -> bool:
        return False

# --- Estado Juego (Fase) ---
class Fase(ABC):
    @abstractmethod
    def agregar_habitacion(self, juego, habitacion) -> None:
        pass
    
    @abstractmethod
    def iniciar_juego(self, juego) -> None:
        pass

class Inicial(Fase):
    def agregar_habitacion(self, juego, habitacion) -> None:
        juego.laberinto.agregar_habitacion(habitacion)

    def iniciar_juego(self, juego) -> None:
        print("Iniciando el juego...")
        juego.fase = Jugando()

class Jugando(Fase):
    def agregar_habitacion(self, juego, habitacion) -> None:
        print("No se pueden agregar habitaciones mientras se juega.")
    
    def iniciar_juego(self, juego) -> None:
        print("El juego ya está en curso.")

class Final(Fase):
    def agregar_habitacion(self, juego, habitacion) -> None:
        print("El juego ha terminado. No se puede modificar.")

    def iniciar_juego(self, juego) -> None:
        print("El juego ha terminado.")
