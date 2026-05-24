from abc import ABC, abstractmethod

class Modo(ABC):
    @abstractmethod
    def actuar(self, bicho, personaje=None) -> None:
        pass

class Agresivo(Modo):
    def actuar(self, bicho, personaje=None) -> None:
        if personaje and bicho.posicion == personaje.posicion:
            nx, ny = bicho.x, bicho.y
            if bicho.x < personaje.x: nx += 1
            elif bicho.x > personaje.x: nx -= 1
            elif bicho.y < personaje.y: ny += 1
            elif bicho.y > personaje.y: ny -= 1
            
            if nx == personaje.x and ny == personaje.y:
                print(f"¡El bicho {bicho.nombre} te ataca!")
                personaje.recibir_dano(bicho.hacer_dano())
            else:
                bicho.x, bicho.y = nx, ny
        else:
            print(f"El bicho {bicho.nombre} deambula agresivamente.")

class Perezoso(Modo):
    def actuar(self, bicho, personaje=None) -> None:
        # Mayormente duerme, a veces se mueve
        import random
        if random.random() < 0.2:
            dx = random.choice([-1, 0, 1])
            dy = random.choice([-1, 0, 1])
            bicho.x = max(0, min(4, bicho.x + dx))
            bicho.y = max(0, min(4, bicho.y + dy))
        
        if personaje and bicho.posicion == personaje.posicion and bicho.x == personaje.x and bicho.y == personaje.y:
            print(f"¡Has pisado a {bicho.nombre} y te ataca por sorpresa!")
            personaje.recibir_dano(bicho.hacer_dano())

class BichoCopion(Modo):
    def actuar(self, bicho, personaje=None) -> None:
        if personaje and bicho.posicion == personaje.posicion:
            print(f"El bicho {bicho.nombre} imita tus movimientos.")
            import random
            nx, ny = bicho.x, bicho.y
            if random.random() < 0.5:
                if bicho.x < personaje.x: nx += 1
                elif bicho.x > personaje.x: nx -= 1
            else:
                if bicho.y < personaje.y: ny += 1
                elif bicho.y > personaje.y: ny -= 1
                
            if nx == personaje.x and ny == personaje.y:
                print(f"¡El bicho {bicho.nombre} choca contigo y te ataca!")
                personaje.recibir_dano(bicho.hacer_dano())
            else:
                bicho.x, bicho.y = nx, ny
