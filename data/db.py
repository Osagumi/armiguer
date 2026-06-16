import os
import sqlite3

# Ruta absoluta anclada a este archivo: no importa desde dónde se lance el bot,
# siempre usa la misma base de datos.
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "memoria.db")

def conectar():
    return sqlite3.connect(DB_PATH)

def init_all():
    # Crea/migra todas las tablas de una. Se llama una sola vez al arrancar.
    import data.memoria as memoria, data.perfil as perfil, data.checkin as checkin, data.pruebas as pruebas, data.cierres as cierres, data.aprendizajes as aprendizajes
    for m in (memoria, perfil, checkin, pruebas, cierres, aprendizajes):
        m.init()
