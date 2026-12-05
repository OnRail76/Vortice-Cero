# VÓRTICE CERO · CORAZÓN DE HIERRO

![Carátula oficial](VORTICE_CERO_CARATULA_HD.png)

**Atari 8 bits (XL/XE, 64 KB) · V1.0 · © 2026 Tony C. Ware**

1986. El futuro. La computadora JANUS, que controla la Iniciativa de Defensa Estratégica, ha enloquecido. Todo queda en manos del interceptor VÓRTICE CERO y su arma secreta: el VECTOR LÁSER.

Matamarcianos vertical de cinco fases, con SUPERTANQUE y RODAS II, desarrollado en ensamblador 6502.

## Distribución

- XEX: ejecutable.
- ATR: disco autoarrancable.
- CAR: cartucho AtariMax 1 Mbit, tipo 41.
- Atlas, memoria técnica e instrucciones, carátula HD y muestra musical.
- Fuentes completas y banco de trabajo Atari 8 bits.

[Releases](https://github.com/OnRail76/Vortice-Cero/releases)

[Atlas, memoria e instrucciones (PDF)](VORTICE_CERO_V1.0_atlas_memoria_instrucciones.pdf)

## Controles

Joystick en puerto 1. Botón de disparo para iniciar y disparar. Diseñado para NTSC; compatible con PAL a menor velocidad.

## Construcción

Requiere cc65 y Python 3 con Pillow; ReportLab para la documentación.

```sh
cd fuentes
./build.sh
./empaquetado/build_formatos.sh
```

## Licencia y créditos

Código bajo la licencia MIT del repositorio. Carátula, gráficos, música y documentación: © 2026 Tony C. Ware; no se concede una licencia adicional para estos materiales.
