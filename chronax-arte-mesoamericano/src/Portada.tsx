import React from "react";
import { AbsoluteFill } from "remotion";
import { Mundo } from "./ui/Mundo";
import { Emblema } from "./ui/Marca";
import { Titulo } from "./ui/Textos";
import { C, F, W } from "./theme";

/** Portada: el título queda dentro del recorte 3:4 de la cuadrícula del perfil. */
export const Portada: React.FC = () => (
  <AbsoluteFill>
    <AbsoluteFill style={{ filter: "brightness(1.3) contrast(1.05)" }}><Mundo rotulos={false} fijo={57} /></AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(6,9,10,0) 62%, rgba(6,9,10,.82) 82%)" }} />
    <Titulo fijo />
    <div style={{ position: "absolute", left: 0, width: W, top: 1500, display: "flex", justifyContent: "center", alignItems: "center", gap: 22 }}><Emblema lado={74} /><span style={{ fontFamily: F.serif, fontWeight: 600, fontSize: 56, letterSpacing: "0.22em", color: C.hueso }}>CHRONAX</span></div>
  </AbsoluteFill>
);
