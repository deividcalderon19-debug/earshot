// Orden de los planos: cada vista ocupa un intervalo y se funde con la siguiente.
import type * as THREE from "three";
import { TL, dice, esc } from "../lib/tiempo";
import type { Vista } from "./motor";
import * as s1 from "./vistas/s1";
import * as s2 from "./vistas/s2";
import * as s3 from "./vistas/s3";
import * as s4 from "./vistas/s4";
import * as s5 from "./vistas/s5";
import * as s6 from "./vistas/s6";
import * as s7 from "./vistas/s7";
import * as s8 from "./vistas/s8";
import * as s9 from "./vistas/s9";

export type Contexto = { render: THREE.WebGLRenderer; entorno: THREE.Texture };
export type Plano = { id: string; ini: number; fin: number; crea: (c: Contexto) => Promise<Vista>; /** Duración de la fusión de entrada (s). */ entra: number; destello?: number };
type Def = [id: string, ini: number, crea: Plano["crea"], entra: number, destello?: number];
const defs: Def[] = [
  ["obertura", 0, s1.obertura, 0], ["orquestaBreve", dice("s1", "sinfónica") - 0.12, s4.orquestaBreve, 0.3], ["progresivo", dice("s1", "el") - 0.08, s1.progresivo, 0.3], ["electronica", dice("s1", "la", 3) - 0.05, s1.electronica, 0.26], ["metalBreve", dice("s1", "hasta") + 0.05, s1.metalBreve, 0.26],
  ["mapaRegiones", esc("s2").ini, s2.mapaRegiones, 0.7, 0.6], ["imagenes", dice("s2", "instrumentos") - 0.1, s2.imagenes, 0.6], ["rueda", dice("s2", "Entre") - 0.15, s2.rueda, 0.6],
  ["excavacion", esc("s3").ini, s3.excavacion, 0.7, 0.6], ["escaneo", dice("s3", "permiten") - 0.1, s3.escaneo, 0.5], ["replica", dice("s3", "posibles"), s3.replica, 0.5], ["melodia", dice("s3", "desconocemos") - 0.1, s3.melodia, 0.6],
  ["compositores", esc("s4").ini, s4.compositores, 0.7, 0.6], ["plastica", dice("s4", "representaciones") - 0.05, s4.plastica, 0.5], ["obras", dice("s4", "Obras") - 0.25, s4.obras, 0.6], ["bellasArtes", dice("s4", "México") - 0.1, s4.bellasArtes, 0.6],
  ["mapaUruapan", esc("s5").ini, s5.mapaUruapan, 0.7, 0.6], ["reyes", dice("s5", "Jorge") - 0.12, s5.reyes, 0.5], ["estudio", dice("s5", "instrumentos") - 0.1, s5.estudio, 0.6], ["piedraSonora", dice("s5", "Su") - 0.25, s5.piedraSonora, 0.6], ["experiencia", dice("s5", "crear") - 0.05, s5.experiencia, 0.6],
  ["taller", esc("s6").ini, s6.taller, 0.7, 0.6], ["vitrinaEscena", dice("s6", "integrándolos") - 0.1, s6.vitrinaEscena, 0.6],
  ["escenaMetal", esc("s7").ini, s7.escenaMetal, 0.6, 0.6], ["cemican", dice("s7", "Agrupaciones") - 0.15, s7.cemican, 0.5], ["libro", dice("s7", "Este") - 0.2, s7.libroCastillo, 0.6], ["antiguos", dice("s7", "imaginarios") - 0.15, s7.antiguos, 0.4, 0.7],
  ["plazaOndas", esc("s8").ini, s8.plazaOndas, 0.8, 0.6], ["mapaSitios", dice("s8", "Investigaciones") - 0.15, s8.mapaSitios, 0.6], ["castillo", dice("s8", "permiten") + 0.22, s8.castillo, 0.5], ["palenque", dice("s8", "plazas") + 0.1, s8.palenque, 0.5], ["monteAlban", dice("s8", "abriendo") - 0.2, s8.monteAlban, 0.6],
  ["artes", esc("s9").ini, s9.artes, 0.7, 0.6], ["espiral", dice("s9", "música") - 0.1, s9.espiral, 0.6], ["museo", dice("s9", "Las") - 0.2, s9.museo, 0.6], ["conjunto", dice("s9", "también", 2) - 0.1, s9.conjunto, 0.7, 0.6],
  ["cierre", esc("cierre").ini, s9.fondoCierre, 1],
];
defs.sort((a, b) => a[1] - b[1]);
export const PLANOS: Plano[] = defs.map(([id, ini, crea, entra, destello], i) => ({ id, ini, crea, entra, destello, fin: defs[i + 1]?.[1] ?? TL.duracion + 1 }));
