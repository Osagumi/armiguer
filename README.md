# Armiguer

Mi primera obra: un asistente personal con IA que vivía en mi PC, me hablaba por Telegram y se acordaba de mí. La idea era tener un Alfred, pero chileno.

Lo construí entre mayo y julio de 2026, copiando y pegando a mano el código que me iba dando Claude, archivo por archivo, y rompiéndolo hasta entenderlo. Ya no lo desarrollo. Lo dejo publicado por lo que aprendí haciéndolo.

## Qué hacía

- **Conversar** por Telegram, con personalidad propia y el historial reciente como contexto.
- **Conocerme**: un perfil fijo (carrera, horarios, intereses) más notas que iba guardando con el tiempo.
- **Anotar cosas**: si le decía "el lunes tengo prueba de álgebra", el modelo llamaba a una función y la prueba quedaba en la base de datos.
- **Priorizar** las tareas pendientes con una fórmula, no a ojo.
- **Organizar el día por energía**: un check-in de 1 a 5 en la mañana y un cierre en la noche.
- **Escuchar y hablar** en el PC, con reconocimiento y síntesis de voz locales.

## Cómo funcionaba

```mermaid
flowchart LR
    U[Yo] <-->|texto| T[Bot de Telegram]
    U <-->|voz| V[Whisper + Kokoro]
    T --> C[Cliente de Claude]
    V --> C
    P[System prompt] --> C
    C <-->|tool use| H[Herramientas]
    H <--> D[(SQLite)]
    D --> P
    S[Scheduler] -.->|nunca llegó a enviar| T
```

El system prompt se armaba de nuevo en cada mensaje: personalidad, hora, perfil, tareas priorizadas, energía del día y notas guardadas. Así, un modelo que no recuerda nada entre llamadas parecía tener memoria.

| Parte | Tecnología |
|---|---|
| Cerebro | Claude Haiku 4.5 por API (al principio, Llama 3.2 local con Ollama) |
| Mensajería | python-telegram-bot |
| Datos | SQLite |
| Voz a texto | Whisper `small` + silero-vad |
| Texto a voz | Kokoro |

### La fórmula de prioridad

Es una adaptación de WSJF (*Weighted Shortest Job First*):

```
prioridad = (urgencia × peso_del_tipo × dificultad) / horas_estimadas
urgencia  = 1 / (días_restantes + 1)
```

| Actividad | Días | Dificultad | Horas | Prioridad |
|---|---|---|---|---|
| Tarea corta | 1 | 2 | 1 | 1.000 |
| Certamen | 2 | 4 | 3 | 0.889 |
| Examen final | 31 | 5 | 10 | 0.047 |

La tarea corta le gana al certamen. Es lo que busca WSJF, sacar rápido lo chico y urgente, pero también su trampa: un examen grande puede quedar enterrado hasta que ya es tarde.

## Decisiones, y lo que cambié

**Del modelo local a la API.** Partí con Llama 3.2 en mi GTX 1650 de 4 GB. Pasarme a Claude me dio mejores respuestas y tool use, a cambio de pagar por uso y de que mis mensajes salieran del PC. Los datos seguían guardados en mi máquina, pero no era un sistema 100 % privado.

**De parsear JSON a tool use.** Primero le pedía al modelo un JSON por cada mensaje y lo interpretaba a mano: dos llamadas a la API por mensaje. Después definí herramientas y el modelo decidía cuándo usarlas.

**De siete módulos sueltos a un esquema.** Agregué tablas a medida que se me ocurrían funciones, y terminé con `pruebas` y `actividades` guardando casi lo mismo. Paré, dibujé el modelo entidad-relación, las fusioné, agregué claves foráneas y junté todo el acceso a datos en un solo archivo.

## Lo que salió mal

**El scheduler nunca mandó un mensaje.** Corría en un hilo aparte y desde ahí llamaba a `asyncio.create_task()`, que solo funciona dentro del hilo donde corre el event loop. El primer envío lanzaba `RuntimeError: no running event loop` y mataba el hilo, mientras el bot seguía respondiendo como si nada. La solución:

```python
# mal: el hilo del scheduler no tiene event loop
scheduler.iniciar(lambda t: asyncio.create_task(send(t)))

# bien: se le entrega la tarea al loop del bot
loop = asyncio.get_running_loop()
scheduler.iniciar(lambda t: asyncio.run_coroutine_threadsafe(send(t), loop))
```

**Subí mis API keys a GitHub.** Saqué el archivo del repo y regeneré las claves. Lo segundo es lo que importa: borrar el archivo no lo borra del historial de git.

**El bot creía tener funciones que no tenía.** Le describía sus propios módulos en `core/ARMIGUER.md`, el archivo quedó desactualizado y él ofrecía cosas que ya no existían. Si un documento alimenta al modelo, se mantiene igual que el código.

**Era cargante.** Quería un amigo y me salió un jefe de proyecto preguntando qué iba a hacer hoy. La personalidad del prompt pesaba tanto como cualquier función.

## Lo que haría distinto

1. Diseñar el esquema antes de la tercera función, no después de la séptima.
2. Usar variables de entorno desde el primer commit.
3. Registrar los errores del scheduler, para que nunca más falle callado.
4. Escribir al menos una prueba por herramienta. Una prueba de "guardar nota" habría encontrado un error de tipeo que quedó en el repo.
5. Usarlo una semana antes de agregarle algo más.

## Estado del repo

Es un registro, **no arranca recién clonado**:

- Contiene la versión de junio de 2026. El tool use, el esquema nuevo y el scheduler son posteriores y no están acá.
- Faltan `core/claude_client.py` y `data/config.py`, que quedaron fuera por `.gitignore`.
- `data/aprendizajes.py` tiene un error de tipeo en `agregar()`.

```
core/     system prompt y mapa del sistema
data/     acceso a SQLite, un módulo por tabla
main/     bot de Telegram
legacy/   versión de voz y primeras pruebas con Ollama
setup/    carga inicial del perfil
```

## Por qué lo dejé

A fines de 2026 aparecieron asistentes como Hark y Claude Duet, que hacen casi todo lo que yo quería y bastante más. Competir con eso no tenía sentido. Haber armado una versión chica a mano, en cambio, me dejó entendiendo cómo funcionan por dentro.

Descansa, Armiguer. Fuiste un buen mayordomo.
