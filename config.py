import os

# === Secretos ===
# Este archivo está en .gitignore: no lo subas a ningún repo ni lo compartas.
# Si definís las variables de entorno ANTHROPIC_API_KEY o TELEGRAM_TOKEN,
# esas tienen prioridad sobre los valores de abajo.

ANTHROPIC_API_KEY = os.environ.get(
    "ANTHROPIC_API_KEY",
    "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"
)

TELEGRAM_TOKEN = os.environ.get(
    "TELEGRAM_TOKEN",
    "8466125587:AAH9tn0retIlC8x5FTe0jdMiUhLewZQ93bI"
)

# === Allowlist ===
# chat_id de Telegram autorizados a usar el bot. Vacío = cualquiera puede usarlo.
# El bot imprime el chat_id de cada mensaje en consola: copialo acá para blindarlo.
# Ej: CHATS_AUTORIZADOS = {123456789}
CHATS_AUTORIZADOS = set()
