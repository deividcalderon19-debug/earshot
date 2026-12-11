// Escena 1. Las ciudades que perdieron su color: piedra hoy → color documentado (réplica de museo).
import React from "react";
import { AbsoluteFill } from "remotion";
import { pick } from "../data/images";
import { ReadingShade } from "../components/Grain";
import { MaskTitle, Overline, Rule } from "../components/Text";
import { Photo } from "../components/Photo";
import { PigmentReveal } from "../components/Pigment";
import { SourceTag } from "../components/SourceTag";
import { ramp } from "../components/anim";
import { COLOR, EASE, SAFE } from "../theme";
import { sceneById, sceneLength, useSceneTime, wordAt } from "../timing";

const S = sceneById("s01");

export const S01Color: React.FC = () => {
  const t = useSceneTime();
  // primero la piedra de El Tajín; después, la escalinata del templo cuya réplica a color se revela
  const stone = pick("el-tajn-pirmide-de-los-nichos", "detail-of-stairs-and-tlalocs-at-the-temple-of-the-feathered-serpent");
  const stairs = pick("detail-of-stairs-and-tlalocs-at-the-temple-of-the-feathered-serpent");
  const stone2 = stairs && stairs.key !== stone?.key ? stairs : undefined;
  // Si no hay réplica a color del mismo edificio se muestra pintura teotihuacana real, nunca un coloreado inventado
  const color = pick("teotihuacan-temple-of-quetzalcoatl-in-original-colors-replica", "replica-of-the-temple-of-quetzalcoatl-teotihuacan-national-museum-of-anthropology-mexico-2024", "met-teotihuacan-mural-2012-517-1");
  const len = sceneLength(S);
  const tStone2 = stone2 ? wordAt(S, "grandes") - 0.25 : 99;
  const tColor = wordAt(S, "Sin") + 0.1;
  const tClaim = wordAt(S, "transformaban") - 0.3;
  const reveal = ramp(t, tColor, 1.9, EASE.inOut);
  return (
    <AbsoluteFill>
      {stone ? (
        <Photo img={stone} keys={[{ t: 0, v: [0.5, 0.45, 1.0] }, { t: tStone2 + 1, v: [0.5, 0.4, 1.12] }]} imgStyle={{ filter: "saturate(0.85) contrast(1.05)" }} />
      ) : null}
      {stone2 && t >= tStone2 - 0.1 ? (
        <PigmentReveal progress={ramp(t, tStone2, 0.8, EASE.inOut)} growth="tex/growth_d.png" rim={COLOR.piedra}>
          <Photo img={stone2} keys={[{ t: tStone2, v: [0.62, 0.62, 1.04] }, { t: tColor + 1.5, v: [0.5, 0.42, 1.2] }]} imgStyle={{ filter: "saturate(0.85)" }} />
        </PigmentReveal>
      ) : null}
      {color && t >= tColor - 0.05 ? (
        <PigmentReveal progress={reveal} growth="tex/growth_a.png" rim={COLOR.hematita} rimWidth={0.09} soft={12}>
          <Photo img={color} keys={[{ t: tColor, v: [0.62, 0.6, 1.3] }, { t: len + 0.5, v: [0.52, 0.55, 1.08] }]} />
        </PigmentReveal>
      ) : null}
      <ReadingShade top={0.78} bottom={0.72} />

      {/* Título del reel */}
      <div style={{ position: "absolute", left: SAFE.left, top: SAFE.top + 10 }}>
        <Overline t0={0.15} t1={tColor - 0.2} color={COLOR.ocreClaro}>
          Chronax · Pintura mural
        </Overline>
        <div style={{ height: 18 }} />
        <MaskTitle lines={["La pintura mural", "en Mesoamérica"]} t0={0.3} t1={tColor - 0.1} size={98} weight={600} />
        <div style={{ height: 10 }} />
        <MaskTitle lines={["un mundo de color"]} t0={0.75} t1={tColor - 0.1} size={58} italic weight={500} color={COLOR.ocreClaro} />
      </div>

      {/* Afirmación de la escena */}
      <div style={{ position: "absolute", left: SAFE.left, top: SAFE.top + 30 }}>
        <MaskTitle lines={["MESOAMÉRICA ERA"]} t0={tClaim} size={84} weight={700} tracking="0.05em" />
        <MaskTitle lines={["UN MUNDO DE COLOR"]} t0={tClaim + 0.18} size={84} weight={700} tracking="0.05em" color={COLOR.ocreClaro} />
        <div style={{ height: 22 }} />
        <Rule t0={tClaim + 0.4} width={180} color={COLOR.hematita} thickness={4} />
      </div>

      {stone ? <SourceTag img={stone} t0={1.0} t1={stone2 ? tStone2 + 0.3 : tColor + 0.6} /> : null}
      {stone2 ? <SourceTag img={stone2} t0={tStone2 + 0.5} t1={tColor + 0.6} /> : null}
      {color ? <SourceTag img={color} t0={tColor + 1.2} t1={len + 0.4} /> : null}
    </AbsoluteFill>
  );
};
