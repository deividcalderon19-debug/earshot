// Plano alternativo cuando no hay fotografías con licencia disponibles: el mapa se acerca al sitio
// y aparecen fichas con datos tomados de la revista. No sustituye las pinturas por material inventado.
import React from "react";
import { AbsoluteFill } from "remotion";
import map from "../data/map.json";
import { COLOR, EASE, FONT, SAFE } from "../theme";
import { useSceneTime } from "../timing";
import { ramp } from "./anim";
import { MapMeso, type SiteId } from "./MapMeso";
import { Stucco } from "./Stucco";

export type Fact = { t0: number; label: string; text: string };

export const FactList: React.FC<{ facts: Fact[]; t1: number; x?: number; y?: number; width?: number }> = ({ facts, t1, x = SAFE.left, y = 880, width = 720 }) => {
  const t = useSceneTime();
  return (
    <div style={{ position: "absolute", left: x, top: y, width, display: "flex", flexDirection: "column", gap: 14 }}>
      {facts.map((f) => {
        const a = ramp(t, f.t0, 0.5) * (1 - ramp(t, t1 - 0.4, 0.4, EASE.inOut));
        if (a <= 0) return null;
        return (
          <div key={f.label + f.text} style={{ display: "flex", gap: 14, opacity: a, transform: `translateX(${(1 - ramp(t, f.t0, 0.6)) * -24}px)` }}>
            <div style={{ width: 5, background: COLOR.ocre, borderRadius: 2 }} />
            <div style={{ background: "rgba(16,13,10,0.74)", padding: "12px 18px 13px", borderRadius: 3 }}>
              <div style={{ fontFamily: FONT.sans, fontWeight: 700, fontSize: 18, letterSpacing: "0.22em", textTransform: "uppercase", color: COLOR.ocreClaro }}>{f.label}</div>
              <div style={{ fontFamily: FONT.serif, fontWeight: 600, fontSize: 36, lineHeight: 1.12, color: COLOR.crema, marginTop: 4 }}>{f.text}</div>
            </div>
          </div>
        );
      })}
    </div>
  );
};

export const SiteFallback: React.FC<{ site: SiteId; end: number; facts: Fact[]; links?: Array<[SiteId, SiteId]>; linksAt?: number; factsY?: number; factsUntil?: number }> = ({ site, end, facts, links = [], linksAt = 0, factsY, factsUntil }) => {
  const t = useSceneTime();
  const p = map.sites.find((s) => s.id === site);
  const z = 1 + 1.15 * ramp(t, 0.3, Math.max(2, end * 0.55), EASE.cam) * 0.8;
  const target = [660, 760];
  const sx = p ? p.x : 500;
  const sy = p ? p.y : 280;
  // sin zoom el mapa ocupa el ancho de la pantalla; con zoom el sitio se acerca al punto objetivo
  const k = (z - 1) / 1.15;
  const baseLeft = 40;
  const baseTop = 560;
  const left = baseLeft * (1 - k) + (target[0] - sx * z) * k;
  const top = baseTop * (1 - k) + (target[1] - sy * z) * k;
  return (
    <AbsoluteFill>
      <Stucco tex="stone_dark" dim={0.3} />
      <AbsoluteFill style={{ WebkitMaskImage: "linear-gradient(180deg, transparent 470px, black 600px, black 1180px, transparent 1290px)", maskImage: "linear-gradient(180deg, transparent 470px, black 600px, black 1180px, transparent 1290px)" }}>
        <div style={{ position: "absolute", left, top, width: 1000, height: map.height, transform: `scale(${z})`, transformOrigin: "0 0" }}>
          <MapMeso x={0} y={0} width={1000} t0={0} highlight={[site]} pinsAt={0.2} pinStagger={0.08} links={links} linksAt={linksAt} />
        </div>
      </AbsoluteFill>
      <FactList facts={facts} t1={factsUntil ?? end + 1} y={factsY} />
    </AbsoluteFill>
  );
};
