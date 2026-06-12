import ollama

def chat(mensaje):
    respuesta = ollama.chat(
        model="llama3.2",
        messages=[{"role": "user", "content": mensaje}]
    )
    return respuesta["message"]["content"]


def bienvenida(contexto):
    saludo = ollama.chat(
        model="llama3.2",
        messages=[{"role": "user", "content": contexto}]
    )
    return saludo["message"]["content"]




while True:
    contexto = "Eres un asistente virtual amigable y servicial. Saluda al usuario y ofrécele ayuda."
    print(bienvenida(contexto))
    entrada = input("Vos: ")
    if entrada.lower() == "salir":
        break
    respuesta = chat(entrada)
    print(f"Asistente: {respuesta}\n")