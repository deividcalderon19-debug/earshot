// Acceso a la línea de tiempo generada por tools/build_timeline.py (duraciones medidas sobre la voz real).
import { createContext, useContext } from "react";
import timeline from "./data/timeline.json";
import { FPS } from "./theme";

export type Word = { word: string; start: number; end: number };
export type SceneData = (typeof timeline.scenes)[number];
export type Cue = (typeof timeline.subtitles)[number];

export const TL = timeline;

export const sceneById = (id: string): SceneData => {
  const s = TL.scenes.find((x) => x.id === id);
  if (!s) throw new Error(`Escena desconocida: ${id}`);
  return s;
};

const norm = (w: string) =>
  w
    .toLowerCase()
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .replace(/[^a-z0-9]/g, "");

/** Segundo (relativo al inicio de la escena) en que se pronuncia la palabra que empieza por `prefix`. */
export const wordAt = (scene: SceneData, prefix: string, nth = 0): number => {
  const p = norm(prefix);
  const hits = scene.words.filter((w) => norm(w.word).startsWith(p));
  const hit = hits[nth];
  if (!hit) throw new Error(`"${prefix}" no aparece en ${scene.id}`);
  return hit.start - scene.start;
};

export const sceneLength = (scene: SceneData): number => scene.end - scene.start;

/** Tiempo local de la escena en segundos (0 = corte de entrada). Lo provee SceneShell. */
export const SceneClock = createContext<number>(0);
export const useSceneTime = (): number => useContext(SceneClock);
export const sec = (frames: number): number => frames / FPS;
