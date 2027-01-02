#!/usr/bin/env bash
# Tomas 3D. Los cuadros que ya existen se respetan, así que se puede interrumpir y volver a lanzar.
# En las tomas lentas se calcula uno de cada dos o cuatro cuadros; los demás salen por flujo óptico en scripts/interpola.py.
set -euo pipefail
cd "$(dirname "$0")/.."; PY=${PY:-python}
$PY blender/mapa.py --toma a --cuadros 0:90:2 --escala 75 --muestras 12
$PY blender/mapa.py --toma b --cuadros 0:120:2 --escala 75 --muestras 12
$PY blender/tomas.py --toma planta --muestras 16
$PY blender/tomas.py --toma grua --cuadros 0:216:2 --escala 75 --muestras 10
$PY blender/tomas.py --toma corte --cuadros 0:40:2 --escala 75 --muestras 12
$PY blender/tomas.py --toma corte --cuadros 40:201:4 --escala 75 --muestras 12
$PY blender/tomas.py --toma ascenso --cuadros 0:216:2 --escala 75 --muestras 8
$PY blender/tomas.py --toma patio --cuadros 0:120:2 --escala 75 --muestras 8
$PY blender/tomas.py --toma ascenso --cuadros 31:93:2 --escala 75 --muestras 8      # tramo rápido, completo
$PY blender/tomas.py --toma ascenso --cuadros 127:157:2 --escala 75 --muestras 8
