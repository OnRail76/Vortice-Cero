#!/bin/sh
# Vórtice Cero · genera datos, ensambla, enlaza y empaqueta
set -e
cd "$(dirname "$0")"
CC65=${CC65:-$(dirname "$(command -v ca65 || echo /usr/local/bin/ca65)")}   # carpeta bin de cc65 (o define CC65)
python3 tools/gen.py
python3 tools/musica.py > /dev/null
mkdir -p build
$CC65/ca65 -g $CAFLAGS -I src -o build/game.o -l build/game.lst src/game.s
$CC65/ld65 -C src/vcero.cfg -m build/game.map -Ln build/game.lbl -o build/game build/game.o
python3 tools/mkxex.py build/game build/game.lbl build/vortice_cero.xex
