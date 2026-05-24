import os
import sys
from flask import Flask, render_template, request, jsonify
import webbrowser
import threading
import time

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from laberinto.juego import Juego, LaberintoBuilder
from laberinto.comandos import Abrir, Cerrar, Entrar, Silbar
from laberinto.orientaciones import Norte, Sur, Este, Oeste
from laberinto.mapa import Puerta, PuertaUnidireccional, PuertaConCerradura, EspejoMagico, ParedBomba, Tunel, Pared
from laberinto.estados import Final
from laberinto.observer import Observador

app = Flask(__name__)

class WebLogger(Observador):
    def __init__(self):
        self.logs = []
        
    def actualizar(self, evento: str, datos: dict = None):
        msg = ""
        if evento == "comando_ejecutado":
            msg = f"Comando ejecutado."
        elif evento == "comando_bloqueado":
            msg = f"Bloqueado: {datos.get('motivo')}."
        elif evento == "juego_terminado":
            msg = f"Juego terminado ({datos.get('estado')})."
        elif evento == "tiempo_rebobinado":
            msg = "Has rebobinado el tiempo."
        elif evento == "rebobinar_fallido":
            msg = "No puedes rebobinar sin tocar un Espejo o Estatua."
            
        if msg:
            self.logs.append(msg)
            if len(self.logs) > 5:
                self.logs.pop(0)

juego = None
logger = None

def init_game():
    global juego, logger
    juego = Juego()
    builder = LaberintoBuilder(juego)
    builder.construir_desde_json("config.json")
    juego.iniciar()
    
    logger = WebLogger()
    juego.suscribir(logger)

init_game()

def generar_estado_json():
    p = juego.personaje
    hab = p.posicion
    
    fase = "jugando"
    if isinstance(juego.fase, Final):
        fase = "victoria" if p.esta_vivo() else "derrota"
        
    estado = {
        "fase": fase,
        "vidas": p.vidas,
        "llaves": sum(1 for o in p.inventario if o.__class__.__name__ == "Llave"),
        "logs": logger.logs,
        "habitacion_id": hab.id_contenedor if hab else 0,
        "habitacion_pegajosa": type(hab).__name__ == "HabitacionPegajosa" if hab else False,
        "turnos_atrapado": p.turnos_atrapado,
        "p_x": p.x,
        "p_y": p.y,
        "celdas": {}
    }
    
    if hab:
        hab_core = hab.componente if hasattr(hab, 'componente') else hab
        orientaciones_map = {
            "norte": Norte(), "sur": Sur(), "este": Este(), "oeste": Oeste()
        }
        
        for dir_name, dir_class in orientaciones_map.items():
            elemento = hab_core.obtener_elemento_en(dir_class)
            celda = {"tipo": "pared"}
            
            if not elemento or elemento.__class__.__name__ == "Pared":
                celda = {"tipo": "pared"}
            elif elemento.__class__.__name__ == "ParedBomba":
                celda = {"tipo": "pared_bomba"}
            elif elemento.__class__.__name__ == "EspejoMagico":
                celda = {"tipo": "espejo"}
            elif "Puerta" in elemento.__class__.__name__:
                abierta = elemento.estado.esta_abierta()
                tipo_str = "puerta"
                if elemento.__class__.__name__ == "PuertaUnidireccional":
                    tipo_str = "puerta_uni"
                elif elemento.__class__.__name__ == "PuertaConCerradura":
                    tipo_str = "puerta_cerradura"
                    
                celda = {
                    "tipo": tipo_str,
                    "abierta": abierta
                }
            estado["celdas"][dir_name] = celda
            
        bichos = [{"id": b.id_bicho, "modo": b.modo.__class__.__name__, "x": b.x, "y": b.y} for b in juego.bichos if b.posicion == hab and b.esta_vivo()]
        estado["bichos"] = bichos
        
        objetos = [{"tipo": obj.__class__.__name__, "x": obj.x, "y": obj.y} for obj in hab_core.objetos] if hasattr(hab_core, 'objetos') else []
        estado["objetos"] = objetos

    return estado

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/estado', methods=['GET'])
def get_estado():
    return jsonify(generar_estado_json())

