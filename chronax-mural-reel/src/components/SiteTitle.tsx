// Bloque de título de cada sitio: región, nombre, lema y mapa de ubicación.
import React from "react";
import { COLOR, SAFE } from "../theme";
import { MapMeso, type SiteId } from "./MapMeso";
import { MaskTitle, Overline, Rule } from "./Text";

export const SiteTitle: React.FC<{
  region: string;
  title: string;
  motto: string;
  site: SiteId;
  t0: number;
  t1: number;
  size?: number;
  links?: Array<[SiteId, SiteId]>;
  linksAt?: number;
  mapUntil?: number;
}> = ({ region, title, motto, site, t0, t1, size = 118, links = [], linksAt = 0, mapUntil }) => (
  <>
    <div style={{ position: "absolute", left: SAFE.left, top: SAFE.top + 8 }}>
      <Overline t0={t0} t1={t1}>
        {region}
      </Overline>
      <div style={{ height: 14 }} />
      <MaskTitle lines={[title]} t0={t0 + 0.1} t1={t1} size={size} weight={600} tracking="0.02em" />
      <div style={{ height: 6 }} />
      <MaskTitle lines={[motto]} t0={t0 + 0.35} t1={t1} size={52} italic weight={500} color={COLOR.ocreClaro} />
      <div style={{ height: 18 }} />
      <Rule t0={t0 + 0.5} t1={t1} width={150} />
    </div>
    <MapMeso
      x={SAFE.right - 300}
      y={SAFE.top + 296}
      width={300}
      t0={t0 + 0.4}
      t1={mapUntil ?? t1}
      sites={["teotihuacan", "cacaxtla", "montealban", "tajin", "bonampak", "tulum"]}
      highlight={[site]}
      labels={false}
      water={false}
      compact
      pinsAt={t0 + 0.9}
      pinStagger={0.05}
      links={links}
      linksAt={linksAt}
    />
  </>
);
