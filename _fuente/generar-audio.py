#!/usr/bin/env python3
"""Genera el MP3 de "Noticias rápidas" de Pulso Kener a partir de un guion JSON.

Uso:  python3 _fuente/generar-audio.py _audio/guion-ed-XX.json
Salida: audio/pulsokener-ed-XX.mp3, audio/ultimo.json y escucha/index.html
(título, fecha, duración y minuto de inicio de cada bloque, para la página /escucha).

Necesita ffmpeg y el paquete edge-tts (voces neuronales de Microsoft en español de México).
Corre en GitHub Actions (.github/workflows/audio.yml), que sí tiene salida a internet.
"""
import asyncio, json, os, subprocess, sys, tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARCA, ARCHIVO_BASE = "Pulso Kener", "pulsokener"
PAUSA_TURNO = 0.35   # segundos entre una voz y la otra
PAUSA_BLOQUE = 0.8   # segundos entre bloques
VELOCIDAD = "+6%"    # un poco más ágil que la voz por defecto


def ff(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], check=True)


def duracion(ruta):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", ruta], capture_output=True, text=True, check=True)
    return float(out.stdout.strip())


def silencio(ruta, seg):
    ff("-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", str(seg), "-c:a", "pcm_s16le", ruta)


def cortinilla(ruta):
    # Dos notas cortas, suaves, como un "pulso": sirve de entrada y de salida.
    ff("-f", "lavfi", "-i", "sine=f=880:d=0.18", "-f", "lavfi", "-i", "sine=f=1318.5:d=0.45",
       "-filter_complex",
       "[0]afade=t=out:st=0.08:d=0.1,volume=0.25[a];[1]afade=t=out:st=0.05:d=0.4,volume=0.25[b];"
       "[a][b]concat=n=2:v=0:a=1,aresample=24000",
       "-ac", "1", "-c:a", "pcm_s16le", ruta)


async def voz(texto, voz_id, ruta_mp3):
    import edge_tts
    await edge_tts.Communicate(texto, voz_id, rate=VELOCIDAD).save(ruta_mp3)


async def main(ruta_guion):
    g = json.load(open(ruta_guion, encoding="utf-8"))
    ed = g["edicion"]
    tmp = tempfile.mkdtemp()
    piezas, capitulos, t = [], [], 0.0

    def agrega(ruta):
        nonlocal t
        piezas.append(ruta)
        t += duracion(ruta)

    cort = os.path.join(tmp, "cort.wav"); cortinilla(cort)
    s_turno = os.path.join(tmp, "s1.wav"); silencio(s_turno, PAUSA_TURNO)
    s_bloque = os.path.join(tmp, "s2.wav"); silencio(s_bloque, PAUSA_BLOQUE)

    agrega(cort); agrega(s_turno)
    n = 0
    for i, (nombre, lineas) in enumerate(g["bloques"]):
        capitulos.append({"bloque": nombre, "inicio": round(t, 1)})
        for quien, texto in lineas:
            n += 1
            mp3 = os.path.join(tmp, f"l{n:03d}.mp3")
            await voz(texto, g["voces"][quien], mp3)
            wav = mp3[:-4] + ".wav"
            ff("-i", mp3, "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", wav)
            agrega(wav); agrega(s_turno)
        if i < len(g["bloques"]) - 1:
            agrega(s_bloque)
    agrega(cort)

    lista = os.path.join(tmp, "lista.txt")
    with open(lista, "w") as f:
        f.writelines(f"file '{p}'\n" for p in piezas)

    os.makedirs(os.path.join(RAIZ, "audio"), exist_ok=True)
    salida = os.path.join(RAIZ, "audio", f"{ARCHIVO_BASE}-ed-{ed}.mp3")
    ff("-f", "concat", "-safe", "0", "-i", lista,
       "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "44100", "-ac", "1",
       "-c:a", "libmp3lame", "-b:a", "96k",
       "-metadata", f"title={MARCA} · {g['titulo']}",
       "-metadata", f"artist={MARCA} · Laboratorios Kener",
       "-metadata", f"album={MARCA} · Noticias rápidas",
       "-metadata", f"track={int(ed)}",
       "-metadata", "genre=Podcast", salida)

    meta = {
        "edicion": ed, "semana": g["semana"], "titulo": g["titulo"], "resumen": g["resumen"],
        "archivo": f"/audio/{ARCHIVO_BASE}-ed-{ed}.mp3", "duracion": round(duracion(salida), 1),
        "bytes": os.path.getsize(salida), "capitulos": capitulos,
    }
    json.dump(meta, open(os.path.join(RAIZ, "audio", "ultimo.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    pagina_escucha(meta)


def pagina_escucha(meta):
    """Escribe escucha/index.html (la liga fija pulso.kener.com.mx/escucha) con el audio más reciente."""
    import html
    plantilla = open(os.path.join(RAIZ, "_fuente", "escucha-plantilla.html"), encoding="utf-8").read()
    d = meta["duracion"]
    valores = {
        "TITULO": html.escape(meta["titulo"]), "ED": meta["edicion"], "SEMANA": html.escape(meta["semana"]),
        "SEMANA_CORTA": html.escape(meta["titulo"].split(" · ", 1)[-1]), "RESUMEN": html.escape(meta["resumen"]),
        "ARCHIVO": meta["archivo"], "DUR": str(d), "DUR_TXT": f"{int(d)//60}:{int(d)%60:02d}",
        "MIN": str(max(1, round(d / 60))), "MB": f"{meta['bytes']/1e6:.1f}",
        "CAPITULOS": json.dumps(meta["capitulos"], ensure_ascii=False),
    }
    for k, v in valores.items():
        plantilla = plantilla.replace("{{" + k + "}}", v)
    os.makedirs(os.path.join(RAIZ, "escucha"), exist_ok=True)
    open(os.path.join(RAIZ, "escucha", "index.html"), "w", encoding="utf-8").write(plantilla)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--solo-pagina"]:
        pagina_escucha(json.load(open(os.path.join(RAIZ, "audio", "ultimo.json"), encoding="utf-8")))
    else:
        asyncio.run(main(sys.argv[1]))
