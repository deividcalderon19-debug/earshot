#!/bin/bash
# Renderiza todos los planos 3D. Los de cámara lenta se calculan a 15 cuadros por segundo y scripts/interpola.py los lleva a 30.
# Los cuadros ya existentes en render/ se conservan, de modo que se puede interrumpir y reanudar.
cd "$(dirname "$0")/.."; PY=${PY:-python3}
toma() { $PY blender/$1.py --toma $2 --cuadros 0:$3:$4 --muestras $5 --escala $6; $PY blender/$1.py --toma $2 --cuadros $(($3-1)) --muestras $5 --escala $6; }
toma mapa a 96 2 8 100;  toma mapa b 126 2 8 100
$PY blender/gota.py --escala 67 --muestras 12
toma chultun a 350 2 8 70; toma chultun b 208 2 8 70; toma chultun c 168 2 8 70; toma chultun f 110 2 8 70
toma adivino a 108 2 10 100; toma adivino b 150 2 8 75
toma monjas b 210 2 8 75; toma monjas a 210 2 8 75
# Tramos con movimiento rápido: el flujo óptico deforma la imagen, así que se calculan también los cuadros impares.
densa() { $PY blender/$1.py --toma $2 --cuadros $3 --muestras $4 --escala $5; }
densa adivino a 39:62:2 10 100; densa monjas a 117:160:2 8 75; densa mapa a 19:64:2 8 100; densa mapa b 59:94:2 8 100
densa chultun a 161:190:2 8 70; densa chultun f 9:22:2 8 70; densa chultun c 143:166:2 8 70
densa monjas b 15:34:2 8 75; densa monjas b 63:72:2 8 75; densa monjas b 101:124:2 8 75; densa monjas b 139:158:2 8 75
