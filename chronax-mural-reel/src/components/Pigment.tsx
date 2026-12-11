// Revelado por pigmento: un mapa de crecimiento en escala de grises se umbraliza con un filtro SVG.
// Las zonas con valor bajo se tiñen primero; el borde avanza con una franja de color, como pigmento sobre cal húmeda.
import React, { useEffect, useId, useState } from "react";
import { AbsoluteFill, Img, continueRender, delayRender, staticFile } from "remotion";
import { W, H } from "../theme";

const preloaded = new Map<string, Promise<void>>();
const preload = (url: string): Promise<void> => {
  let p = preloaded.get(url);
  if (!p) {
    const im = new Image();
    im.src = url;
    p = im.decode().catch(() => undefined);
    preloaded.set(url, p);
  }
  return p;
};

/** Espera a que el mapa de crecimiento esté decodificado antes de capturar el cuadro. */
const useDecoded = (url: string) => {
  const [handle] = useState(() => delayRender(`mapa ${url}`));
  useEffect(() => {
    preload(url).then(() => continueRender(handle));
  }, [url, handle]);
};

const table = (fn: (g: number) => number, n = 128) =>
  Array.from({ length: n }, (_, i) => Math.max(0, Math.min(1, fn(i / (n - 1)))).toFixed(4)).join(" ");

export const PigmentReveal: React.FC<{
  progress: number;
  growth?: string;
  soft?: number;
  rim?: string | null;
  rimWidth?: number;
  invert?: boolean;
  children: React.ReactNode;
}> = ({ progress, growth = "tex/growth_a.png", soft = 14, rim = null, rimWidth = 0.07, invert = false, children }) => {
  const url = staticFile(growth);
  useDecoded(url);
  const rawId = useId();
  const id = "pg" + rawId.replace(/[^a-zA-Z0-9]/g, "");
  if (progress >= 1) return <AbsoluteFill>{children}</AbsoluteFill>;
  // Umbral desplazado para que 0 oculte todo y 1 lo muestre todo pese al borde suave
  const k = soft;
  const tp = progress * (1 + 2 / k + rimWidth) - 1 / k;
  const reveal = (g: number) => k * (tp - (invert ? 1 - g : g)) + 0.5;
  const band = (g0: number) => {
    const g = invert ? 1 - g0 : g0;
    const a = Math.min(1, Math.max(0, (g - tp + 0.012) / 0.012));
    const b = Math.min(1, Math.max(0, (tp + rimWidth - g) / (rimWidth * 0.7)));
    return a * b;
  };
  const revealTable = table(reveal);
  const rimTable = table(band);
  return (
    <AbsoluteFill>
      <svg width={0} height={0} style={{ position: "absolute" }} aria-hidden>
        <defs>
          <filter id={`${id}f`} x="0" y="0" width="1" height="1" colorInterpolationFilters="sRGB">
            <feComponentTransfer>
              <feFuncR type="table" tableValues={revealTable} />
              <feFuncG type="table" tableValues={revealTable} />
              <feFuncB type="table" tableValues={revealTable} />
            </feComponentTransfer>
          </filter>
          <mask id={`${id}m`} maskUnits="userSpaceOnUse" maskContentUnits="userSpaceOnUse" x={0} y={0} width={W} height={H}>
            <image href={url} x={0} y={0} width={W} height={H} preserveAspectRatio="none" filter={`url(#${id}f)`} />
          </mask>
          {rim ? (
            <>
              <filter id={`${id}rf`} x="0" y="0" width="1" height="1" colorInterpolationFilters="sRGB">
                <feComponentTransfer>
                  <feFuncR type="table" tableValues={rimTable} />
                  <feFuncG type="table" tableValues={rimTable} />
                  <feFuncB type="table" tableValues={rimTable} />
                </feComponentTransfer>
              </filter>
              <mask id={`${id}r`} maskUnits="userSpaceOnUse" maskContentUnits="userSpaceOnUse" x={0} y={0} width={W} height={H}>
                <image href={url} x={0} y={0} width={W} height={H} preserveAspectRatio="none" filter={`url(#${id}rf)`} />
              </mask>
            </>
          ) : null}
        </defs>
      </svg>
      <AbsoluteFill style={{ mask: `url(#${id}m)`, WebkitMask: `url(#${id}m)` }}>{children}</AbsoluteFill>
      {rim ? (
        <AbsoluteFill style={{ mask: `url(#${id}r)`, WebkitMask: `url(#${id}r)` }}>
          <AbsoluteFill style={{ background: rim }} />
          <Img
            src={staticFile("tex/pigment_grain.png")}
            style={{ position: "absolute", inset: 0, width: W, height: H, mixBlendMode: "multiply", opacity: 0.55 }}
          />
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};
