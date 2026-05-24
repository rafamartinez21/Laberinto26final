import sys
import os

# Asegurar que el módulo 'laberinto' se puede importar desde el directorio actual
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from laberinto.juego import Juego, LaberintoBuilder
from laberinto.comandos import Abrir, Cerrar, Entrar, Silbar
from laberinto.enums import Orientacion

def main():
    print("=== INICIANDO LABERINTO EN CONSOLA ===")
    
    # 1. Crear e iniciar el juego
    juego = Juego()
    builder = LaberintoBuilder(juego)
    builder.construir_desde_json("config.json")
    juego.iniciar()

    print("\n--- ESTADO INICIAL ---")
    print(f"Personaje en Habitación: {juego.personaje.posicion.id_contenedor}")
    
    # --- DEMO DE EXTENSIONES ---
    print("\n--- DEMO: Guardado Memento (Estatua del Tiempo) ---")
    juego.guardar_memento()
    
    print("\n--- DEMO: Puerta Cerrada ---")
    print("> Comando: Entrar Norte")
    try:
        juego.ejecutar_comando(Entrar(Orientacion.NORTE))
    except Exception as e:
        print(f"Excepción controlada: {e}")

    print("\n--- DEMO: Abrir y Entrar ---")
    print("> Comando: Abrir Norte")
    juego.ejecutar_comando(Abrir(Orientacion.NORTE))
    
    print("> Comando: Entrar Norte")
    juego.ejecutar_comando(Entrar(Orientacion.NORTE))
    # Aquí deberíamos estar en la Hab 2 (Pegajosa)
    print(f"Personaje en Habitación: {juego.personaje.posicion.id_contenedor}")
    
    print("\n--- DEMO: Bicho Actúa (Habitación 2 tiene un bicho Agresivo) ---")
    # El turno bicho se ejecuta tras cada comando en juego.ejecutar_comando

    print("\n--- DEMO: Habitación Pegajosa (Extensión Básica 5) ---")
    print("Intentamos movernos pero perdemos el turno.")
    print("> Comando: Entrar Sur")
    juego.ejecutar_comando(Entrar(Orientacion.SUR))
    print(f"Personaje sigue en Habitación: {juego.personaje.posicion.id_contenedor}")
    
    print("\n--- DEMO: Puerta Unidireccional (Extensión Básica 2) ---")
    print("> Comando: Abrir Este")
    juego.ejecutar_comando(Abrir(Orientacion.ESTE))
    print("> Comando: Entrar Este")
    juego.ejecutar_comando(Entrar(Orientacion.ESTE))
    # Ahora en la Hab 3
    print(f"Personaje en Habitación: {juego.personaje.posicion.id_contenedor}")
    
    print("\nIntento de volver por la puerta unidireccional (Oeste)")
    try:
        juego.ejecutar_comando(Abrir(Orientacion.OESTE))
        juego.ejecutar_comando(Entrar(Orientacion.OESTE))
    except Exception as e:
        print(f"Excepción controlada: {e}")

    print("\n--- DEMO: Rebobinar Memento (Extensión Media 1) ---")
    print("Las cosas se pusieron feas, ¡rebobinemos al inicio!")
    juego.rebobinar()
    print(f"Personaje en Habitación tras rebobinar: {juego.personaje.posicion.id_contenedor}")
    
    print("\n--- DEMO: Comando Silbar (Extensión Básica 3) ---")
    print("> Comando: Silbar")
    juego.ejecutar_comando(Silbar(juego))
    
    print("\n--- DEMO: Espejo Mágico (Extensión Básica 1) ---")
    print("El espejo está en el Oeste de la habitación 1.")
    print("> Comando: Entrar Oeste")
    juego.ejecutar_comando(Entrar(Orientacion.OESTE))
    print(f"Personaje en Habitación: {juego.personaje.posicion.id_contenedor}")

    print("\n=== FIN DE LA DEMO ===")

if __name__ == "__main__":
    main()
