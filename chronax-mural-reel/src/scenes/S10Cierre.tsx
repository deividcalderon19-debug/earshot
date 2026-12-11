// Escena 10. Cierre: mosaico de fragmentos de cinco tradiciones y la frase final.
import React from "react";
import { AbsoluteFill } from "remotion";
import { pick, type ImageInfo } from "../data/images";
import { CAMS } from "../data/details";
import { Photo } from "../components/Photo";
import { Stucco } from "../components/Stucco";
import { MaskTitle, Overline, Rule } from "../components/Text";
import { ramp } from "../components/anim";
import { COLOR, EASE, FONT, SAFE } from "../theme";
import { sceneById, sceneLength, useSceneTime } from "../timing";

const S = sceneById("s10");

const SOURCES: Array<{ site: string; keys: string[] }> = [
  { site: "Teotihuacán", keys: ["atetelco-jaguars-1", "teotihuacan-tepantitla-tlalocan", "met-teotihuacan-mural-2012-517-1"] },
  { site: "Cacaxtla", keys: ["vestidosdesacerdotes-hombre-ave", "mural-hombre-jaguar-cacaxtla", "mural-de-la-batalla-en-cacaxtla-tlaxcala"] },
  { site: "Monte Albán", keys: ["monte-alban-wandmalereien-grab-105-1", "replica-of-tomb-104-of-mount-albn-200-500-ce-oaxaca-national-museum-of", "interior-replica-of-tomb-104-of-mount-albn-200-500-ce-oaxaca-national-"] },
  { site: "El Tajín", keys: ["muralfragmentsbldg10tajin", "fretsbldgatchico"] },
  { site: "Bonampak", keys: ["murales-bonampak-idrg2", "room-1-replica-of-bonampak-murals-maya-national-museum-of-antropology-", "bonampak-murals-july-2009-01"] },
];

const ROWS: Record<number, number[]> = { 1: [1], 2: [1, 1], 3: [1, 2], 4: [2, 2], 5: [2, 1, 2] };

const Tile: React.FC<{ img: ImageInfo; site: string; x: number; y: number; w: number; h: number; t0: number; i: number }> = ({ img, site, x, y, w, h, t0, i }) => {
  const t = useSceneTime();
  const p = ramp(t, t0, 0.8, EASE.out);
  if (p <= 0) return null;
  const cam = CAMS[img.key]?.[1] ?? [0.5, 0.5, 1.1];
  const dir = i % 2 === 0 ? 1 : -1;
  const keys = [
    { t: t0, v: [cam[0] - 0.04 * dir, cam[1], cam[2] * 1.12] },
    { t: t0 + 9, v: [cam[0] + 0.04 * dir, cam[1], cam[2]] },
  ];
  return (
    <div style={{ position: "absolute", left: x, top: y, width: w, height: h, opacity: Math.min(1, p * 1.6), transform: `translateY(${(1 - p) * 50}px) scale(${0.94 + 0.06 * p})`, boxShadow: "0 22px 44px rgba(0,0,0,0.5)", outline: `5px solid ${COLOR.cal}` }}>
      <Photo img={img} keys={keys} box={{ x: 0, y: 0, w, h }} />
      <div style={{ position: "absolute", left: 0, bottom: 0, padding: "7px 12px 6px", background: "rgba(16,13,10,0.72)", fontFamily: FONT.sans, fontWeight: 700, fontSize: 18, letterSpacing: "0.18em", textTransform: "uppercase", color: COLOR.crema }}>
        {site}
      </div>
    </div>
  );
};

export const S10Cierre: React.FC = () => {
  const len = sceneLength(S);
  const tiles = SOURCES.map((s) => ({ site: s.site, img: pick(...s.keys) })).filter((s): s is { site: string; img: ImageInfo } => Boolean(s.img));
  const rows = ROWS[tiles.length] ?? [];
  const area = { x: SAFE.left, y: 620, w: SAFE.right - SAFE.left, h: 640 };
  const gap = 16;
  const rh = (area.h - gap * (rows.length - 1)) / Math.max(1, rows.length);
  let k = 0;
  const placed = rows.flatMap((n, r) => {
    const cw = (area.w - gap * (n - 1)) / n;
    return Array.from({ length: n }, (_, c) => {
      const tile = tiles[k];
      const i = k++;
      return { ...tile, i, x: area.x + c * (cw + gap), y: area.y + r * (rh + gap), w: cw, h: rh };
    });
  });
  return (
    <AbsoluteFill>
      <Stucco tex="stone_dark" dim={0.35} />
      {placed.map((p) => (
        <Tile key={p.img.key} img={p.img} site={p.site} x={p.x} y={p.y} w={p.w} h={p.h} t0={0.35 + p.i * 0.38} i={p.i} />
      ))}
      <div style={{ position: "absolute", left: SAFE.left, top: SAFE.top + 8 }}>
        <Overline t0={0.3}>Documentos históricos</Overline>
        <div style={{ height: 14 }} />
        <MaskTitle lines={["LOS MUROS TAMBIÉN"]} t0={0.55} size={74} weight={700} tracking="0.04em" />
        <MaskTitle lines={["CUENTAN LA HISTORIA"]} t0={0.72} size={74} weight={700} tracking="0.04em" color={COLOR.ocreClaro} />
        <div style={{ height: 16 }} />
        <Rule t0={1.1} width={150} color={COLOR.hematita} thickness={4} t1={len + 1} />
      </div>
    </AbsoluteFill>
  );
};
