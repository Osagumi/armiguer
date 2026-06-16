import sqlite3
from datetime import date, datetime

DB_PATH = "memoria.db"

def init():
    con = sqlite3.connect(DB_PATH)
    con.execute("""
        CREATE TABLE IF NOT EXISTS actividades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            fecha_inicio TEXT,
            fecha_termino TEXT NOT NULL,
            dificultad INTEGER NOT NULL DEFAULT 3,
            tipo TEXT NOT NULL DEFAULT 'tarea',
            tiempo_estimado_horas REAL NOT NULL DEFAULT 1.0,
            estado TEXT NOT NULL DEFAULT 'pendiente',
            notas TEXT
        )
    """)
    con.commit()
    con.close()


def agregar(nombre: str, fecha_termino: str, fecha_inicio: str = None,
            dificultad: int = 3, tipo: str = "tarea",
            tiempo_estimado_horas: float = 1.0, notas: str = None) -> int:
    con = sqlite3.connect(DB_PATH)
    cur = con.execute(
        """INSERT INTO actividades 
           (nombre, fecha_inicio, fecha_termino, dificultad, tipo, tiempo_estimado_horas, notas)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (nombre, fecha_inicio, fecha_termino, dificultad, tipo, tiempo_estimado_horas, notas)
    )
    con.commit()
    nuevo_id = cur.lastrowid
    con.close()
    return nuevo_id


def obtener_todas(incluir_hechas: bool = False) -> list:
    con = sqlite3.connect(DB_PATH)
    if incluir_hechas:
        rows = con.execute(
            "SELECT id, nombre, fecha_inicio, fecha_termino, dificultad, tipo, tiempo_estimado_horas, estado, notas FROM actividades"
        ).fetchall()
    else:
        rows = con.execute(
            "SELECT id, nombre, fecha_inicio, fecha_termino, dificultad, tipo, tiempo_estimado_horas, estado, notas FROM actividades WHERE estado != 'hecho'"
        ).fetchall()
    con.close()
    return [_row_to_dict(r) for r in rows]


def marcar_estado(id: int, estado: str):
    con = sqlite3.connect(DB_PATH)
    con.execute("UPDATE actividades SET estado = ? WHERE id = ?", (estado, id))
    con.commit()
    con.close()


def eliminar(id: int):
    con = sqlite3.connect(DB_PATH)
    con.execute("DELETE FROM actividades WHERE id = ?", (id,))
    con.commit()
    con.close()


def _row_to_dict(r) -> dict:
    return {
        "id": r[0], "nombre": r[1], "fecha_inicio": r[2], "fecha_termino": r[3],
        "dificultad": r[4], "tipo": r[5], "tiempo_estimado_horas": r[6],
        "estado": r[7], "notas": r[8]
    }


# ─── Cálculo de prioridad (WSJF adaptado) ──────────────────────────

PESO_TIPO = {
    "examen_final": 3.0,
    "examen_parcial": 2.0,
    "entrega": 1.5,
    "tarea": 1.0,
    "personal": 0.7,
}


def dias_restantes(fecha_termino: str) -> int:
    return max(0, (date.fromisoformat(fecha_termino) - date.today()).days)


def calcular_prioridad(actividad: dict) -> float:
    dias = dias_restantes(actividad["fecha_termino"])
    urgencia = 1 / (dias + 1)  # +1 para evitar división por cero, hoy = urgencia 1.0

    peso_tipo = PESO_TIPO.get(actividad["tipo"], 1.0)
    dificultad = actividad["dificultad"]
    esfuerzo = max(0.25, actividad["tiempo_estimado_horas"])

    prioridad = (urgencia * peso_tipo * dificultad) / esfuerzo
    return round(prioridad, 3)


def obtener_priorizadas(incluir_hechas: bool = False) -> list:
    actividades = obtener_todas(incluir_hechas)
    for a in actividades:
        a["prioridad"] = calcular_prioridad(a)
        a["dias_restantes"] = dias_restantes(a["fecha_termino"])
    actividades.sort(key=lambda a: a["prioridad"], reverse=True)
    return actividades