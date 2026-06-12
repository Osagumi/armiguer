from db import conectar
from datetime import datetime

def init():
    con = conectar()
    con.execute("""
        CREATE TABLE IF NOT EXISTS aprendizajes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            texto TEXT NOT NULL,
            fecha TEXT NOT NULL
        )
    """)
    con.commit()
    con.close()

def agregar(texto: str):
    con = conectar()
    con.execute(
        "INSERT INTO aprendizajes (texto, fecha) VALUES (?, ?)",
        (texto, datetime.now().isoformat())
    )
    con.commit()
    con.close()

def obtener_recientes(n: int = 15) -> list:
    con = conectar()
    rows = con.execute(
        "SELECT texto FROM aprendizajes ORDER BY id DESC LIMIT ?", (n,)
    ).fetchall()
    con.close()
    return [r[0] for r in reversed(rows)]
