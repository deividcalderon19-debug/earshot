#!/usr/bin/env bash
# Efectos y ambientes del reel, renderizados con earshot (diseños aprendidos de grabaciones de dominio público).
# Las semillas fijan cada toma; el nivel se normaliza al pedirla y mix_audio.py aplica la ganancia final.
set -euo pipefail
cd "$(dirname "$0")/../public/audio/sfx"
earshot make --sound wind/open    --dur 24 --seed 3 --lufs -30 -o amb_wind.wav
earshot make --sound waves/rocks  --dur 14 --seed 5 --lufs -32 -o amb_waves.wav
earshot make --sound forest/morning --dur 16 --seed 2 --lufs -34 -o amb_forest.wav
earshot make --sound wind/trees   --dur 16 --seed 3 --lufs -34 -o amb_trees.wav
earshot make --sound whoosh/airy  --seed 4 --lufs -26 -o whoosh_airy.wav
earshot make --sound whoosh/low   --seed 1 --lufs -26 -o whoosh_low.wav
earshot make --sound swell/air    --seed 6 --lufs -28 -o swell_air.wav
earshot make --sound hands/rub    --seed 8 --lufs -30 -o brush_dry.wav
earshot make --sound page/turn    --seed 9 --lufs -30 -o page.wav
