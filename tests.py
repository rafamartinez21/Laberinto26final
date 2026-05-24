import unittest
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from laberinto.juego import Juego
from laberinto.mapa import Habitacion, Pared, Puerta, PuertaUnidireccional, EspejoMagico, HabitacionPegajosa, PuertaConCerradura, Llave, ParedBomba
from laberinto.orientaciones import Norte, Sur, Este, Oeste
from laberinto.entes import Personaje, Bicho
from laberinto.comandos import Abrir, Entrar, Silbar
from laberinto.excepciones import PuertaCerradaException
from laberinto.observer import Observador
from laberinto.modos import Agresivo

class DummyLogger(Observador):
    def __init__(self):
        self.eventos = []
    def actualizar(self, evento, datos=None):
        self.eventos.append(evento)

class TestLaberinto(unittest.TestCase):
    def setUp(self):
        self.juego = Juego()
        self.hab1 = Habitacion(1)
        self.hab2 = Habitacion(2)
        self.juego.laberinto.habitacion_inicial = self.hab1
        
        self.personaje = Personaje("Test", 3, 1)
        self.personaje.posicion = self.hab1
        self.juego.personaje = self.personaje

    def test_puerta_unidireccional(self):
        # Lado 1 (hab1), Lado 2 (hab2)
        puerta = PuertaUnidireccional(self.hab1, self.hab2)
        self.hab1.poner_en_orientacion(puerta, Este())
        self.hab2.poner_en_orientacion(puerta, Oeste())

        self.juego.ejecutar_comando(Abrir(Este()))
        self.assertTrue(puerta.estado.esta_abierta())

        self.juego.ejecutar_comando(Entrar(Este()))
        self.assertEqual(self.personaje.posicion, self.hab2)
        # La puerta debería cerrarse automáticamente
        self.assertFalse(puerta.estado.esta_abierta())

        # Intenta abrir desde hab 2 (Oeste)
        self.juego.ejecutar_comando(Abrir(Oeste()))
        self.assertFalse(puerta.estado.esta_abierta())

    def test_memento(self):
        self.personaje.x = 2
        self.personaje.y = 2
        self.juego.guardar_memento()
        
        self.personaje.recibir_dano(2)
        self.personaje.x = 4
        self.assertEqual(self.personaje.vidas, 1)

        self.juego.rebobinar()
        self.assertEqual(self.personaje.vidas, 3)
        self.assertEqual(self.personaje.x, 2)

    def test_habitacion_pegajosa(self):
        hab_pegajosa = HabitacionPegajosa(self.hab2)
        puerta = Puerta(self.hab1, hab_pegajosa)
        self.hab1.poner_en_orientacion(puerta, Este())
        
        self.juego.ejecutar_comando(Abrir(Este()))
        self.juego.ejecutar_comando(Entrar(Este()))
        
        self.assertEqual(self.personaje.posicion.id_contenedor, 2)
        self.assertEqual(self.personaje.turnos_atrapado, 1)

    def test_espejo_magico(self):
        espejo = EspejoMagico(self.juego.laberinto)
        self.hab2.poner_en_orientacion(espejo, Este())
        self.personaje.posicion = self.hab2
        
        self.juego.ejecutar_comando(Entrar(Este()))
        # Debe teletransportar a hab1 (habitacion_inicial)
        self.assertEqual(self.personaje.posicion, self.hab1)

    def test_pared_bomba(self):
        bomba = ParedBomba()
        self.hab1.poner_en_orientacion(bomba, Norte())
        
        vidas_antes = self.personaje.vidas
        # Recibe daño y lanza excepcion (o capturamos la excepcion)
        try:
            self.juego.ejecutar_comando(Entrar(Norte()))
        except Exception:
            pass
        self.assertEqual(self.personaje.vidas, vidas_antes - 1)

    def test_llaves_y_cerraduras(self):
        puerta = PuertaConCerradura(self.hab1, self.hab2)
        self.hab1.poner_en_orientacion(puerta, Sur())
        
        # Sin llave, no se abre
        self.juego.ejecutar_comando(Abrir(Sur()))
        self.assertFalse(puerta.estado.esta_abierta())
        
        # Recoger llave
        llave = Llave()
        self.personaje.inventario.append(llave)
        
        # Con llave, se abre
        self.juego.ejecutar_comando(Abrir(Sur()))
        self.assertTrue(puerta.estado.esta_abierta())
        # Consume llave
        self.assertEqual(len(self.personaje.inventario), 0)

    def test_observer(self):
        logger = DummyLogger()
        self.juego.suscribir(logger)
        
        self.juego.ejecutar_comando(Silbar(self.juego))
        self.assertIn("comando_ejecutado", logger.eventos)

    def test_grid_coordenadas_y_bichos(self):
        bicho = Bicho(2, 1, Agresivo(), 1)
        bicho.posicion = self.hab1
        bicho.x = 0
        bicho.y = 0
        self.juego.bichos.append(bicho)
        
        self.personaje.x = 2
        self.personaje.y = 0
        
        # Bicho debería acercarse
        self.juego.turno_bichos()
        self.assertEqual(bicho.x, 1) # Se mueve de 0 a 1 persiguiendo a x=2

if __name__ == '__main__':
    unittest.main()
