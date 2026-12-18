# Estudio de doblaje

App de Windows para grabar voces reales sobre una pista: escuchas la escena, apagas tu personaje y
grabas tus líneas siguiendo el guion tipo karaoke. Las tomas se numeran y se guardan solas, y puedes
cambiar entre ellas para oír cuál queda más natural con el resto del diálogo.

- **Reproducir y grabar** (`R`): suena en los audífonos y abre el micrófono en tus líneas.
- **Reproducir para revisar** (`Espacio`): suena en los altavoces con las tomas elegidas.
- `Enter` graba otra toma de la línea marcada · `1`–`9` oye esa toma en contexto · `0` vuelve a la pista.
- **Exportar** crea el video con el doblaje ya puesto (MP4), y la pista de voces sola y con música (WAV).

Cada proyecto es una carpeta (un "paquete") con `proyecto.json`, el audio y el video o las ilustraciones.
La app abre cualquier paquete con "Abrir otro proyecto"; el de la cantata viene incluido.

El formato del paquete y cómo armar uno nuevo están en [CLAUDE.md](CLAUDE.md).

## Desarrollo

```
npm install
npm start            # abre la app
npm run prueba       # prueba de humo (Linux con xvfb)
npm run windows      # instalador en dist/
```
