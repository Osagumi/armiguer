import data.checkin as checkin
import ollama
import core.system_prompt as system_prompt

checkin.init()

def hacer_checkin(energia: int, highlight: str) -> str:
    sprint = checkin.energia_a_sprint(energia)
    checkin.guardar(energia, sprint, highlight)

    respuesta = ollama.chat(
        model="llama3.2",
        messages=[
            {"role": "system", "content": system_prompt.construir()},
            {"role": "user", "content": f"Hice mi check-in. Energía: {energia}/5. Sprint: {sprint}. Mi hito del día es: {highlight}. Dame un empujón corto para arrancar."}
        ]
    )
    return respuesta['message']['content']

def ya_hizo_checkin() -> bool:
    return checkin.hoy() is not None

def obtener_contexto() -> dict:
    return checkin.hoy()