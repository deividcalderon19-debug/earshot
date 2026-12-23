// Orden de los planos: cada vista ocupa un intervalo y se funde con la siguiente.
import type * as THREE from "three";
import { dice, esc } from "../lib/tiempo";
import type { Vista } from "./motor";
import * as mapas from "./vistas/mapas";
import { obertura } from "./vistas/s1";
import * as s2 from "./vistas/s2";
import { dosPoderes } from "./vistas/s4";
import * as s5 from "./vistas/s5";
import * as s6 from "./vistas/s6";
import * as s7 from "./vistas/s7";
import * as s8 from "./vistas/s8";
import * as s3 from "./vistas/s3";

export type Contexto = { render: THREE.WebGLRenderer; entorno: THREE.Texture };
export type Plano = { id: string; ini: number; fin: number; crea: (c: Contexto) => Promise<Vista>; /** Duración de la fusión de entrada (s). */ entra: number; destello?: number };
type Def = [id: string, ini: number, crea: Plano["crea"], entra: number, destello?: number];
const defs: Def[] = [
  ["obertura", 0, obertura, 0],
  ["figurillas", esc("s2").ini, s2.figurillas, 0.9, 0.6],
  ["mapaOlmeca", dice("s2", "Posteriormente") - 0.15, mapas.mapaOlmeca, 0.6],
  ["cabeza", dice("s2", "esculturas") - 0.2, s2.cabeza, 0.6],
  ["mapaClasico", esc("s3").ini, mapas.mapaClasico, 0.8, 0.6],
  ["galeria", dice("s3", "desarrollaron") - 0.15, s3.galeria, 0.6],
  ["relieve", dice("s3", "Sus") - 0.1, s3.relieve, 0.5],
  ["mural", dice("s3", "la", 2) - 0.15, s3.mural, 0.4],
  ["perfiles", dice("s3", "arquitectura") + 0.1, s3.perfiles, 0.5],
  ["mapaVinculos", dice("s3", "aunque") - 0.1, mapas.mapaVinculos, 0.6],
  ["dosPoderes", esc("s4").ini, dosPoderes, 0.8, 0.6],
  ["mapaEpiclasico", esc("s5").ini, mapas.mapaEpiclasico, 0.8, 0.6],
  ["cacaxtla", dice("s5", "Cacaxtla") - 0.15, s5.cacaxtla, 0.5],
  ["xochicalco", dice("s5", "Xochicalco") + 0.15, s5.xochicalco, 0.5],
  ["chacmool", dice("s5", "combinaron") + 0.1, s5.chacmool, 0.6],
  ["atlantes", dice("s5", "reflejando") - 0.1, s5.atlantes, 0.7],
  ["codice", esc("s6").ini, s6.codice, 0.8, 0.6],
  ["objetos", dice("s6", "cerámica") - 0.1, s6.objetos, 0.6],
  ["tenochtitlan", esc("s7").ini, s7.tenochtitlan, 0.8, 0.6],
  ["coatlicue", dice("s7", "un") - 0.2, s7.coatlicue, 0.6],
  ["piedraSol", dice("s7", "en") + 0.05, s7.piedraSol, 0.5],
  ["piedraTizoc", dice("s7", "y", 2) - 0.05, s7.piedraTizoc, 0.5],
  ["galeriaFinal", esc("s8").ini, s8.galeriaFinal, 0.8, 0.6],
  ["cierre", esc("cierre").ini, s8.fondoCierre, 1],
  ["mapaRedes", dice("s6", "cuyos") - 0.2, mapas.mapaRedes, 0.7],
];
defs.sort((a, b) => a[1] - b[1]);
export const PLANOS: Plano[] = defs.map(([id, ini, crea, entra, destello], i) => ({ id, ini, crea, entra, destello, fin: defs[i + 1]?.[1] ?? 104.4 }));
