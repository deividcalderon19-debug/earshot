"""Genera la narración con Microsoft Azure Speech (es-MX-DaliaNeural), con la misma salida que tools/tts.py.

Necesita una clave de Azure Speech en las variables AZURE_SPEECH_KEY y AZURE_SPEECH_REGION, y el paquete
azure-cognitiveservices-speech. No se ha ejecutado contra el servicio: durante la producción no había clave.
Uso: AZURE_SPEECH_KEY=… AZURE_SPEECH_REGION=eastus python tools/tts_azure.py [rate] [pitch]
Salida: audio-src/narracion/<id>.mp3 y <id>.words.json. Después hay que ejecutar tools/linea_tiempo.py y tools/mezcla.py.
"""
import json
import os
import sys
from pathlib import Path
from xml.sax.saxutils import escape

import azure.cognitiveservices.speech as sdk

RAIZ = Path(__file__).resolve().parent.parent
VOZ = 'es-MX-DaliaNeural'


def main():
    rate = sys.argv[1] if len(sys.argv) > 1 else '+3%'
    pitch = sys.argv[2] if len(sys.argv) > 2 else '-2Hz'
    conf = sdk.SpeechConfig(subscription=os.environ['AZURE_SPEECH_KEY'], region=os.environ['AZURE_SPEECH_REGION'])
    conf.set_speech_synthesis_output_format(sdk.SpeechSynthesisOutputFormat.Audio48Khz192KBitRateMonoMp3)
    for it in json.loads((RAIZ / 'tools/narracion.json').read_text()):
        palabras = []

        def anota(e):
            if e.boundary_type == sdk.SpeechSynthesisBoundaryType.Word:
                palabras.append({'t': round(e.audio_offset / 1e7, 3), 'd': round(e.duration.total_seconds(), 3), 'w': e.text})

        s = sdk.SpeechSynthesizer(speech_config=conf, audio_config=None)
        s.synthesis_word_boundary.connect(anota)
        texto = escape(it.get('tts', it['texto']))
        r = s.speak_ssml_async(
            '<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="es-MX">'
            f'<voice name="{VOZ}"><prosody rate="{it.get("rate", rate)}" pitch="{pitch}">{texto}</prosody></voice></speak>'
        ).get()
        if r.reason != sdk.ResultReason.SynthesizingAudioCompleted:
            raise SystemExit(f'{it["id"]}: {r.reason} {getattr(r.cancellation_details, "error_details", "")}')
        d = RAIZ / 'audio-src/narracion'
        (d / f'{it["id"]}.mp3').write_bytes(r.audio_data)
        (d / f'{it["id"]}.words.json').write_text(json.dumps(palabras, ensure_ascii=False, indent=0))
        print(f'{it["id"]}: {len(palabras)} palabras')


if __name__ == '__main__':
    main()
