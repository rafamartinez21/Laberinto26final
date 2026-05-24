import unittest
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from laberinto.juego import Juego, LaberintoBuilder
from laberinto.mapa import Habitacion, Pared, Puerta, PuertaUnidireccional, EspejoMagico, HabitacionPegajosa
from laberinto.enums import Orientacion
from laberinto.entes import Personaje
from laberinto.comandos import Abrir, Entrar, Silbar
from laberinto.excepciones import PuertaCerradaException

class TestLaberinto(unittest.TestCase):
    def setUp(self):
        self.juego = Juego()
        self.hab1 = Habitacion(1)
        self.hab2 = Habitacion(2)
        self.personaje = Personaje("Test", 3, 1)
        self.personaje.posicion = self.hab1
        self.juego.personaje = self.personaje

    def test_puerta_unidireccional(self):
        # Lado 1 (hab1), Lado 2 (hab2)
        puerta = PuertaUnidireccional(self.hab1, self.hab2)
        self.hab1.poner_en_orientacion(puerta, Orientacion.ESTE)
        self.hab2.poner_en_orientacion(puerta, Orientacion.OESTE)

        # Personaje en hab 1 intenta abrir
        self.juego.ejecutar_comando(Abrir(Orientacion.ESTE))
        self.assertTrue(puerta.estado.esta_abierta())

        # Personaje entra y cruza a hab 2
        self.juego.ejecutar_comando(Entrar(Orientacion.ESTE))
        self.assertEqual(self.personaje.posicion, self.hab2)
        # La puerta debería cerrarse automáticamente
        self.assertFalse(puerta.estado.esta_abierta())

        # Intenta abrir desde hab 2 (Oeste)
        self.juego.ejecutar_comando(Abrir(Orientacion.OESTE))
        self.assertFalse(puerta.estado.esta_abierta()) # No se puede abrir

        # Intenta entrar estando cerrada
        with self.assertRaises(Exception): # O la que defina ejecutar_comando
            puerta.entrar(self.personaje)

    def test_memento(self):
        self.juego.guardar_memento()
        self.personaje.recibir_dano(2)
        self.assertEqual(self.personaje.vidas, 1)

        self.juego.rebobinar()
        self.assertEqual(self.personaje.vidas, 3)

    def test_habitacion_pegajosa(self):
        hab_pegajosa = HabitacionPegajosa(self.hab2)
        puerta = Puerta(self.hab1, hab_pegajosa)
        self.hab1.poner_en_orientacion(puerta, Orientacion.ESTE)
        
        self.juego.ejecutar_comando(Abrir(Orientacion.ESTE))
        self.juego.ejecutar_comando(Entrar(Orientacion.ESTE))
        
        self.assertEqual(self.personaje.posicion.id_contenedor, 2)
        self.assertEqual(self.personaje.turnos_atrapado, 1)

if __name__ == '__main__':
    unittest.main()
