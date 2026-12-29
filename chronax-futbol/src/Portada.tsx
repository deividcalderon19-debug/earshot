import React from "react";
import { AbsoluteFill } from "remotion";
import { Mundo } from "./ui/Mundo";
import { Emblema } from "./ui/Marca";
import { Titulo } from "./ui/Textos";
import { C, F, W } from "./theme";

/** Portada: el título queda dentro del recorte 3:4 de la cuadrícula del perfil. `cuadro`: fotograma del video que sirve de fondo. */
export const Portada: React.FC<{ cuadro: number }> = ({ cuadro }) => (
  <AbsoluteFill>
    <AbsoluteFill style={{ filter: "brightness(1.22) contrast(1.04)", transform: "translate(0px, 90px) scale(1.12)" }}><Mundo rotulos={false} fijo={cuadro} /></AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(6,9,10,0) 62%, rgba(6,9,10,.82) 82%)" }} />
    <Titulo fijo />
    <div style={{ position: "absolute", left: 0, width: W, top: 1560, display: "flex", justifyContent: "center", alignItems: "center", gap: 22 }}><Emblema lado={74} /><span style={{ fontFamily: F.serif, fontWeight: 600, fontSize: 56, letterSpacing: "0.22em", color: C.hueso }}>CHRONAX</span></div>
  </AbsoluteFill>
);
