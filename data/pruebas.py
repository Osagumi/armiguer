from data.db import conectar
from datetime import datetime, date, timedelta

def init():
    con = conectar()
    con.execute("""
        CREATE TABLE IF NOT EXISTS pruebas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            materia TEXT NOT NULL,
            fecha TEXT NOT NULL,
            tipo TEXT NOT NULL,
            notas TEXT
        )
    """)
    # migración para bases viejas sin la columna notas
    cols = [r[1] for r in con.execute("PRAGMA table_info(pruebas)").fetchall()]
    if "notas" not in cols:
        con.execute("ALTER TABLE pruebas ADD COLUMN notas TEXT")
    con.commit()
    con.close()

def agregar(nombre: str, materia: str, fecha: str, tipo: str, notas: str = None) -> int:
    con = conectar()
    cur = con.execute(
        "INSERT INTO pruebas (nombre, materia, fecha, tipo, notas) VALUES (?, ?, ?, ?, ?)",
        (nombre, materia, fecha, tipo, notas)
    )
    con.commit()
    nuevo_id = cur.lastrowid
    con.close()
    return nuevo_id

def guardar_nota(id: int, notas: str):
    con = conectar()
    con.execute("UPDATE pruebas SET notas = ? WHERE id = ?", (notas, id))
    con.commit()
    con.close()

def obtener_todas() -> list:
    con = conectar()
    rows = con.execute(
        "SELECT id, nombre, materia, fecha, tipo, notas FROM pruebas ORDER BY fecha ASC"
    ).fetchall()
    con.close()
    return [{"id": r[0], "nombre": r[1], "materia": r[2], "fecha": r[3], "tipo": r[4], "notas": r[5]} for r in rows]

def obtener_proximas(dias: int = 30) -> list:
    hoy = date.today()
    limite = hoy + timedelta(days=dias)
    con = conectar()
    rows = con.execute(
        "SELECT id, nombre, materia, fecha, tipo, notas FROM pruebas WHERE fecha BETWEEN ? AND ? ORDER BY fecha ASC",
        (hoy.isoformat(), limite.isoformat())
    ).fetchall()
    con.close()
    return [{"id": r[0], "nombre": r[1], "materia": r[2], "fecha": r[3], "tipo": r[4], "notas": r[5]} for r in rows]

def eliminar(id: int):
    con = conectar()
    con.execute("DELETE FROM pruebas WHERE id = ?", (id,))
    con.commit()
    con.close()

def dias_restantes(fecha: str) -> int:
    return (date.fromisoformat(fecha) - date.today()).days