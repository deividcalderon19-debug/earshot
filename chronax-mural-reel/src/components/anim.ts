import { interpolate } from "remotion";
import { EASE } from "../theme";

type EasingFn = (t: number) => number;

/** 0→1 entre t0 y t0+dur, con curva. */
export const ramp = (t: number, t0: number, dur: number, ease: EasingFn = EASE.out): number =>
  interpolate(t, [t0, t0 + dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });

/** Entra en t0 y sale en t1 (opacidad típica de un rótulo). */
export const inOut = (t: number, t0: number, t1: number, fadeIn = 0.5, fadeOut = 0.45): number =>
  Math.min(ramp(t, t0, fadeIn), 1 - ramp(t, t1 - fadeOut, fadeOut, EASE.inOut));

export type Key = { t: number; v: number[] };

/** Interpola vectores entre fotogramas clave con la curva de cámara. */
export const track = (t: number, keys: Key[], ease: EasingFn = EASE.cam): number[] => {
  if (t <= keys[0].t) return keys[0].v;
  const last = keys[keys.length - 1];
  if (t >= last.t) return last.v;
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i];
    const b = keys[i + 1];
    if (t >= a.t && t <= b.t) {
      const p = ease((t - a.t) / (b.t - a.t));
      return a.v.map((x, j) => x + (b.v[j] - x) * p);
    }
  }
  return last.v;
};
