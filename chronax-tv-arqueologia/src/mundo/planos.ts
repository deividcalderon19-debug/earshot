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
  ["apertura", 0, s1.apertura, 0],
  ["camara64", esc("s2").ini, s2.camara64, 0.7, 0.6], ["origen", dice("s2", "acontecimientos") - 0.1, s2.origen, 0.5], ["maniobra", dice("s2", "traslado") - 0.2, s2.maniobra, 0.6, 0.5], ["recorrido", dice("s2", "desde") - 0.1, s2.recorrido, 0.6], ["llegada", dice("s2", "acontecimiento") - 0.25, s2.llegada, 0.6, 0.5], ["enPantalla", dice("s2", "protagonista") - 0.1, s2.enPantalla, 0.5],
  ["calle78", esc("s3").ini, s3.calle78, 0.7, 0.6], ["corte", dice("s3", "encontraron") - 0.15, s3.corte, 0.6], ["archivo78", dice("s3", "Ciudad") - 0.1, s3.archivo78, 0.5], ["cobertura", dice("s3", "La", 4) - 0.15, s3.cobertura, 0.5], ["hipotesis", dice("s3", "siguiera") - 0.1, s3.hipotesis, 0.6, 0.5], ["matos", dice("s3", "dirigido") - 0.1, s3.matos, 0.5],
  ["relevo", esc("s4").ini, s4.relevo, 0.7, 0.6], ["telenovela", dice("s4", "En") - 0.15, s4.telenovela, 0.5], ["ficcion", dice("s4", "una") - 0.15, s4.ficcion, 0.6, 0.5], ["contraste", dice("s4", "La", 5) - 0.2, s4.contraste, 0.5], ["contexto", dice("s4", "y", 2) - 0.1, s4.contexto, 0.5],
  ["galeria", esc("s5").ini, s5.galeria, 0.7, 0.6], ["mapaSitios", dice("s5", "series") - 0.1, s5.mapaSitios, 0.6, 0.5], ["sitios", dice("s5", "arqueológicas") - 0.15, s5.sitios, 0.5], ["cosmovision", dice("s5", "cosmovisiones") - 0.15, s5.cosmovision, 0.5], ["conservacion", dice("s5", "conservación") - 0.15, s5.conservacion, 0.5],
  ["estudio", esc("s6").ini, s6.estudio, 0.6, 0.5], ["credito", dice("s6", "arqueólogo") - 0.15, s6.credito, 0.5], ["reporteros", dice("s6", "En", 2) - 0.15, s6.reporteros, 0.5], ["mercado", dice("s6", "preguntas") - 0.1, s6.mercado, 0.6, 0.5], ["vivienda", dice("s6", "proyecto") - 0.15, s6.vivienda, 0.5], ["tumba", dice("s6", "divulgarse") - 0.15, s6.tumba, 0.5], ["visita", dice("s6", "entretenimiento") - 0.1, s6.visita, 0.5], ["nina", dice("s6", "nuevas") - 0.55, s6.nina, 0.6],
  ["constelacion", esc("s7").ini, s7.constelacion, 0.7, 0.6], ["encuadre", dice("s7", "También") - 0.15, s7.encuadre, 0.5], ["flujo", dice("s7", "contribuyendo") - 0.15, s7.flujo, 0.5], ["presente", dice("s7", "ocasiones") - 0.45, s7.presente, 0.5], ["trabajo", dice("s7", "trabajo") - 0.3, s7.trabajo, 0.5],
  ["metamorfosis", esc("s8").ini, s8.metamorfosis, 0.7, 0.6], ["ciudades", dice("s8", "Porque") - 0.15, s8.ciudades, 0.6, 0.5], ["pregunta", esc("s9").ini, s8.pregunta, 0.7], ["fondo", esc("cierre").ini, s8.fondo, 0.5],
];
defs.sort((a, b) => a[1] - b[1]);
export const PLANOS: Plano[] = defs.map(([id, ini, crea, entra, destello], i) => ({ id, ini, crea, entra, destello, fin: defs[i + 1]?.[1] ?? TL.duracion + 1 }));
