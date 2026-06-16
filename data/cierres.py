from data.db import conectar
from datetime import date

def init():
    con = conectar()
    con.execute("""
        CREATE TABLE IF NOT EXISTS cierres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            hizo_hoy TEXT,
            necesita_manana TEXT
        )
    """)
    con.commit()
    con.close()

def guardar(hizo_hoy: str, necesita_manana: str):
    con = conectar()
    con.execute(
        "INSERT INTO cierres (fecha, hizo_hoy, necesita_manana) VALUES (?, ?, ?)",
        (date.today().isoformat(), hizo_hoy, necesita_manana)
    )
    con.commit()
    con.close()

def hoy() -> dict:
    con = conectar()
    row = con.execute(
        "SELECT hizo_hoy, necesita_manana FROM cierres WHERE fecha = ? ORDER BY id DESC LIMIT 1",
        (date.today().isoformat(),)
    ).fetchone()
    con.close()
    if row:
        return {"hizo_hoy": row[0], "necesita_manana": row[1]}
    return None

def ya_hizo_cierre() -> bool:
    return hoy() is not None

def necesita_para_hoy() -> str:
    # necesita_manana del último cierre anterior a hoy (lo que dejó pendiente ayer)
    con = conectar()
    row = con.execute(
        "SELECT necesita_manana FROM cierres WHERE fecha < ? ORDER BY id DESC LIMIT 1",
        (date.today().isoformat(),)
    ).fetchone()
    con.close()
    return row[0] if row else None