@app.route('/api/comando', methods=['POST'])
def ejecutar_comando():
    data = request.json
    accion = data.get('accion') 
    direccion = data.get('direccion')
    
    if isinstance(juego.fase, Final):
        return jsonify(generar_estado_json())
        
    p = juego.personaje
    hab_actual = p.posicion

    if accion == "rebobinar":
        juego.rebobinar()
    elif accion == "guardar":
        juego.guardar_memento()
    elif accion == "silbar":
        comando = Silbar(juego)
        juego.ejecutar_comando(comando)
    elif accion == "abrir":
        ori_map = {"norte": Norte(), "sur": Sur(), "este": Este(), "oeste": Oeste()}
        ori = ori_map.get(direccion)
        if ori:
            # Puedes intentar abrir desde cualquier lado en la web, o solo si estás cerca.
            # Para simplificar, lo dejamos original.
            juego.ejecutar_comando(Abrir(ori))
    elif accion == "mover":
        # Lógica de movimiento interno 5x5
        if p.turnos_atrapado > 0:
            p.actuar() # Consumir turno atrapado
            juego.turno_bichos()
            return jsonify(generar_estado_json())
            
        dx, dy = 0, 0
        ori_str = direccion
        if ori_str == "norte": dy = -1
        elif ori_str == "sur": dy = 1
        elif ori_str == "oeste": dx = -1
        elif ori_str == "este": dx = 1
        
        nuevo_x = p.x + dx
        nuevo_y = p.y + dy
        
        ori_map = {"norte": Norte(), "sur": Sur(), "este": Este(), "oeste": Oeste()}
        
        cambio_sala = False
        
        # Check colisión con bordes / puertas
        if nuevo_y < 0:
            if nuevo_x == 2:
                juego.ejecutar_comando(Entrar(Norte()))
                if p.posicion != hab_actual: 
                    p.y = 4; cambio_sala = True
        elif nuevo_y > 4:
            if nuevo_x == 2:
                juego.ejecutar_comando(Entrar(Sur()))
                if p.posicion != hab_actual: 
                    p.y = 0; cambio_sala = True
        elif nuevo_x < 0:
            if nuevo_y == 2:
                juego.ejecutar_comando(Entrar(Oeste()))
                if p.posicion != hab_actual: 
                    p.x = 4; cambio_sala = True
        elif nuevo_x > 4:
            if nuevo_y == 2:
                juego.ejecutar_comando(Entrar(Este()))
                if p.posicion != hab_actual: 
                    p.x = 0; cambio_sala = True
        else:
            bicho_golpeado = None
            for b in juego.bichos:
                if b.posicion == p.posicion and b.esta_vivo() and b.x == nuevo_x and b.y == nuevo_y:
                    bicho_golpeado = b
                    break
            
            if bicho_golpeado:
                bicho_golpeado.recibir_dano(p.hacer_dano())
                logger.logs.append(f"¡Has golpeado a {bicho_golpeado.nombre}!")
            else:
                p.x = nuevo_x
                p.y = nuevo_y
            
        # Recoger objetos
        if not cambio_sala:
            hab_core = p.posicion.componente if hasattr(p.posicion, 'componente') else p.posicion
            if hasattr(hab_core, 'objetos'):
                for obj in hab_core.objetos[:]:
                    if obj.x == p.x and obj.y == p.y:
                        print(f"Isaac ha recogido: {obj.__class__.__name__}!")
                        p.inventario.append(obj)
                        hab_core.objetos.remove(obj)
            
            juego.turno_bichos()
            juego.comprobar_fin_juego()

    return jsonify(generar_estado_json())

@app.route('/api/reiniciar', methods=['POST'])
def reiniciar():
    init_game()
    return jsonify(generar_estado_json())

def open_browser():
    time.sleep(1)
    webbrowser.open_new('http://127.0.0.1:5000/')

if __name__ == '__main__':
    threading.Thread(target=open_browser).start()
    app.run(port=5000, debug=False)
