import json
from laberinto.estados import Fase, Inicial, Jugando, Final
from laberinto.entes import Personaje, Bicho
from laberinto.mapa import Habitacion, Pared, Puerta, Bomba, EspejoMagico, PuertaUnidireccional, HabitacionPegajosa
from laberinto.enums import Orientacion
from laberinto.modos import Agresivo, Perezoso, BichoCopion
from laberinto.comandos import Comando, Abrir, Cerrar, Entrar, Silbar

# --- PATRÓN CHAIN OF RESPONSIBILITY (Extensión Media 2) ---
class FiltroComando:
    def __init__(self):
        self.siguiente = None

    def set_siguiente(self, filtro):
        self.siguiente = filtro
        return filtro

    def manejar(self, comando: Comando, personaje: Personaje) -> bool:
        if self.siguiente:
            return self.siguiente.manejar(comando, personaje)
        return True

class FiltroCansancio(FiltroComando):
    def __init__(self, limite_acciones=10):
        super().__init__()
        self.limite = limite_acciones
        self.acciones_realizadas = 0

    def manejar(self, comando: Comando, personaje: Personaje) -> bool:
        if self.acciones_realizadas >= self.limite:
            print("Filtro Cansancio: El personaje está demasiado cansado para actuar este turno.")
            self.acciones_realizadas = 0 # Se resetea tras descansar un turno
            return False
        self.acciones_realizadas += 1
        return super().manejar(comando, personaje)


# --- JUEGO Y LABERINTO ---
class Laberinto:
    def __init__(self):
        self.habitaciones = []
        self.habitacion_inicial = None
        self.habitacion_final = None

    def agregar_habitacion(self, habitacion: Habitacion):
        self.habitaciones.append(habitacion)

class Juego:
    def __init__(self):
        self.laberinto = Laberinto()
        self.fase: Fase = Inicial()
        self.personaje = None
        self.bichos = []
        # Extensiones
        self.mementos = [] # Mementos del juego para "EstatuaDelTiempo"
        self.filtro_comandos = FiltroCansancio(limite_acciones=20) # Chain of responsibility

    def iniciar(self):
        self.fase.iniciar_juego(self)

    def ejecutar_comando(self, comando: Comando):
        # Pasar por el filtro (Chain of Responsibility)
        if self.filtro_comandos.manejar(comando, self.personaje):
            comando.ejecutar(self.personaje)
            self.turno_bichos()
            self.comprobar_fin_juego()

    def turno_bichos(self):
        for bicho in self.bichos:
            bicho.actuar()

    def comprobar_fin_juego(self):
        if not self.personaje.esta_vivo():
            self.fase = Final()
            print("¡Has muerto! Fin del juego. (Pero puedes Rebobinar si encontraste la Estatua del Tiempo)")
        elif self.personaje.posicion == self.laberinto.habitacion_final:
            self.fase = Final()
            print("¡Felicidades! Has llegado a la habitación final y has ganado el juego.")

    # --- PATRÓN MEMENTO (Extensión Media 1) ---
    def guardar_memento(self):
        memento = {
            'personaje': self.personaje.crear_memento(),
            'bichos': [b.crear_memento() for b in self.bichos]
        }
        self.mementos.append(memento)
        print("¡Estatua del Tiempo tocada! Partida guardada.")

    def rebobinar(self):
        if not self.mementos:
            print("No hay puntos de guardado. Debes tocar una Estatua del Tiempo primero.")
            return
        memento = self.mementos.pop() # Recuperar el último
        self.personaje.restaurar_memento(memento['personaje'])
        for i, b_memento in enumerate(memento['bichos']):
            if i < len(self.bichos):
                self.bichos[i].restaurar_memento(b_memento)
        self.fase = Jugando() # Revivir el juego si estaba finalizado
        print("¡El tiempo se ha rebobinado!")


# --- PATRÓN BUILDER CON JSON ---
class LaberintoBuilder:
    def __init__(self, juego: Juego):
        self.juego = juego
        self.laberinto = juego.laberinto
        self.dict_habitaciones = {}

    def construir_desde_json(self, json_path: str):
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        # 1. Crear Habitaciones
        for hab_data in data.get('habitaciones', []):
            id_hab = hab_data['id']
            habitacion = Habitacion(id_hab)
            
            # Aplicar Decorators base de la extensión
            if hab_data.get('pegajosa'):
                habitacion = HabitacionPegajosa(habitacion)
            
            self.dict_habitaciones[id_hab] = habitacion
            self.juego.fase.agregar_habitacion(self.juego, habitacion)
            
            if hab_data.get('es_inicial'):
                self.laberinto.habitacion_inicial = habitacion
            if hab_data.get('es_final'):
                self.laberinto.habitacion_final = habitacion

        # 2. Conectar Habitaciones (Puertas, Paredes, Espejos)
        for hab_data in data.get('habitaciones', []):
            id_hab = hab_data['id']
            habitacion_actual = self.dict_habitaciones[id_hab]
            
            # Usar la instancia interna si es decorator
            hab_core = habitacion_actual.componente if isinstance(habitacion_actual, HabitacionPegajosa) else habitacion_actual

            for dir_str, elem_data in hab_data.get('orientaciones', {}).items():
                orientacion = Orientacion(dir_str)
                tipo = elem_data['tipo']
                
                if tipo == 'Pared':
                    hab_core.poner_en_orientacion(Pared(), orientacion)
                elif tipo == 'Puerta':
                    hab_destino = self.dict_habitaciones[elem_data['hacia']]
                    puerta = Puerta(hab_core, hab_destino)
                    hab_core.poner_en_orientacion(puerta, orientacion)
                    # En la dirección opuesta hay que poner la puerta
                    # O simplificar asumiendo un solo sentido de creación si se hace bien el JSON
                elif tipo == 'PuertaUnidireccional':
                    hab_destino = self.dict_habitaciones[elem_data['hacia']]
                    puerta = PuertaUnidireccional(hab_core, hab_destino)
                    hab_core.poner_en_orientacion(puerta, orientacion)
                elif tipo == 'EspejoMagico':
                    hab_core.poner_en_orientacion(EspejoMagico(self.laberinto), orientacion)

        # 3. Crear Personaje
        p_data = data.get('personaje')
        if p_data:
            personaje = Personaje(p_data['nombre'], p_data['vidas'], p_data['poder'])
            personaje.posicion = self.dict_habitaciones[p_data['posicion_id']]
            self.juego.personaje = personaje

        # 4. Crear Bichos
        for b_data in data.get('bichos', []):
            modo_str = b_data['modo']
            if modo_str == 'Agresivo': modo = Agresivo()
            elif modo_str == 'BichoCopion': modo = BichoCopion()
            else: modo = Perezoso()
            
            bicho = Bicho(b_data['vidas'], b_data['poder'], modo, b_data['id'])
            bicho.posicion = self.dict_habitaciones[b_data['posicion_id']]
            self.juego.bichos.append(bicho)
