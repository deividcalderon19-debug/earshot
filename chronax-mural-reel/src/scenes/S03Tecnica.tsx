// Escena 3. Técnica: cal y pigmentos minerales; después, el mural teotihuacano del Met descompuesto por capas.
import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { pick } from "../data/images";
import { Photo } from "../components/Photo";
import { PigmentReveal } from "../components/Pigment";
import { SourceTag } from "../components/SourceTag";
import { Stucco } from "../components/Stucco";
import { MaskTitle, Overline } from "../components/Text";
import { ramp } from "../components/anim";
import { COLOR, EASE, FONT, SAFE } from "../theme";
import { sceneById, sceneLength, useSceneTime, wordAt } from "../timing";

const S = sceneById("s03");

const SWATCHES = [
  { label: "Cal", color: "#EDE5D3", ring: "#BDB29C" },
  { label: "Rojo · hematita", color: COLOR.hematita, ring: COLOR.hematitaOscura },
  { label: "Amarillo · ocre", color: COLOR.ocre, ring: "#9C6E1E" },
  { label: "Verde", color: "#5E8A55", ring: "#3C5E37" },
  { label: "Azul", color: "#4E7F99", ring: "#2F566B" },
];

const Swatch: React.FC<{ x: number; y: number; d: number; color: string; ring: string; label: string; t0: number; t1: number }> = ({ x, y, d, color, ring, label, t0, t1 }) => {
  const t = useSceneTime();
  const p = ramp(t, t0, 0.8, EASE.out);
  const out = ramp(t, t1 - 0.45, 0.45, EASE.inOut);
  if (p <= 0 || out >= 1) return null;
  return (
    <div style={{ position: "absolute", left: x, top: y, width: d, opacity: (1 - out) * Math.min(1, p * 1.5), transform: `translateY(${(1 - p) * 40 + out * -30}px)` }}>
      <div style={{ position: "relative", width: d, height: d, borderRadius: d / 2, overflow: "hidden", transform: `scale(${0.6 + 0.4 * p})`, boxShadow: "0 18px 40px rgba(0,0,0,0.5)" }}>
        <div style={{ position: "absolute", inset: 0, background: `radial-gradient(circle at 38% 32%, ${color} 0%, ${color} 55%, ${ring} 100%)` }} />
        <Img src={staticFile("tex/pigment_grain.png")} style={{ position: "absolute", inset: 0, width: d, height: d, objectFit: "cover", mixBlendMode: "multiply", opacity: 0.9 }} />
      </div>
      <div style={{ marginTop: 16, textAlign: "center", fontFamily: FONT.sans, fontWeight: 600, fontSize: 21, letterSpacing: "0.14em", textTransform: "uppercase", color: COLOR.crema, whiteSpace: "nowrap", marginLeft: -40, marginRight: -40 }}>
        {label}
      </div>
    </div>
  );
};

const STEPS = ["Enlucido de cal", "Trazo de las figuras", "Color sobre la cal húmeda", "Bruñido"];

