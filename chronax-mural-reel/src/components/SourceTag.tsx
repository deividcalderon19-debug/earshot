// Etiqueta de procedencia: distingue a la vista pintura original, réplica, reconstrucción, maqueta o esquema, y da el crédito.
import React from "react";
import { COLOR, EASE, FONT, SAFE } from "../theme";
import { useSceneTime } from "../timing";
import { ramp } from "./anim";
import type { ImageInfo, ImageKind } from "../data/images";

export const KIND: Record<ImageKind, { label: string; color: string }> = {
  original: { label: "Pintura original · in situ", color: COLOR.malaquita },
  sitio: { label: "Fotografía del sitio", color: COLOR.malaquita },
  museo: { label: "Fragmento original · museo", color: COLOR.malaquita },
  replica: { label: "Réplica", color: COLOR.ocre },
  reconstruccion: { label: "Reconstrucción", color: COLOR.azulMaya },
  maqueta: { label: "Maqueta", color: COLOR.terracota },
  esquema: { label: "Esquema gráfico", color: COLOR.cal },
};

export const SourceTag: React.FC<{ img?: ImageInfo; kind?: ImageKind; title?: string; credit?: string; t0: number; t1: number; y?: number; align?: "left" | "right" }> = ({
  img,
  kind,
  title,
  credit,
  t0,
  t1,
  y = 1150,
  align = "left",
}) => {
  const t = useSceneTime();
  const k = KIND[kind ?? img?.kind ?? "original"];
  const a = ramp(t, t0, 0.5) * (1 - ramp(t, t1 - 0.35, 0.35, EASE.inOut));
  if (a <= 0) return null;
  const slide = (1 - ramp(t, t0, 0.6)) * -18;
  return (
    <div
      style={{
        position: "absolute",
        top: y,
        left: align === "left" ? SAFE.left : undefined,
        right: align === "right" ? 1080 - SAFE.right : undefined,
        maxWidth: 700,
        opacity: a,
        transform: `translateX(${slide}px)`,
        display: "flex",
        gap: 14,
        alignItems: "flex-start",
      }}
    >
      <div style={{ width: 6, alignSelf: "stretch", background: k.color, borderRadius: 2 }} />
      <div style={{ background: "rgba(16,13,10,0.62)", padding: "10px 16px 11px", borderRadius: 4 }}>
        <div style={{ fontFamily: FONT.sans, fontWeight: 700, fontSize: 19, letterSpacing: "0.2em", textTransform: "uppercase", color: k.color === COLOR.cal ? COLOR.cal : k.color, filter: "brightness(1.35)" }}>
          {k.label}
        </div>
        <div style={{ fontFamily: FONT.sans, fontWeight: 500, fontSize: 22, color: COLOR.crema, marginTop: 4, lineHeight: 1.25 }}>{title ?? img?.title}</div>
        <div style={{ fontFamily: FONT.sans, fontWeight: 400, fontSize: 16.5, color: "rgba(245,238,223,0.72)", marginTop: 3 }}>{credit ?? img?.credit}</div>
      </div>
    </div>
  );
};
