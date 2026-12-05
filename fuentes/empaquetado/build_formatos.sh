#!/bin/sh
# Vórtice Cero · disco (ATR) y cartucho (CAR) a partir de build/vortice_cero.xex (antes: ./build.sh)
set -e
cd "$(dirname "$0")"
CC65=${CC65:-$(dirname "$(command -v ca65 || echo /usr/local/bin/ca65)")}   # carpeta bin de cc65 (o define CC65)
$CC65/ca65 -o ../build/boot_atr.o boot_atr.s
$CC65/ld65 -t none -o ../build/boot_atr.bin ../build/boot_atr.o
python3 mkatr.py ../build/boot_atr.bin ../build/vortice_cero.xex ../build/vortice_cero.atr
python3 mkcar.py $CC65 ../build/vortice_cero.xex ../build/vortice_cero.car
