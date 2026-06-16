import re
from datetime import datetime
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
import data.config as config
import data.db as db
import core.claude_client as claude_client
import data.memoria as memoria
import core.system_prompt as system_prompt
import data.checkin as checkin
import data.pruebas as pruebas
import data.cierres as cierres
import data.aprendizajes as aprendizajes

# Inicializar todas las tablas de una
db.init_all()

# Estado conversacional por chat: {chat_id: {"flujo": ..., "paso": ..., "datos": {}}}
estado = {}


def extraer_energia(texto: str):
    m = re.search(r"[1-5]", texto)
    return int(m.group()) if m else None


def responder_normal(mensaje: str) -> str:
    memoria.guardar("user", mensaje)
    historial = memoria.cargar_ultimos(10)
    texto = claude_client.chat(historial)
    memoria.guardar("assistant", texto)
    return texto


def mensaje_post_checkin(energia: int, sprint: str, highlight: str) -> str:
    extras = []
    proximas = pruebas.obtener_proximas(7)
    if proximas:
        p = proximas[0]
        dias = pruebas.dias_restantes(p["fecha"])
        extras.append(f"No te olvides: {p['nombre']} de {p['materia']} en {dias} días ({p['fecha']}).")
    pendiente = cierres.necesita_para_hoy()
    if pendiente:
        extras.append(f"Ayer dijiste que para hoy necesitabas: {pendiente}.")
    contexto_extra = " ".join(extras)
    prompt = (
        f"Hice mi check-in. Energía: {energia}/5. Sprint sugerido: {sprint}. "
        f"Mi hito del día es: {highlight}. {contexto_extra} "
        f"Salúdame con cariño y dame un empujón corto y amable para arrancar, recordándome lo importante."
    )
    return claude_client.chat([{"role": "user", "content": prompt}])


def manejar_checkin(chat_id: int, mensaje: str) -> str:
    f = estado[chat_id]
    if f["paso"] == "energia":
        energia = extraer_energia(mensaje)
        if energia is None:
            return "Dame un numerito del 1 al 5 nomás, para saber cómo venís."
        f["datos"]["energia"] = energia
        f["paso"] = "highlight"
        return "Anotado. ¿Y cuál es el hito de hoy? Una sola cosa que te gustaría sacar adelante."
    if f["paso"] == "highlight":
        energia = f["datos"]["energia"]
        sprint = checkin.energia_a_sprint(energia)
        checkin.guardar(energia, sprint, mensaje)
        del estado[chat_id]
        return mensaje_post_checkin(energia, sprint, mensaje)


def manejar_cierre(chat_id: int, mensaje: str) -> str:
    f = estado[chat_id]
    if f["paso"] == "hizo_hoy":
        f["datos"]["hizo_hoy"] = mensaje
        f["paso"] = "necesita"
        return "Gracias por contarme. ¿Y qué necesitás para mañana?"
    if f["paso"] == "necesita":
        cierres.guardar(f["datos"]["hizo_hoy"], mensaje)
        del estado[chat_id]
        return "Listo, día cerrado. Descansá tranquilo que mañana seguimos."


def manejar_prueba(chat_id: int, mensaje: str) -> str:
    f = estado[chat_id]
    pruebas.guardar_nota(f["datos"]["id"], mensaje)
    del estado[chat_id]
    return "Anotado lo que tenés que repasar. Lo tengo presente para recordártelo."


def manejar_flujo(chat_id: int, mensaje: str) -> str:
    flujo = estado[chat_id]["flujo"]
    if flujo == "checkin":
        return manejar_checkin(chat_id, mensaje)
    if flujo == "cierre":
        return manejar_cierre(chat_id, mensaje)
    if flujo == "prueba":
        return manejar_prueba(chat_id, mensaje)


async def responder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    mensaje = update.message.text
    print(f"Telegram [{chat_id}]: {mensaje}")

    # Allowlist: si está configurada, solo responde a chats autorizados
    if config.CHATS_AUTORIZADOS and chat_id not in config.CHATS_AUTORIZADOS:
        await update.message.reply_text("Este asistente es privado.")
        return

    # 1. Si hay un flujo activo, seguimos con él
    if chat_id in estado:
        texto = manejar_flujo(chat_id, mensaje)

    # 2. Check-in matutino: antes de cualquier otra cosa si no se hizo hoy
    elif not checkin.ya_hizo_checkin():
        estado[chat_id] = {"flujo": "checkin", "paso": "energia", "datos": {}}
        texto = "Buenas. Antes de arrancar el día, contame: ¿cómo andás de energía hoy? (1 a 5)"

    # 3. Cierre nocturno: después de las 21:00 si no se cerró el día
    elif datetime.now().hour >= 21 and not cierres.ya_hizo_cierre():
        estado[chat_id] = {"flujo": "cierre", "paso": "hizo_hoy", "datos": {}}
        texto = "Antes de seguir, cerremos el día tranquilos. ¿Qué hiciste hoy?"

    # 4. Análisis del mensaje: aprende sobre el usuario y detecta pruebas nuevas
    else:
        analisis = claude_client.analizar_mensaje(mensaje)

        ap = analisis.get("aprendizaje")
        if ap:
            aprendizajes.agregar(ap)

        prueba = analisis.get("prueba", {})
        if prueba.get("es_prueba"):
            pid = pruebas.agregar(prueba["nombre"], prueba["materia"], prueba["fecha"], prueba["tipo"])
            estado[chat_id] = {"flujo": "prueba", "paso": "nota", "datos": {"id": pid}}
            texto = (f"Anotada: {prueba['nombre']} de {prueba['materia']} para el {prueba['fecha']}. "
                     "¿Qué necesitás repasar para esto?")
        else:
            # 5. Respuesta normal
            texto = responder_normal(mensaje)

    print(f"Asistente: {texto}")
    await update.message.reply_text(texto)


app = Application.builder().token(config.TELEGRAM_TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, responder))

print("Bot de Telegram corriendo...")
app.run_polling()
