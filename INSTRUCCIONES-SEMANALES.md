# Instrucciones semanales · Pulso Kener

La edición semanal la arma la tarea programada de los lunes (edición flipbook en `index.html`, copia en `ediciones/pulso-kener-edNN.html`, audio «Escúchalo» incrustado). Además, cada semana se produce el audio corto **«Noticias rápidas»** para quien solo quiere escucharlo.

## Audio «Noticias rápidas» (cada semana)

1. **Guion.** Con la edición ya verificada, escribe `_audio/guion-ed-NN.json` (mismo formato que `_audio/guion-ed-06.json`):
   - 550 a 650 palabras (unos 4 minutos). Dos voces: conductora `C` (es-MX-DaliaNeural) da la noticia en una o dos frases; analista `A` (es-MX-JorgeNeural) da la «Lectura Kener» en una o dos frases.
   - Bloques: Apertura · Lo que tienes que saber · Compras de gobierno · Kener en compras públicas · Regulatorio · Sistema público de salud · Cámaras y competidores · Mundo · (Anexo mensual, cuando lo haya) · Agenda · Cierre.
   - Solo cifras que estén en la edición. Escrito para el oído: «Pulso Kener», el dominio como «pulso punto kener punto com punto eme equis», números y fechas en palabras, siglas que la voz lea bien (Cofepris, Canifarma, Amelaf, Imss Bienestar, «el Seguro Social», «la agencia de medicamentos de Estados Unidos»). Sin números de licitación ni URLs.
   - El cierre anuncia la fecha de la siguiente edición.
   - Solo puestos, nunca nombres de personas de Kener.
2. **Commit.** Incluye el guion en el mismo commit de la edición, a `main`.
3. **Generación.** El workflow `.github/workflows/audio.yml` genera en GitHub Actions `audio/pulsokener-ed-NN.mp3`, `audio/ultimo.json` y `escucha/index.html`, y hace su propio commit («Audio: noticias rápidas Ed. NN»). La voz no sale desde la nube de Claude; por eso se genera ahí. Si la voz falla, queda un aviso y el audio anterior.
4. **Revisión.** Espera ese commit (`git pull`), revisa que el MP3 dure entre 3:30 y 5:00 y que `escucha/index.html` tenga la edición nueva.
5. **Aviso a Jaime.** Adjunta el MP3 (para reenviarlo por WhatsApp) con la liga `https://pulso.kener.com.mx/escucha/`. Recuérdale copiar al servidor, además de `index.html`, las carpetas `audio/` y `escucha/` (y una sola vez `favicon.ico`, `apple-touch-icon.png`, `og-image.jpg` y `sitemap.xml`).

## Qué va al servidor

| Archivo o carpeta | Cuándo |
|---|---|
| `index.html` | cada semana |
| `audio/` y `escucha/` | cada semana |
| `favicon.ico`, `apple-touch-icon.png`, `og-image.jpg`, `sitemap.xml` | una vez (o si cambian) |
| `_audio/`, `_fuente/`, `.github/`, `ediciones/` | no hace falta |
