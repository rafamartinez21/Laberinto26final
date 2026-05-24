import sys
import os
import msvcrt

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from laberinto.juego import Juego, LaberintoBuilder
from laberinto.comandos import Abrir, Entrar, Silbar
from laberinto.orientaciones import Norte, Sur, Este, Oeste
from laberinto.mapa import HabitacionPegajosa, Puerta, PuertaUnidireccional, EspejoMagico, Pared, ParedBomba, Tunel, PuertaConCerradura
from laberinto.estados import Final

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def render_ascii_room(habitacion, juego):
    hab_core = habitacion.componente if hasattr(habitacion, 'componente') else habitacion
    
    grid = [[" " for _ in range(7)] for _ in range(7)]
    for x in range(7):
        grid[0][x] = "#"
        grid[6][x] = "#"
        grid[x][0] = "#"
        grid[x][6] = "#"
        
    orientaciones = {
        Norte: (0, 3), Sur: (6, 3), Este: (3, 6), Oeste: (3, 0)
    }
    
    for cls_orientacion, (y, x) in orientaciones.items():
        elemento = hab_core.obtener_elemento_en(cls_orientacion())
        if not elemento or elemento.__class__.__name__ == "Pared":
            grid[y][x] = "#"
        elif "Puerta" in elemento.__class__.__name__:
            abierta = elemento.estado.esta_abierta()
            char = " " if abierta else ("L" if elemento.__class__.__name__ == "PuertaConCerradura" else "D")
            grid[y][x] = char
        elif elemento.__class__.__name__ == "EspejoMagico":
            grid[y][x] = "M"
        elif elemento.__class__.__name__ == "ParedBomba":
            grid[y][x] = "X"
        elif "Tunel" in elemento.__class__.__name__:
            grid[y][x] = "O"

    if hasattr(hab_core, 'objetos'):
        for obj in hab_core.objetos:
            grid[obj.y + 1][obj.x + 1] = "K" if obj.__class__.__name__ == "Llave" else "O"

    for b in juego.bichos:
        if b.posicion == habitacion and b.esta_vivo():
            grid[b.y + 1][b.x + 1] = "B"

    p = juego.personaje
    if p.esta_vivo():
        grid[p.y + 1][p.x + 1] = "I"
    else:
        grid[p.y + 1][p.x + 1] = "X"
        
    print(f"\n--- HABITACIÓN {hab_core.id_contenedor} ---")
    for row in grid:
        print(" ".join(row))
    print("-------------------")

