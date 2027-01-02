#!/usr/bin/env bash
# Termina el reel con la voz de Azure. Lee AZURE_SPEECH_KEY y AZURE_SPEECH_REGION del entorno; no las guarda.
set -euo pipefail
cd "$(dirname "$0")/.."
: "${AZURE_SPEECH_KEY:?Falta AZURE_SPEECH_KEY}" "${AZURE_SPEECH_REGION:?Falta AZURE_SPEECH_REGION}"
[ -d .venv ] || { python3.13 -m venv .venv && .venv/bin/pip install -q -r requirements.txt; }
PY=.venv/bin/python
mkdir -p audio/pistas audio/voz render
$PY scripts/extrae_tomas.py                    # recupera los cuadros 3D desde tomas3d/
[ -f render/capas/pieza.png ] || $PY scripts/pieza.py
$PY scripts/narracion.py --motor azure
$PY scripts/musica.py; $PY scripts/efectos.py; $PY scripts/mezcla.py
$PY scripts/guion_txt.py
$PY scripts/montaje.py
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,sample_rate -of default=nw=1 entregables/guachimontones_chronax.mp4
