// Escena 2. El lenguaje de los muros: mapa de las regiones, tipos de recinto y láminas de distintas tradiciones.
import React from "react";
import { AbsoluteFill } from "remotion";
import { pick, siteOf, type ImageInfo } from "../data/images";
import { Card } from "../components/Card";
import { Details } from "../components/Detail";
import { MapMeso } from "../components/MapMeso";
import { KIND } from "../components/SourceTag";
import { Stucco } from "../components/Stucco";
import { MaskTitle, Overline, Rule } from "../components/Text";
import { ramp } from "../components/anim";
import { COLOR, EASE, FONT, SAFE } from "../theme";
import { sceneById, sceneLength, useSceneTime, wordAt } from "../timing";

const S = sceneById("s02");

const Chip: React.FC<{ label: string; t0: number; t1: number; color: string }> = ({ label, t0, t1, color }) => {
  const t = useSceneTime();
  const a = ramp(t, t0, 0.45) * (1 - ramp(t, t1 - 0.4, 0.4, EASE.inOut));
  if (a <= 0) return null;
  return (
    <div
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: 12,
        padding: "12px 20px 12px 14px",
        background: "rgba(16,13,10,0.7)",
        border: `1.5px solid ${color}`,
        borderRadius: 3,
        opacity: a,
        transform: `translateY(${(1 - ramp(t, t0, 0.6)) * 22}px)`,
        fontFamily: FONT.sans,
        fontWeight: 700,
        fontSize: 25,
        letterSpacing: "0.18em",
        color: COLOR.crema,
      }}
    >
      <span style={{ width: 14, height: 14, borderRadius: 7, background: color }} />
      {label}
    </div>
  );
};

type Slot = { img: ImageInfo; caption: string; x: number; y: number; w: number; h: number; rot: number; from: [number, number]; t0: number; focus?: [number, number, number]; detail?: string };

export const S02Lenguaje: React.FC = () => {
  const len = sceneLength(S);
  const tTemplos = wordAt(S, "templos");
  const tPalacios = wordAt(S, "palacios");
  const tRecintos = wordAt(S, "recintos");
  const tArtistas = wordAt(S, "artistas");
  const tHist = wordAt(S, "acontecimientos");
  const tCer = wordAt(S, "ceremonias");
  const tSeres = wordAt(S, "seres");

  const hist = pick("murales-bonampak-idrg2", "mural-de-la-batalla-en-cacaxtla-tlaxcala");
  const cer = pick("room-1-replica-of-bonampak-murals-maya-national-museum-of-antropology-", "bonampak-murals-july-2009-01");
  const sob = pick("vestidosdesacerdotes-hombre-ave", "met-teotihuacan-mural-2012-517-1");

  const slots: Slot[] = [];
  if (hist) slots.push({ img: hist, caption: "Acontecimientos históricos", x: 92, y: 520, w: 560, h: 380, rot: -2.5, from: [-260, 60], t0: tHist - 0.1, focus: [0.45, 0.45, 1.15] });
  if (cer) slots.push({ img: cer, caption: "Ceremonias", x: 404, y: 742, w: 540, h: 360, rot: 2.2, from: [260, 60], t0: tCer - 0.1, focus: [0.4, 0.66, 1.1] });
  if (sob) slots.push({ img: sob, caption: sob.key.startsWith("met-") ? "Pintura mural" : "Seres sobrenaturales", x: 150, y: 868, w: 470, h: 284, rot: -1.2, from: [0, 220], t0: tSeres - 0.15, focus: [0.42, 0.55, 1.15], detail: "serpiente" });
  // con una o dos láminas se amplían y se centran
  if (slots.length === 1) Object.assign(slots[0], { x: 170, y: 590, w: 700, h: Math.round((700 * slots[0].img.h) / slots[0].img.w), rot: -1.5, t0: Math.min(slots[0].t0, tHist) });
  if (slots.length === 2) {
    Object.assign(slots[0], { x: 92, y: 560, w: 600, h: 380, rot: -2.5 });
    Object.assign(slots[1], { x: 360, y: 860, w: 560, h: 340, rot: 2 });
  }

  const mapOut = tArtistas + 0.2;
  return (
    <AbsoluteFill>
      <Stucco tex="stone_dark" dim={0.35} />
      <div style={{ position: "absolute", left: SAFE.left, top: SAFE.top + 8 }}>
        <Overline t0={0.2}>Medio de comunicación</Overline>
        <div style={{ height: 14 }} />
        <MaskTitle lines={["La pintura"]} t0={0.35} size={104} weight={600} />
        <MaskTitle lines={["como lenguaje"]} t0={0.5} size={104} weight={500} italic color={COLOR.ocreClaro} />
        <div style={{ height: 16 }} />
        <Rule t0={0.9} width={150} />
      </div>

      <MapMeso x={SAFE.left - 10} y={560} width={880} t0={0.4} t1={mapOut} pinsAt={1.2} pinStagger={0.16} />
      <div style={{ position: "absolute", left: SAFE.left, top: 1092, display: "flex", flexWrap: "wrap", gap: 14, width: 860 }}>
        <Chip label="TEMPLOS" t0={tTemplos} t1={mapOut} color={COLOR.hematita} />
        <Chip label="PALACIOS" t0={tPalacios} t1={mapOut} color={COLOR.ocre} />
        <Chip label="RECINTOS FUNERARIOS" t0={tRecintos} t1={mapOut} color={COLOR.azulMaya} />
      </div>

      {slots.map((s, i) => (
        <Card
          key={s.img.key}
          img={s.img}
          x={s.x}
          y={s.y}
          w={s.w}
          h={s.h}
          rot={s.rot}
          from={s.from}
          t0={s.t0}
          t1={len + 1}
          caption={s.caption}
          sub={siteOf(s.img)}
          note={KIND[s.img.kind].label}
          noteColor={s.img.kind === "replica" ? COLOR.ocre : COLOR.malaquita}
          captionTop
          drift={[i % 2 ? -12 : 12, -26]}
          keys={s.focus ? [{ t: s.t0, v: [s.focus[0], s.focus[1], s.focus[2] * 1.08] }, { t: s.t0 + 6, v: s.focus }] : undefined}
        >
          {(map, scale) => (s.detail ? <Details imgKey={s.img.key} map={map} scale={scale} only={[s.detail]} t0={s.t0 + 0.7} t1={len + 1} size={17} /> : null)}
        </Card>
      ))}
    </AbsoluteFill>
  );
};
