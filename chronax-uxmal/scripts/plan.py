"""Plan de montaje: qué se ve en cada momento. Tiempos en segundos sobre el reel terminado."""
FPS = 30; FIN = 105.0; N = int(round(FIN * FPS))
# toma 3D: (nombre de carpeta en render/, inicio, velocidad, cuadros a 30 fps, fundido de entrada)
TOMAS = dict(
    gota=dict(ini=3.05, vel=1.0, n=110, fund=.30),
    mapa_a=dict(ini=6.50, vel=1.28, n=96, fund=.35),
    mapa_b=dict(ini=8.80, vel=1.0, n=126, fund=.40),
    chultun_a=dict(ini=19.10, vel=1.0, n=350, fund=.45),
    chultun_b=dict(ini=30.45, vel=1.0, n=208, fund=.30),
    chultun_c=dict(ini=37.10, vel=1.0, n=168, fund=.28),
    adivino_a=dict(ini=60.30, vel=1.0, n=108, fund=.45),
    adivino_b=dict(ini=63.72, vel=1.25, n=150, fund=.28),
    monjas_a=dict(ini=67.40, vel=1.0, n=210, fund=.45),
    monjas_b=dict(ini=77.50, vel=1.0, n=210, fund=.40),
    chultun_f=dict(ini=97.45, vel=1.0, n=110, fund=.45),
)
# foto: (clave, inicio, fin, fundido, encuadre inicial, encuadre final); encuadre = (cx, cy, alto, paralaje_x, paralaje_y)
FOTOS = [
    ("mascaron_torre", 0.0, 3.40, 0, (.47, .50, .98, -.020, -.010), (.445, .44, .66, .022, .012)),
    ("panoramica", 12.70, 16.55, .45, (.64, .5, .98, -.020, 0), (.80, .5, .88, .024, 0)),
    ("adivino_selva", 16.25, 19.60, .35, (.40, .62, .80, -.030, .012), (.47, .44, .92, .030, -.010)),
    ("aguada_agua", 42.30, 45.65, .50, (.42, .74, .46, -.028, .0), (.36, .60, .66, .028, 0)),
    ("aguada_seca", 45.35, 48.75, .35, (.40, .5, .98, -.022, 0), (.54, .5, .86, .022, 0)),
    ("aguada_agua", 48.45, 52.15, .35, (.30, .5, .98, -.030, 0), (.56, .5, .94, .030, 0)),
    ("adivino_este", 51.85, 54.80, .35, (.5, .74, .50, 0, .030), (.5, .36, .66, 0, -.030)),
    ("adivino_monjas", 54.50, 57.75, .35, (.60, .5, .98, -.018, 0), (.82, .56, .84, .018, 0)),
    ("monjas_norte", 57.45, 60.75, .35, (.30, .5, .98, -.018, 0), (.50, .46, .84, .018, 0)),
    ("monjas_oeste", 74.15, 77.90, .35, (.36, .5, .98, -.012, 0), (.52, .5, .92, .012, 0)),
    ("monjas_detalle", 84.15, 87.05, .35, (.5, .62, .58, 0, .016), (.5, .36, .66, 0, -.016)),
    ("gobernador", 86.75, 90.35, .35, (.30, .5, .98, -.022, 0), (.72, .48, .90, .022, 0)),
    ("mascaron_esquina", 90.00, 94.85, .40, (.60, .50, .98, -.014, -.01), (.52, .56, .62, .020, .012)),
    ("mascaron_oeste", 94.50, 97.90, .35, (.33, .52, .88, -.016, .006), (.66, .50, .84, .016, -.006)),
    ("gran_piramide", 100.75, 105.0, .60, (.46, .5, .98, -.024, 0), (.54, .5, .92, .024, 0)),
]
# fotografía en recuadro sobre una toma 3D: (clave, inicio, fin, centro del recorte, alto del recorte, posición en pantalla, tamaño)
TARJETAS = [("xkipche", 20.15, 23.05, (.455, .44), .62, (588, 330), (430, 322))]
