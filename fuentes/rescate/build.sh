#!/bin/sh
# Ensambla Vórtice Cero. CC65 = carpeta bin de cc65 (ca65, ld65).
set -e
cd "$(dirname "$0")"
CC65=${CC65:-$(dirname "$(command -v ca65 || echo /usr/local/bin/ca65)")}   # carpeta bin de cc65 (o define CC65)
mkdir -p obj out
$CC65/ca65 $CAFLAGS -o obj/vcero.o src/vcero.s
$CC65/ld65 -C src/vcero.cfg -o obj/vcero -Ln obj/vcero.lbl obj/vcero.o
python3 juntar_xex.py src/vcero.cfg obj/vcero out/VORTICE_CERO.xex
echo "out/VORTICE_CERO.xex"
