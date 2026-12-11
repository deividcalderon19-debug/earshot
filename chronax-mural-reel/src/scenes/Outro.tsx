// Cierre de marca: identidad de Chronax sobre estuco y referencia bibliográfica de la fuente.
import React from "react";
import { AbsoluteFill } from "remotion";
import { Stucco } from "../components/Stucco";
import { MaskTitle, Overline, Rule } from "../components/Text";
import { ramp } from "../components/anim";
import { COLOR, FONT, SAFE } from "../theme";
import { useSceneTime } from "../timing";

export const REFERENCE = "Arqueología Mexicana. 1995. Pintura mural. Vol. III, núm. 16, noviembre-diciembre. Editorial Raíces e Instituto Nacional de Antropología e Historia.";

export const Outro: React.FC = () => {
  const t = useSceneTime();
  return (
    <AbsoluteFill>
      <Stucco tex="stucco" dim={0} tint="rgba(232,214,186,1)" drift={0.6} />
      <AbsoluteFill style={{ background: "radial-gradient(90% 60% at 50% 42%, rgba(255,250,240,0.25) 0%, rgba(80,50,30,0.28) 100%)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 640, display: "flex", flexDirection: "column", alignItems: "center" }}>
        <MaskTitle lines={["CHRONAX"]} t0={0.25} size={150} weight={600} tracking="0.24em" color={COLOR.carbon} shadow={false} align="center" />
        <div style={{ height: 18 }} />
        <Rule t0={0.7} width={220} color={COLOR.hematita} thickness={4} />
        <div style={{ height: 26 }} />
        <Overline t0={0.9} color={COLOR.hematitaOscura} size={27}>
          Historia y arqueología de México
        </Overline>
      </div>
      <div style={{ position: "absolute", left: SAFE.left + 10, width: SAFE.right - SAFE.left - 20, top: 1080, textAlign: "center", opacity: ramp(t, 1.3, 0.7) }}>
        <div style={{ fontFamily: FONT.sans, fontWeight: 700, fontSize: 18, letterSpacing: "0.28em", color: COLOR.hematita, textTransform: "uppercase" }}>Fuente</div>
        <div style={{ fontFamily: FONT.serif, fontStyle: "italic", fontWeight: 500, fontSize: 31, lineHeight: 1.3, color: COLOR.carbon, marginTop: 12 }}>{REFERENCE}</div>
        <div style={{ fontFamily: FONT.sans, fontWeight: 500, fontSize: 20, color: "rgba(20,17,14,0.72)", marginTop: 26, letterSpacing: "0.04em" }}>
          Imágenes: pintura original, fotografías de los sitios y réplicas de museo, identificadas en pantalla. Wikimedia Commons y The Metropolitan Museum of Art; créditos completos en la descripción.
        </div>
      </div>
    </AbsoluteFill>
  );
};
