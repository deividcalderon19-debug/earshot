"""Escribe entregables/guion.txt con el guion, los tiempos reales y lo que se ve en cada escena."""
import json
from pathlib import Path
R = Path(__file__).resolve().parent.parent; G, T = json.loads((R / "guion" / "guion.json").read_text()), json.loads((R / "guion" / "tiempos.json").read_text())
V = {1: "Perfil de la figura de barro, con el punto de apoyo en sombra. Corte a La Iguana vista desde la loma, con la cima del altar en el mismo lugar del cuadro. Vuelve la figura con la altura de toda la maqueta.",
     2: "Mapa del occidente de México, con Jalisco y Nayarit. Relieve real de los valles entre el volcán de Tequila y Teuchitlán. Fotografía del Círculo 2 desde la loma.",
     3: "Fotografía de La Iguana que se convierte en el modelo 3D. La cámara rodea el conjunto y sube hasta la vista cenital. Altar, patio y las diez plataformas, una por una.",
     4: "El encuadre se abre hasta el Juego de Pelota 1. Medida de 115 m, recorrido del borde y tres plataformas compartidas en ámbar. Panorámica real de la cancha y comparación de 115 y 111 m desde un mismo origen.",
     5: "Ascenso a ras de los escalones con pausa en el descanso. Corte didáctico de la cima, huella y silueta hipotética del poste.",
     6: "La maqueta de Nayarit completa con escala de 29 cm. Acercamientos a las dos casas, al personaje que empieza a trepar y a la figura de la punta.",
     7: "El encuadre de apertura. Comparación en dos planos separados, con el mismo eje vertical. Regreso a la figura, la sombra se retira y aparece el punto de apoyo.",
     8: "Campos de cultivo junto al Círculo 2. Recorrido 3D por el patio a 1.60 m, trazo tenue del posible poste, fotografía actual y cierre con el perfil del primer segundo."}
h = lambda s: f"{int(s // 60)}:{s % 60:04.1f}"
L = ["¿HABÍA VOLADORES EN GUACHIMONTONES?", f"CHRONAX · narración: {G['voz']}{'' if T['motor'] == 'azure' else ' (borrador con el lector de Edge, pendiente de Azure Speech)'} · duración: {T['duracion']:.1f} s", ""]
for e, t in zip(G["escenas"], T["escenas"]): L += [f"{e['id']} · {e['titulo']} | {h(t['ini'])}–{h(t['fin'])}", " ".join(f[0] for f in e["frases"]), f"Imagen: {V[e['id']]}", ""]
(R / "entregables" / "guion.txt").write_text("\n".join(L)); print("guion.txt")
