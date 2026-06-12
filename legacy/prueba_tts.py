from kokoro import KPipeline
import sounddevice as sd
import soundfile as sf

pipeline = KPipeline(lang_code='e')
generator = pipeline("Hola, soy tu asistente personal.", voice='ef_dora')

for i, (gs, ps, audio) in enumerate(generator):
    sd.play(audio, samplerate=24000)
    sd.wait()