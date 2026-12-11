// Portada vertical del reel (fotograma fijo).
import React from "react";
import { AbsoluteFill } from "remotion";
import { pick } from "./data/images";
import { Grain, ReadingShade } from "./components/Grain";
import { Photo } from "./components/Photo";
import { SourceTag } from "./components/SourceTag";
import { MaskTitle, Overline, Rule } from "./components/Text";
import { COLOR, FONT, SAFE } from "./theme";
import { SceneClock } from "./timing";

export const Cover: React.FC = () => {
  const img = pick("mural-hombre-jaguar-cacaxtla", "vestidosdesacerdotes-hombre-ave", "met-teotihuacan-mural-2012-517-1");
  return (
    <SceneClock.Provider value={20}>
      <AbsoluteFill style={{ background: COLOR.carbon }}>
        {img ? <Photo img={img} keys={[{ t: 0, v: [0.5, 0.3, 1.0] }]} /> : null}
        <ReadingShade top={0.7} bottom={0.5} />
        <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 460, background: "linear-gradient(180deg, rgba(14,11,9,0.82) 0%, rgba(14,11,9,0.55) 45%, rgba(14,11,9,0) 100%)" }} />
        {/* velo inferior más denso: el título va sobre una zona muy cargada del mural */}
        <div style={{ position: "absolute", left: 0, right: 0, top: 820, bottom: 0, background: "linear-gradient(180deg, rgba(14,11,9,0) 0%, rgba(14,11,9,0.78) 26%, rgba(14,11,9,0.9) 60%, rgba(14,11,9,0.94) 100%)" }} />
        <div style={{ position: "absolute", left: SAFE.left, top: SAFE.top + 30 }}>
          <Overline t0={0} color={COLOR.crema} size={24}>
            Chronax · Historia y arqueología de México
          </Overline>
        </div>
        <div style={{ position: "absolute", left: SAFE.left, top: 1030 }}>
          <MaskTitle lines={["La pintura mural", "en Mesoamérica"]} t0={0} size={112} weight={600} />
          <div style={{ height: 12 }} />
          <MaskTitle lines={["un mundo de color"]} t0={0} size={70} italic weight={500} color={COLOR.ocreClaro} />
          <div style={{ height: 22 }} />
          <Rule t0={0} width={200} color={COLOR.hematita} thickness={5} />
          <div style={{ height: 22 }} />
          <div style={{ fontFamily: FONT.sans, fontWeight: 600, fontSize: 25, letterSpacing: "0.22em", color: COLOR.crema, textTransform: "uppercase" }}>Teotihuacán · Cacaxtla · Monte Albán</div>
          <div style={{ fontFamily: FONT.sans, fontWeight: 600, fontSize: 25, letterSpacing: "0.22em", color: COLOR.crema, textTransform: "uppercase", marginTop: 8 }}>El Tajín · Bonampak · Tulum</div>
        </div>
        {img ? <SourceTag img={img} t0={0} t1={99} y={1700} /> : null}
        <Grain opacity={0.08} />
      </AbsoluteFill>
    </SceneClock.Provider>
  );
};
