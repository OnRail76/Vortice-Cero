#!/bin/sh
# compila la versión de prueba (entrada por $0600) y luego la normal
cd "$(dirname "$0")/.."
CAFLAGS="-D PRUEBA" ./build.sh >/dev/null && cp build/vortice_cero.xex build/vc_prueba.xex && cp build/game.lbl build/prueba.lbl && ./build.sh | tail -2
