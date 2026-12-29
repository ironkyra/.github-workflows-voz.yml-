#!/usr/bin/env python3
"""Convierte guiones_hombre/*.txt en audios_hombre/<nombre>.mp3 + <nombre>.json (tiempos por palabra).

Primera línea opcional del guion para elegir voz y velocidad:
  #voz: es-MX-JorgeNeural +10%
Si no se pone, usa es-MX-JorgeNeural a +10%.
"""
import asyncio, json, os, sys
import edge_tts

async def generar(ruta, salida_dir):
    texto = open(ruta, encoding="utf-8").read().strip()
    voz, vel = "es-MX-JorgeNeural", "+10%"
    if texto.startswith("#voz:"):
        primera, texto = texto.split("\n", 1)
        partes = primera[5:].split()
        if partes:
            voz = partes[0]
        if len(partes) > 1:
            vel = partes[1]
        texto = texto.strip()
    nombre = os.path.splitext(os.path.basename(ruta))[0]
    com = edge_tts.Communicate(texto, voz, rate=vel, boundary="WordBoundary")
    palabras = []
    with open(os.path.join(salida_dir, nombre + ".mp3"), "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                palabras.append({"w": ch["text"], "t": ch["offset"] / 1e7, "d": ch["duration"] / 1e7})
    with open(os.path.join(salida_dir, nombre + ".json"), "w", encoding="utf-8") as f:
        json.dump({"voz": voz, "velocidad": vel, "palabras": palabras}, f, ensure_ascii=False, indent=1)
    print("Listo:", nombre, voz, len(palabras), "palabras")

if __name__ == "__main__":
    os.makedirs("audios_hombre", exist_ok=True)
    for ruta in sys.argv[1:]:
        asyncio.run(generar(ruta, "audios_hombre"))