def cli_game():
    juego = Juego()
    builder = LaberintoBuilder(juego)
    builder.construir_desde_json("config.json")
    juego.iniciar()
    
    msg_log = "Bienvenido. ¡Mueve a Isaac con WASD!"

    while not isinstance(juego.fase, Final):
        clear_screen()
        print("=== THE BINDING OF ISAAC: INTERACTIVE CLI ===")
        print("I: Tu | B: Bicho | D: Puerta | L: Cerradura | K: Llave | M: Espejo | #: Pared")
        
        p = juego.personaje
        llaves = sum(1 for o in p.inventario if o.__class__.__name__ == 'Llave')
        print(f"\n[Vidas: {p.vidas}] | [Llaves: {llaves}]")
        
        render_ascii_room(p.posicion, juego)
        
        print(f"\n>>> {msg_log}")
        msg_log = ""
        
        if p.turnos_atrapado > 0:
            print("¡Estás atrapado en telarañas! Pulsa cualquier tecla para perder el turno...")
            msvcrt.getch()
            p.actuar()
            juego.turno_bichos()
            continue
            
        print("\nControles directos (NO hace falta pulsar Enter):")
        print(" w,a,s,d: Moverse  |  W,A,S,D (Mayúsculas): Abrir Puerta")
        print(" z: Silbar         |  g: Guardar        |  r: Rebobinar")
        print(" q: Salir")
        
        # Esperar tecla
        tecla = msvcrt.getch()
        try:
            tecla_str = tecla.decode('utf-8')
        except:
            continue
            
        if tecla_str == 'q':
            break
        elif tecla_str == 'g':
            juego.guardar_memento()
            msg_log = "¡Partida guardada en la Estatua!"
            continue
        elif tecla_str == 'r':
            juego.rebobinar()
            msg_log = "¡Tiempo rebobinado!"
            continue
        elif tecla_str == 'z':
            juego.ejecutar_comando(Silbar(juego))
            msg_log = "¡Pufuuu! (Has silbado)"
            continue
            
        # Abrir puertas (Mayúsculas)
        orientacion_abrir = None
        if tecla_str == 'W': orientacion_abrir = Norte()
        elif tecla_str == 'S': orientacion_abrir = Sur()
        elif tecla_str == 'D': orientacion_abrir = Este()
        elif tecla_str == 'A': orientacion_abrir = Oeste()
        
        if orientacion_abrir:
            juego.ejecutar_comando(Abrir(orientacion_abrir))
            msg_log = "Has intentado abrir la puerta."
            continue
            
        # Movimiento 5x5
        dx, dy = 0, 0
        orientacion_mov = None
        
        if tecla_str == 'w': dy = -1; orientacion_mov = Norte()
        elif tecla_str == 's': dy = 1; orientacion_mov = Sur()
        elif tecla_str == 'a': dx = -1; orientacion_mov = Oeste()
        elif tecla_str == 'd': dx = 1; orientacion_mov = Este()
        
        if orientacion_mov:
            nuevo_x = p.x + dx
            nuevo_y = p.y + dy
            hab_actual = p.posicion
            cambio_sala = False
            
            # Bordes (cambio de sala)
            if nuevo_y < 0 and nuevo_x == 2:
                juego.ejecutar_comando(Entrar(Norte())); cambio_sala = (p.posicion != hab_actual)
                if cambio_sala: p.y = 4; msg_log = "Has entrado por la puerta Norte."
            elif nuevo_y > 4 and nuevo_x == 2:
                juego.ejecutar_comando(Entrar(Sur())); cambio_sala = (p.posicion != hab_actual)
                if cambio_sala: p.y = 0; msg_log = "Has entrado por la puerta Sur."
            elif nuevo_x < 0 and nuevo_y == 2:
                juego.ejecutar_comando(Entrar(Oeste())); cambio_sala = (p.posicion != hab_actual)
                if cambio_sala: p.x = 4; msg_log = "Has entrado por la puerta Oeste."
            elif nuevo_x > 4 and nuevo_y == 2:
                juego.ejecutar_comando(Entrar(Este())); cambio_sala = (p.posicion != hab_actual)
                if cambio_sala: p.x = 0; msg_log = "Has entrado por la puerta Este."
            else:
                # Si choca con espejo o pared sin ser puerta
                if not (0 <= nuevo_x <= 4 and 0 <= nuevo_y <= 4):
                    try:
                        juego.ejecutar_comando(Entrar(orientacion_mov))
                    except:
                        msg_log = "¡Chocaste con la pared!"
                else:
                    bicho_golpeado = None
                    for b in juego.bichos:
                        if b.posicion == p.posicion and b.esta_vivo() and b.x == nuevo_x and b.y == nuevo_y:
                            bicho_golpeado = b
                            break
                    
                    if bicho_golpeado:
                        bicho_golpeado.recibir_dano(p.hacer_dano())
                        msg_log = f"¡Has golpeado a {bicho_golpeado.nombre}!"
                    else:
                        p.x = nuevo_x
                        p.y = nuevo_y
                        msg_log = "Te has movido."
                    
            if not cambio_sala:
                hab_core = p.posicion.componente if hasattr(p.posicion, 'componente') else p.posicion
                if hasattr(hab_core, 'objetos'):
                    for obj in hab_core.objetos[:]:
                        if obj.x == p.x and obj.y == p.y:
                            msg_log = f"¡Recoges: {obj.__class__.__name__}!"
                            p.inventario.append(obj)
                            hab_core.objetos.remove(obj)
                
                # Turno de bichos
                vidas_prev = p.vidas
                juego.turno_bichos()
                if p.vidas < vidas_prev:
                    msg_log = "¡UN MONSTRUO TE HA ATACADO! Pierdes vida."
                juego.comprobar_fin_juego()

    # Fin de juego
    clear_screen()
    print("=== FIN DEL JUEGO ===")
    if p.esta_vivo():
        print("¡VICTORIA! Has escapado del laberinto.")
    else:
        print("HAS MUERTO.")

if __name__ == "__main__":
    cli_game()
