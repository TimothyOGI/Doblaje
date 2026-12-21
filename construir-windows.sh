#!/usr/bin/env bash
# Arma el instalador de Windows (x64) desde Linux, sin wine:
#   0) baja ffmpeg.exe a vendor/ffmpeg si falta
#   1) electron-builder deja la app en dist/win-unpacked
#   2) makensis la empaqueta con installer.nsi  ->  dist/Instalar-Estudio-de-doblaje.exe
set -euo pipefail
cd "$(dirname "$0")"
[ -d node_modules ] || npm install
rm -rf dist
# ffmpeg para Windows (une el doblaje con el video). No va en git: pesa 80 MB. Es la compilación GPL de ffmpeg-static.
if [ ! -f vendor/ffmpeg/ffmpeg.exe ]; then
  mkdir -p vendor/ffmpeg
  curl -sSL --fail -o vendor/ffmpeg/ffmpeg.exe.gz https://github.com/eugeneware/ffmpeg-static/releases/download/b6.0/ffmpeg-win32-x64.gz
  gunzip -f vendor/ffmpeg/ffmpeg.exe.gz
fi
npx electron-builder --win dir --x64
# solo se dejan los idiomas que se usan (ahorra ~40 MB)
find dist/win-unpacked/locales -name '*.pak' ! -name 'es.pak' ! -name 'es-419.pak' ! -name 'en-US.pak' -delete
CACHE="$HOME/.cache/electron-builder/nsis/nsis-3.0.4.1"
if command -v makensis >/dev/null; then makensis -V2 installer.nsi
elif [ -x "$CACHE/linux/makensis" ]; then NSISDIR="$CACHE" "$CACHE/linux/makensis" -V2 installer.nsi
else echo "Falta makensis: apt-get install -y nsis" >&2; exit 1; fi
ls -la dist/*.exe
