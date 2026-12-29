// Lienzo del mundo 3D y, encima, los rótulos que siguen a puntos del espacio.
import React, { useEffect, useRef } from "react";
import { AbsoluteFill, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { fuentes } from "../fuentes";
import { fijaRutas } from "../mundo/recursos";
import { Escenario } from "../mundo/escenario";
import { rotula } from "./rotulos";
import { Velo } from "./Subtitulos";
import { FPS, H, W } from "../theme";

fijaRutas((r) => staticFile(r));
const ESCALA = Number(process.env.REMOTION_ESCALA ?? 1), MUESTRAS = Number(process.env.REMOTION_MSAA ?? 4);

export const Mundo: React.FC<{ rotulos?: boolean; fijo?: number }> = ({ rotulos = true, fijo }) => {
  const actual = useCurrentFrame(), cuadro = fijo ?? actual; const gl = useRef<HTMLCanvasElement>(null), txt = useRef<HTMLCanvasElement>(null), esc = useRef<Escenario | null>(null), turno = useRef<Promise<void>>(Promise.resolve());
  useEffect(() => {
    const h = delayRender(`Cuadro 3D ${cuadro}`, { timeoutInMilliseconds: 180000 }); const t = cuadro / FPS;
    turno.current = turno.current.then(async () => {
      const lienzo = gl.current; if (!lienzo) return; esc.current ??= new Escenario(lienzo, W, H, ESCALA, MUESTRAS); await Promise.all([esc.current.prepara(t), fuentes]);
      const vs = esc.current.dibuja(t, cuadro); const c = txt.current?.getContext("2d"); if (c) { c.clearRect(0, 0, W, H); if (rotulos) rotula(c, vs); }
    }).then(() => continueRender(h), (e: unknown) => { console.error(e); throw e; });
  }, [cuadro, rotulos]);
  useEffect(() => () => { esc.current?.libera(); esc.current = null; }, []);
  return <AbsoluteFill style={{ backgroundColor: "#07090a" }}><canvas ref={gl} width={W} height={H} style={{ position: "absolute", width: W, height: H }} />{rotulos && fijo === undefined && <Velo />}<canvas ref={txt} width={W} height={H} style={{ position: "absolute" }} /></AbsoluteFill>;
};
