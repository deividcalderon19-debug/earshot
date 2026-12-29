// Orden de los planos: cada vista ocupa un intervalo y se funde con la siguiente. Los tiempos salen de la narración.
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

export type Contexto = { render: THREE.WebGLRenderer; entorno: THREE.Texture };
export type Plano = { id: string; ini: number; fin: number; crea: (c: Contexto) => Promise<Vista>; /** Duración de la fusión de entrada (s). */ entra: number; destello?: number };
type Def = [id: string, ini: number, crea: Plano["crea"], entra: number, destello?: number];
const defs: Def[] = [
  ["estadioNoche", 0, s1.estadioNoche, 0], ["historicas", dice("s1", "Desde") - 0.2, s1.historicas, 0.5, 0.5], ["celebran", dice("s1", "hasta") - 0.15, s1.celebran, 0.5, 0.5], ["solCamiseta", dice("s1", "el", 2) - 0.15, s1.solCamiseta, 0.6, 0.6],
  ["figurillas", esc("s2").ini, s2.figurillas, 0.6, 0.6], ["canchas", dice("s2", "las") - 0.15, s2.canchas, 0.5, 0.4], ["reconstruccion", dice("s2", "del") - 0.15, s2.reconstruccion, 0.6, 0.6], ["relieve", dice("s2", "representan") - 0.1, s2.relieve, 0.5, 0.4], ["ulama", dice("s2", "tradición") - 0.1, s2.ulama, 0.5, 0.4],
  ["foto98", esc("s3").ini, s3.foto98, 0.6, 0.6], ["jersey98", dice("s3", "es") - 0.15, s3.jersey98, 0.5, 0.5], ["comparacion", dice("s3", "inspirado") - 0.15, s3.comparacion, 0.5, 0.5], ["qatar", dice("s3", "los", 2) - 0.15, s3.qatar, 0.5, 0.5], ["quetzalcoatl", dice("s3", "entre") - 0.15, s3.quetzalcoatl, 0.5, 0.4], ["calle26", dice("s3", "Para") - 0.15, s3.calle26, 0.5, 0.5], ["sol26", dice("s3", "la", 4) - 0.15, s3.sol26, 0.6, 0.6],
  ["mosaico", esc("s4").ini, s4.mosaico, 0.6, 0.6], ["xolos", dice("s4", "Los", 2) - 0.15, s4.xolos, 0.5, 0.5], ["inframundo", dice("s4", "elementos") - 0.1, s4.inframundo, 0.5, 0.5], ["pumas", dice("s4", "Pumas") - 0.1, s4.pumas, 0.5, 0.5], ["america", dice("s4", "el") - 0.1, s4.america, 0.5, 0.5], ["alebrijes", dice("s4", "mientras") - 0.1, s4.alebrijes, 0.5, 0.5],
  ["obra", esc("s5").ini, s5.obra, 0.7, 0.6], ["azteca86", dice("s5", "evoca") - 0.1, s5.azteca86, 0.5, 0.5], ["cuAire", dice("s5", "mientras") - 0.1, s5.cuAire, 0.5, 0.5], ["mural", dice("s5", "de") - 0.15, s5.mural, 0.4, 0.3], ["serpiente", dice("s5", "la", 2) - 0.1, s5.serpiente, 0.5, 0.4], ["maiz", dice("s5", "y") - 0.1, s5.maiz, 0.5, 0.4],
  ["pelotas", esc("s6").ini, s6.pelotas, 0.6, 0.6], ["azteca", dice("s6", "El") - 0.1, s6.azteca, 0.5, 0.5], ["greca", dice("s6", "presentó") - 0.1, s6.greca, 0.5, 0.4], ["loxus", dice("s6", "mientras") - 0.1, s6.loxus, 0.5, 0.5], ["aros", dice("s6", "imágenes") - 0.1, s6.aros, 0.5, 0.5],
  ["aficion", esc("s7").ini, s7.aficion, 0.6, 0.6], ["escudos", dice("s7", "cómo") - 0.1, s7.escudos, 0.5, 0.5], ["comercio", dice("s7", "también") - 0.1, s7.comercio, 0.5, 0.5], ["predominio", dice("s7", "Sin") - 0.1, s7.predominio, 0.6, 0.5], ["diversidad", dice("s7", "la") - 0.1, s7.diversidad, 0.6, 0.6],
  ["solBalon", esc("s8").ini, s8.solBalon, 0.7, 0.6], ["tribuna", dice("s8", "para") - 0.1, s8.tribuna, 0.5, 0.5], ["panorama", dice("s8", "Y") - 0.1, s8.panorama, 0.6, 0.6], ["estadioFinal", dice("s8", "una") - 0.1, s8.estadioFinal, 0.8, 0.7], ["fondo", esc("cierre").ini, s8.fondo, 0.8, 0.4],
];
defs.sort((a, b) => a[1] - b[1]);
export const PLANOS: Plano[] = defs.map(([id, ini, crea, entra, destello], i) => ({ id, ini, crea, entra, destello, fin: defs[i + 1]?.[1] ?? TL.duracion + 1 }));
