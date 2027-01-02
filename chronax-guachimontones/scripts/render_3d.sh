#!/usr/bin/env bash
# Tomas 3D. Los cuadros que ya existen se respetan, así que se puede interrumpir y volver a lanzar.
set -euo pipefail
cd "$(dirname "$0")/.."; PY=${PY:-python}
$PY blender/mapa.py --toma a --cuadros 0:90:2 --escala 75 --muestras 12
$PY blender/mapa.py --toma b --cuadros 0:120:2 --escala 75 --muestras 12
$PY blender/tomas.py --toma planta --muestras 16
$PY blender/tomas.py --toma grua --escala 75 --muestras 10
$PY blender/tomas.py --toma ascenso --escala 75 --muestras 8
$PY blender/tomas.py --toma corte --cuadros 0:201:2 --escala 75 --muestras 14
$PY blender/tomas.py --toma patio --cuadros 0:120:2 --escala 75 --muestras 8
