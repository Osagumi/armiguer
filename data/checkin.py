from data.db import conectar
from datetime import datetime, date

def init():
    con = conectar()
    con.execute("""
        CREATE TABLE IF NOT EXISTS checkin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            energia INTEGER NOT NULL,
            sprint TEXT NOT NULL,
            highlight TEXT
        )
    """)
    con.commit()
    con.close()

def guardar(energia: int, sprint: str, highlight: str = None):
    con = conectar()
    con.execute(
        "INSERT INTO checkin (fecha, energia, sprint, highlight) VALUES (?, ?, ?, ?)",
        (date.today().isoformat(), energia, sprint, highlight)
    )
    con.commit()
    con.close()

def hoy() -> dict:
    con = conectar()
    row = con.execute(
        "SELECT energia, sprint, highlight FROM checkin WHERE fecha = ? ORDER BY id DESC LIMIT 1",
        (date.today().isoformat(),)
    ).fetchone()
    con.close()
    if row:
        return {"energia": row[0], "sprint": row[1], "highlight": row[2]}
    return None

def ya_hizo_checkin() -> bool:
    return hoy() is not None

def energia_a_sprint(energia: int) -> str:
    if energia >= 4:
        return "creativo"
    elif energia == 3:
        return "urgente"
    elif energia == 2:
        return "admin"
    else:
        return "descanso"