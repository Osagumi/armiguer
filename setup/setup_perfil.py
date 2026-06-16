import data.perfil as perfil

perfil.init()

print("=== Configuración del perfil ===\n")

nombre = input("Tu nombre: ")
carrera = input("Tu carrera: ")
universidad = input("Tu universidad: ")
hora_despertar = input("¿A qué hora te levantás normalmente? (ej: 8): ")
hora_dormir = input("¿A qué hora te dormís normalmente? (ej: 23): ")
idioma = input("¿Preferís que el asistente hable en español o inglés? (es/en): ")

perfil.guardar("nombre", nombre)
perfil.guardar("carrera", carrera)
perfil.guardar("universidad", universidad)
perfil.guardar("hora_despertar", hora_despertar)
perfil.guardar("hora_dormir", hora_dormir)
perfil.guardar("idioma", idioma)

print("\nPerfil guardado.")
print(perfil.obtener_todo())