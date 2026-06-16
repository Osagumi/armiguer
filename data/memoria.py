from data.db import conectar
from datetime import datetime

def init():
    con = conectar()
    con.execute("""
        CREATE TABLE IF NOT EXISTS historial (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rol TEXT NOT NULL,
            mensaje TEXT NOT NULL,
            fecha TEXT NOT NULL
        )
    """)
    con.commit()
    con.close()

def guardar(rol: str, mensaje: str):
    con = conectar()
    con.execute(
        "INSERT INTO historial (rol, mensaje, fecha) VALUES (?, ?, ?)",
        (rol, mensaje, datetime.now().isoformat())
    )
    con.commit()
    con.close()

def cargar_ultimos(n: int = 10) -> list:
    con = conectar()
    rows = con.execute(
        "SELECT rol, mensaje FROM historial ORDER BY id DESC LIMIT ?", (n,)
    ).fetchall()
    con.close()
    return [{"role": r[0], "content": r[1]} for r in reversed(rows)]

def limpiar():
    con = conectar()
    con.execute("DELETE FROM historial")
    con.commit()
    con.close()