export const S03Tecnica: React.FC = () => {
  const t = useSceneTime();
  const len = sceneLength(S);
  const mural = pick("met-teotihuacan-mural-2012-517-1");
  const tCal = wordAt(S, "cal");
  const tPig = wordAt(S, "pigmentos");
  const tTeo = wordAt(S, "Teotihuacan");
  const tFresco = wordAt(S, "fresco");
  const tPul = wordAt(S, "pulimento");
  const tLum = wordAt(S, "luminosidad");

  // Capas del mural
  const p0 = tTeo - 0.3;
  const steps = [p0, p0 + 1.1, tFresco - 0.35, tPul + 0.25];
  const stepIdx = steps.filter((s) => t >= s).length - 1;
  const panel = { x: 150, y: 600, w: 780, h: mural ? Math.round((780 * mural.h) / mural.w) : 663 };
  const panelIn = ramp(t, p0, 0.8, EASE.inOut);
  const lines = ramp(t, steps[1], 1.2, EASE.inOut);
  const color = ramp(t, steps[2], 1.3, EASE.inOut);
  const sweep = ramp(t, steps[3], 1.6, EASE.inOut);
  const push = 1 + 0.04 * ramp(t, p0, len - p0, EASE.cam);

  const cols = [
    [222, 600],
    [469, 600],
    [716, 600],
    [345, 870],
    [592, 870],
  ];
  return (
    <AbsoluteFill>
      <Stucco tex="stone_dark" dim={0.3} />
      <div style={{ position: "absolute", left: SAFE.left, top: SAFE.top + 8 }}>
        <Overline t0={0.2}>Materiales y técnica</Overline>
        <div style={{ height: 16 }} />
        <div style={{ display: "flex", alignItems: "baseline", gap: 22 }}>
          <MaskTitle lines={["Cal"]} t0={tCal - 0.15} size={92} weight={600} />
          <MaskTitle lines={["·"]} t0={tPig - 0.2} size={92} weight={400} color={COLOR.ocreClaro} />
          <MaskTitle lines={["Pigmentos"]} t0={tPig - 0.15} size={92} weight={600} />
        </div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 22, marginTop: -6 }}>
          <MaskTitle lines={["·"]} t0={tFresco - 0.25} size={92} weight={400} color={COLOR.ocreClaro} />
          <MaskTitle lines={["Fresco"]} t0={tFresco - 0.2} size={92} weight={500} italic color={COLOR.ocreClaro} />
        </div>
      </div>

      {SWATCHES.map((s, i) => (
        <Swatch key={s.label} x={cols[i][0] - 75} y={cols[i][1]} d={150} color={s.color} ring={s.ring} label={s.label} t0={i === 0 ? tCal : tPig + 0.12 * (i - 1)} t1={p0 + 0.2} />
      ))}

      {mural && t >= p0 - 0.05 ? (
        <>
          <div style={{ position: "absolute", left: panel.x, top: panel.y, width: panel.w, height: panel.h, transform: `scale(${push})`, transformOrigin: "50% 40%" }}>
            <div style={{ position: "absolute", inset: -14, background: "rgba(0,0,0,0.35)", filter: "blur(18px)", opacity: panelIn }} />
            {/* 1. Enlucido: la cal entra como una llana de abajo arriba */}
            <div style={{ position: "absolute", inset: 0, overflow: "hidden", clipPath: `inset(${(1 - panelIn) * 100}% 0 0 0)` }}>
              <Img src={staticFile("tex/stucco.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "brightness(1.08) saturate(0.7)" }} />
            </div>
            {/* 3. Color: el mural real aparece por pinceladas */}
            {color > 0 ? (
              <div style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
                <PigmentReveal progress={color} growth="tex/growth_brush.png" rim={null} soft={10}>
                  <Photo img={mural} keys={[{ t: 0, v: [0.5, 0.5, 1] }]} box={{ x: 0, y: 0, w: panel.w, h: panel.h }} style={{ left: 0, top: 0 }} />
                </PigmentReveal>
              </div>
            ) : null}
            {/* 2. Trazo: contorno derivado de la fotografía, que se dibuja de arriba abajo */}
            <Img
              src={staticFile("img/met-teotihuacan-mural-lineas.png")}
              style={{ position: "absolute", inset: 0, width: "100%", height: "100%", clipPath: `inset(0 0 ${(1 - lines) * 100}% 0)`, opacity: 0.9 * (1 - 0.75 * color), mixBlendMode: "multiply" }}
            />
            {/* 4. Bruñido: un brillo recorre la superficie */}
            {sweep > 0 && sweep < 1 ? (
              <div
                style={{
                  position: "absolute",
                  inset: 0,
                  overflow: "hidden",
                  mixBlendMode: "screen",
                  background: `linear-gradient(115deg, rgba(255,255,255,0) ${sweep * 160 - 40}%, rgba(255,244,220,0.38) ${sweep * 160 - 22}%, rgba(255,255,255,0) ${sweep * 160 - 4}%)`,
                }}
              />
            ) : null}
            {t >= tLum ? <div style={{ position: "absolute", inset: 0, boxShadow: `inset 0 0 0 2px rgba(226,180,90,${0.6 * ramp(t, tLum, 0.6)})` }} /> : null}
          </div>
          {/* Indicador de capa */}
          <div style={{ position: "absolute", left: panel.x, top: panel.y - 84, display: "flex", alignItems: "baseline", gap: 14, opacity: panelIn }}>
            <div style={{ fontFamily: FONT.serif, fontWeight: 600, fontSize: 40, lineHeight: 1, color: COLOR.ocreClaro }}>{stepIdx + 1}</div>
            <div style={{ fontFamily: FONT.sans, fontWeight: 600, fontSize: 25, letterSpacing: "0.2em", textTransform: "uppercase", color: COLOR.crema }}>{STEPS[Math.max(0, stepIdx)]}</div>
          </div>
          <div style={{ position: "absolute", left: panel.x, top: panel.y - 26, display: "flex", gap: 8 }}>
            {STEPS.map((_, i) => (
              <div key={i} style={{ width: 60, height: 4, background: i <= stepIdx ? COLOR.ocreClaro : "rgba(245,238,223,0.25)", opacity: panelIn }} />
            ))}
          </div>
          <SourceTag kind="esquema" title="Secuencia de capas ilustrada sobre un mural teotihuacano" credit="Trazo derivado de la fotografía · no es un dibujo preparatorio original" t0={steps[1] + 0.3} t1={steps[2] + 0.6} />
          <SourceTag img={mural} t0={steps[2] + 0.9} t1={len + 0.3} />
        </>
      ) : null}
    </AbsoluteFill>
  );
};
