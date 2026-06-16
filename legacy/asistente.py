import whisper
import sounddevice as sd
import numpy as np
import core.claude_client as claude_client
import torch
from kokoro import KPipeline
import data.memoria as memoria
import core.system_prompt as system_prompt

# Inicializar memoria
memoria.init()

# Cargar modelos
print("Cargando modelos...")
modelo_voz = whisper.load_model("small")
tts = KPipeline(lang_code='e')
print("Listo. Hablá cuando quieras. Ctrl+C para salir.")


def hablar(texto):
    generator = tts(texto, voice='ef_dora')
    for _, _, audio in generator:
        sd.play(audio, samplerate=24000)
        sd.wait()

def sonido_aviso():
    frecuencia = 880
    duracion = 0.3
    t = np.linspace(0, duracion, int(24000 * duracion))
    ding = (np.sin(2 * np.pi * frecuencia * t) * 0.8).astype(np.float32)
    sd.play(ding, samplerate=24000)
    sd.wait()

def escuchar():
    model_vad, utils = torch.hub.load('snakers4/silero-vad', 'silero_vad')
    (get_speech_timestamps, _, read_audio, *_) = utils

    samplerate = 16000
    frame_size = 512

    sonido_aviso()
    print("\nEscuchando...")
    frames = []
    silencio_count = 0
    hablando = False

    with sd.RawInputStream(samplerate=samplerate, channels=1, dtype='int16', blocksize=frame_size) as stream:
        while True:
            frame, _ = stream.read(frame_size)
            audio_chunk = torch.frombuffer(bytes(frame), dtype=torch.int16).float() / 32768.0

            prob = model_vad(audio_chunk, samplerate).item()
            es_voz = prob > 0.5

            if es_voz:
                hablando = True
                silencio_count = 0
                frames.append(bytes(frame))
            elif hablando:
                frames.append(bytes(frame))
                silencio_count += 1
                if silencio_count > 30:
                    break

    audio = np.frombuffer(b''.join(frames), dtype=np.int16).astype(np.float32) / 32768.0
    resultado = modelo_voz.transcribe(audio)
    return resultado['text']

def pensar(mensaje):
    memoria.guardar("user", mensaje)
    historial = memoria.cargar_ultimos(10)
    mensajes = [{"role": "system", "content": system_prompt.construir()}] + historial
    
    texto = claude_client.chat(historial)
    
    memoria.guardar("assistant", texto)
    return texto

while True:
    texto = escuchar()
    print(f"Vos: {texto}")

    if texto.strip() == "":
        print("No escuché nada, intentá de nuevo.")
        continue

    respuesta = pensar(texto)
    print(f"Asistente: {respuesta}\n")
    hablar(respuesta)