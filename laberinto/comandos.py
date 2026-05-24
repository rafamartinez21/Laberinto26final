from abc import ABC, abstractmethod
from laberinto.orientaciones import Orientacion, Norte, Sur, Este, Oeste
from laberinto.mapa import ElementoMapa, Puerta, PuertaUnidireccional
from laberinto.entes import Personaje

class Comando(ABC):
    @abstractmethod
    def ejecutar(self, personaje: Personaje) -> None:
        pass

class Abrir(Comando):
    def __init__(self, orientacion: Orientacion):
        self.orientacion = orientacion

    def ejecutar(self, personaje: Personaje) -> None:
        habitacion = personaje.posicion
        if habitacion:
            elemento = habitacion.obtener_elemento_en(self.orientacion)
            if isinstance(elemento, Puerta) or isinstance(elemento, PuertaUnidireccional):
                # Importar aquí para evitar circular import si fuera necesario, o simplemente check by name
                if elemento.__class__.__name__ == 'PuertaUnidireccional':
                    elemento.abrir(lado_origen=habitacion)
                elif elemento.__class__.__name__ == 'PuertaConCerradura':
                    elemento.abrir(ente=personaje)
                else:
                    elemento.abrir()
            else:
                print("No hay una puerta en esa dirección para abrir.")

class Cerrar(Comando):
    def __init__(self, orientacion: Orientacion):
        self.orientacion = orientacion

    def ejecutar(self, personaje: Personaje) -> None:
        habitacion = personaje.posicion
        if habitacion:
            elemento = habitacion.obtener_elemento_en(self.orientacion)
            if isinstance(elemento, Puerta):
                elemento.cerrar()
            else:
                print("No hay una puerta en esa dirección para cerrar.")

class Entrar(Comando):
    def __init__(self, orientacion: Orientacion):
        self.orientacion = orientacion

    def ejecutar(self, personaje: Personaje) -> None:
        habitacion = personaje.posicion
        if habitacion:
            elemento = habitacion.obtener_elemento_en(self.orientacion)
            if elemento:
                try:
                    elemento.entrar(personaje)
                except Exception as e:
                    print(f"Error al intentar entrar: {e}")
            else:
                print("No hay nada en esa dirección.")

# --- EXTENSIÓN BÁSICA 3: Silbar ---
class Silbar(Comando):
    def __init__(self, juego):
        self.juego = juego

    def ejecutar(self, personaje: Personaje) -> None:
        print(f"{personaje.nombre} pega un silbido muy fuerte!")
        habitacion_actual = personaje.posicion
        if not habitacion_actual: return
        
        # Atrae bichos de habitaciones colindantes
        for orientacion in habitacion_actual.forma.orientaciones:
            elemento = habitacion_actual.obtener_elemento_en(orientacion)
            # Si hay una puerta abierta, el sonido pasa
            if isinstance(elemento, Puerta) and elemento.estado.esta_abierta():
                # Obtener la otra habitacion
                otra_hab = elemento.lado1 if elemento.lado2 == habitacion_actual else elemento.lado2
                bichos_a_mover = [b for b in self.juego.bichos if b.posicion == otra_hab and b.esta_vivo()]
                for bicho in bichos_a_mover:
                    print(f"El silbido ha atraído a {bicho.nombre} a tu habitación.")
                    # Lo movemos usando el comando Entrar falso desde la perspectiva del bicho o directamente
                    habitacion_actual.entrar(bicho)
