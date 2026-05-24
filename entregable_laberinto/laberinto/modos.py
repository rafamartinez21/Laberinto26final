from abc import ABC, abstractmethod

class Modo(ABC):
    @abstractmethod
    def actuar(self, bicho) -> None:
        pass
    
    @abstractmethod
    def caminar(self, bicho) -> None:
        pass
    
    @abstractmethod
    def atacar(self, bicho) -> None:
        pass

class Agresivo(Modo):
    def actuar(self, bicho) -> None:
        # Lógica del modo agresivo (busca al personaje y ataca)
        print(f"El bicho {bicho.nombre} está furioso.")
        self.atacar(bicho)
    
    def caminar(self, bicho) -> None:
        pass

    def atacar(self, bicho) -> None:
        print(f"El bicho {bicho.nombre} ataca agresivamente!")
        bicho.hacer_dano()

class Perezoso(Modo):
    def actuar(self, bicho) -> None:
        # Lógica del perezoso (mayormente duerme)
        print(f"El bicho {bicho.nombre} está durmiendo (Zzz...).")
    
    def caminar(self, bicho) -> None:
        pass

    def atacar(self, bicho) -> None:
        pass

# --- EXTENSIÓN BÁSICA: BichoCopión ---
class BichoCopion(Modo):
    def actuar(self, bicho) -> None:
        print(f"El bicho {bicho.nombre} te observa detenidamente y copia tus movimientos.")
        # La lógica de copiado se manejará a nivel de juego/habitación o inyectando la última acción
        self.caminar(bicho)
    
    def caminar(self, bicho) -> None:
        # Intentará moverse a la misma orientación que usó el Personaje en el último turno
        print(f"El bicho {bicho.nombre} intenta imitar tus pasos.")

    def atacar(self, bicho) -> None:
        pass
