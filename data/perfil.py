from data.db import conectar

def init():
    con = conectar()
    con.execute("""
        CREATE TABLE IF NOT EXISTS perfil (
            clave TEXT PRIMARY KEY,
            valor TEXT NOT NULL
        )
    """)
    con.commit()
    con.close()

def guardar(clave: str, valor: str):
    con = conectar()
    con.execute(
        "INSERT OR REPLACE INTO perfil (clave, valor) VALUES (?, ?)",
        (clave, valor)
    )
    con.commit()
    con.close()

def obtener(clave: str) -> str:
    con = conectar()
    row = con.execute(
        "SELECT valor FROM perfil WHERE clave = ?", (clave,)
    ).fetchone()
    con.close()
    return row[0] if row else None

def obtener_todo() -> dict:
    con = conectar()
    rows = con.execute("SELECT clave, valor FROM perfil").fetchall()
    con.close()
    return {r[0]: r[1] for r in rows}