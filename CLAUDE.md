# Estudio de doblaje

App de escritorio (Electron, Windows) para doblar con voces reales una pista ya hecha: se oye la pista,
se apaga un personaje, y la persona graba sus líneas encima viendo el guion tipo karaoke.
El dueño no es programador: habla en español y pide cosas como **"ármame este proyecto para la app"**.

## Qué significa "ármame este proyecto para la app"

Producir un **paquete de proyecto** (una carpeta) a partir del video/audio y guion que entregue o que se
haya construido en la sesión, validarlo, probarlo y entregarlo en un `.zip`. No hay que tocar la app ni
reinstalarla: la app instalada abre cualquier paquete con el botón "Abrir otro proyecto".

Pasos:

1. Reunir el material (ver "Qué se necesita"). Si falta algo que no se puede derivar, preguntar solo eso.
2. Crear `proyectos/<nombre>/` con `proyecto.json`, `audio/`, y `video/` o `img/`.
3. `python3 herramientas/validar_paquete.py proyectos/<nombre>` — cero errores; leer los avisos.
4. `npm install` (una vez) y `xvfb-run -a node pruebas/prueba.js proyectos/<nombre>` — todo en OK.
5. Entregar la carpeta comprimida (`zip -r`). Instrucción para el dueño: descomprimir en Documentos y,
   en la app, "Abrir otro proyecto" → elegir esa carpeta. Las tomas se guardan dentro de la misma carpeta.
6. Si el proyecto debe quedar guardado, hacer commit de `proyectos/<nombre>/` (los videos grandes no:
   GitHub rechaza archivos de más de 100 MB; en ese caso guardar solo `proyecto.json` y decirlo).

## Qué se necesita para un paquete

| Pieza | Obligatoria | Notas |
|---|---|---|
| Guion por líneas, con personaje y tiempos de inicio/fin | sí | Es el "desglose". Ver abajo cómo sacar los tiempos. |
| Pista de **voces sola** (`voz`) | sí | La app apaga al personaje silenciando esta pista durante su línea. |
| Pista de **música y efectos sola** (`musica`) | muy recomendable | Si la música va mezclada dentro de `voz`, se apaga junto con el personaje. |
| Video **sin depender de su audio** (`video`) | opcional | Se reproduce en silencio, sincronizado. MP4 H.264. |
| Ilustraciones con su momento (`cues`) | opcional | Se usan solo si la parte no tiene video. |

**Al construir un video que después se va a doblar, guardar siempre por separado** la pista de voces,
la de música/efectos, y los tiempos por palabra de cada línea (los da el motor de voz al generar el
audio, p. ej. la alineación/timestamps de ElevenLabs). Con eso el paquete sale directo.

Si solo llega un video ya mezclado: extraer el audio con `ffmpeg`, transcribir con tiempos por palabra
(p. ej. la herramienta de transcripción de ElevenLabs si el conector está disponible), asignar personajes
con el guion o preguntando, y usar el audio completo como `voz` (sin `musica`). Avisar al dueño de la
limitación: al apagar un personaje también se apaga la música en esas líneas.

## Formato de `proyecto.json`

```json
{
  "formato": 1,
  "titulo": "Nombre del proyecto",
  "personajes": [ { "id": "PAPA", "nombre": "Papá", "color": "#7fcf9f" } ],
  "partes": [ {
    "titulo": "La caja",
    "voz": "audio/voz_01.mp3",
    "musica": "audio/musica_01.mp3",
    "video": "video/01.mp4",
    "dur": 104.91,
    "lineas": [
      { "id": "1.07", "voz": "PAPA", "t0": 51.646, "t1": 53.979, "nota": "suave",
        "ws": [ ["No", 51.68], ["era", 51.98], ["lo", 52.14] ] }
    ],
    "cues": [ ["img/N1-a.jpg", 0.0], ["img/N1-b.jpg", 15.71] ]
  } ]
}
```

- Las rutas son relativas a la carpeta del paquete y usan `/`.
- `partes`: escenas o capítulos; cada una es una pestaña con su propio audio (y video).
- `lineas[].voz`: id del personaje, solo `A-Z 0-9 -` sin acentos (va en el nombre de archivo de la toma).
- `lineas[].id`: único en todo el proyecto y estable (las tomas se guardan por id). Si se omite se genera
  `parte.número`; **no renumerar** un proyecto que ya tiene tomas grabadas.
- `t0`/`t1`: segundos dentro de la parte; inicio y fin de lo que dice el personaje en la pista.
- `ws`: `[palabra, segundo de inicio]` para el karaoke. Si no hay tiempos por palabra, poner `"texto"` en
  su lugar y la app reparte las palabras parejo entre `t0` y `t1`.
- Opcionales: `personajes` (se deducen de las líneas), `color`, `musica`, `video`, `cues`, `dur`, `nota`.
- Conviene dejar ≥ 0.3 s de aire entre el fin de una línea y el inicio de la siguiente.
- Audio: MP3 o WAV. La app trabaja a 48 kHz.

`proyectos/cantata/` es el ejemplo de referencia (5 partes, 3 personajes, ilustraciones, sin video) y
viene incluido en el instalador.

## Lo que la app escribe dentro del paquete

```
N1 - La caja/1.07_PAPA_T01.wav      una toma: WAV mono 48 kHz 24 bits
N1 - La caja/_descartadas/          tomas descartadas (no se borran)
seleccion.json                      toma elegida por línea, mi personaje, sincronía, volumen
export/N1 - La caja (voces).wav     pista de voces con las tomas elegidas ya puestas
export/N1 - La caja (mezcla con música).wav
export/N1 - La caja.mp4             (botón "Exportar video") el video con el doblaje ya puesto
```

Cada toma empieza 0.5 s antes de `t0` de su línea y dura hasta 1 s después de `t1`.
"Exportar video" une la mezcla con el `video` de la parte sin recomprimir la imagen; si la parte no tiene
video, arma uno de 1920×1080 con las ilustraciones de `cues` en sus tiempos. Lo hace `fs:video` en
`main.js` con el ffmpeg incluido en la app (en desarrollo usa el `ffmpeg` del sistema).

## Código

- `app/index.html` — toda la interfaz y la lógica (un solo archivo, sin dependencias ni compilación).
  Funciona también abierto directo en Chrome/Edge; dentro de Electron usa `window.nativeFS`.
- `main.js`, `preload.js` — ventana de Electron y acceso a disco (`fs:*`). `--proyecto=RUTA` abre un paquete.
- `installer.nsi`, `construir-windows.sh` — instalador de Windows desde Linux, sin wine (`npm run windows`,
  queda en `dist/Instalar-Estudio-de-doblaje.exe`, ~115 MB; baja `ffmpeg.exe` a `vendor/`, que no va en git; no está firmado: Windows muestra SmartScreen).
- `pruebas/prueba.js` — prueba de humo con micrófono simulado (`npm run prueba`). Correrla tras cualquier cambio.
- `herramientas/validar_paquete.py` — revisa un paquete.

Idea central del grabador: en "reproducir y grabar" el micrófono graba **toda** la pasada sin cortes y al
detener se recorta una toma por línea usando el reloj del AudioContext, compensando la latencia de salida
y entrada. Por eso el micrófono nunca "abre tarde". El ajuste "Sincronía" desplaza todas las tomas al
reproducir y exportar.

Toda la interfaz, los nombres de archivo y los mensajes van en español.
