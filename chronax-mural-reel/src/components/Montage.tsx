// Montaje de planos sincronizado con la voz. Cada corte propone imágenes en orden de preferencia;
// si ninguna está disponible, el plano anterior se prolonga en lugar de rellenar con material ajeno.
import React from "react";
import { pick, type ImageInfo } from "../data/images";
import { CAMS } from "../data/details";
import { Details } from "./Detail";
import { Shot } from "./Shot";
import { SourceTag } from "./SourceTag";
import type { Key } from "./anim";

export type Cut = {
  t: number;
  keys: string[];
  cam?: [number, number, number][];
  details?: string[];
  detailsAt?: number;
  growth?: string;
  dim?: number;
  tag?: boolean;
  fit?: "cover" | "card";
};

type Resolved = Cut & { img: ImageInfo; t1: number };

const defaultCam = (img: ImageInfo): [number, number, number][] =>
  img.w / img.h > 0.9
    ? [
        [0.36, 0.5, 1.0],
        [0.64, 0.5, 1.04],
      ]
    : [
        [0.5, 0.52, 1.0],
        [0.5, 0.46, 1.12],
      ];

export const resolveCuts = (cuts: Cut[], end: number): Resolved[] => {
  const out: Resolved[] = [];
  for (const c of cuts) {
    const img = pick(...c.keys);
    if (img) out.push({ ...c, img, t1: end });
  }
  for (let i = 0; i < out.length - 1; i++) out[i].t1 = out[i + 1].t;
  return out;
};

const MIN_TAG = 1.3;

export const Montage: React.FC<{ cuts: Cut[]; end: number; tagY?: number; tagUntil?: number; growths?: string[] }> = ({ cuts, end, tagY = 1150, tagUntil, growths = ["tex/growth_b.png", "tex/growth_c.png", "tex/growth_d.png"] }) => {
  const shots = resolveCuts(cuts, end);
  // tramos consecutivos con la misma imagen: una sola ficha de procedencia por tramo
  const runs: Array<{ key: string; first: number; t0: number; t1: number }> = [];
  shots.forEach((s, i) => {
    const last = runs[runs.length - 1];
    if (last && last.key === s.img.key) last.t1 = s.t1;
    else runs.push({ key: s.img.key, first: i, t0: s.t, t1: s.t1 });
  });
  return (
    <>
      {shots.map((s, i) => {
        const cam = s.cam ?? CAMS[s.img.key] ?? defaultCam(s.img);
        const span = Math.max(1.5, s.t1 + 1.2 - s.t);
        const keys: Key[] = cam.map((v, j) => ({ t: s.t + (span * j) / Math.max(1, cam.length - 1), v }));
        return (
          <Shot key={`${s.img.key}-${i}`} img={s.img} t0={s.t} t1={s.t1} keys={keys} enter={s.t <= 0 ? 0 : 0.7} growth={s.growth ?? growths[i % growths.length]} dim={s.dim ?? 0} fit={s.fit}>
            {s.details ? (map, scale) => <Details imgKey={s.img.key} map={map} scale={scale} only={s.details} t0={s.detailsAt ?? s.t + 0.6} t1={s.t1 + 0.1} size={s.fit === "card" ? 19 : 22} /> : undefined}
          </Shot>
        );
      })}
      {runs.map((r, i) => {
        const s = shots[r.first];
        if (s.tag === false) return null;
        // un plano demasiado breve para leer su ficha la cede a una aparición posterior y más larga de la misma imagen
        const later = runs.some((o, j) => j > i && o.key === r.key && o.t1 - o.t0 >= MIN_TAG);
        const short = r.t1 - r.t0 < MIN_TAG;
        if (short && later) return null;
        const t0 = r.t0 + (short ? 0.15 : 0.4);
        return <SourceTag key={`tag-${i}`} img={s.img} t0={t0} t1={Math.max(t0 + 0.9, Math.min(r.t1 + 0.15, tagUntil ?? 999))} y={s.fit === "card" ? 1176 : tagY} />;
      })}
    </>
  );
};
