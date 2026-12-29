import React from "react"; import { AbsoluteFill, Audio, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from "remotion"; import { TL, TOMAS, Toma } from "./lib/tiempo"; import { C, FPS } from "./theme";
import { Dial } from "./ui/Dial"; import { AvisoLidar, Frases, Rotulos, Subtitulos, Velo } from "./ui/Textos"; import { Ceramica, Cierre, Contador, Espectro, Isotopos, Juego, Parentesco, Titulo } from "./ui/Especiales";
const PROPIAS: Record<string, React.FC> = { ceramica: Ceramica, isotopos: Isotopos };
/** Cuadros de fundido con que entra cada toma: largos al cambiar de escena, mínimos en los cortes rápidos. */
const funde = (T: Toma, A?: Toma) => !A ? 0 : A.escena !== T.escena ? 12 : ["centro", "occidente", "norte", "valeriana", "excava", "antes"].includes(T.id) ? 3 : T.id === "titulo" ? 10 : 6;
const q = (s: number) => Math.round(s * FPS);
const Capa: React.FC<{ n: number; children: React.ReactNode }> = ({ n, children }) => { const f = useCurrentFrame(); return <AbsoluteFill style={{ opacity: n ? interpolate(f, [0, n], [0, 1], { extrapolateRight: "clamp" }) : 1 }}>{children}</AbsoluteFill>; };
export const Documental: React.FC<{ audio?: boolean }> = ({ audio = true }) => (
  <AbsoluteFill style={{ backgroundColor: C.noche }}>
    {TOMAS.map((T, i) => { const sig = TOMAS[i + 1], cola = sig ? funde(sig, T) + 1 : 0, P = PROPIAS[T.id], de = q(T.ini), n = Math.min(q(T.clip) - 1, q(T.fin) - de + cola); return <Sequence key={T.id} from={de} durationInFrames={i === TOMAS.length - 1 ? TL.cuadros - de : n} name={T.id}><Capa n={funde(T, TOMAS[i - 1])}>{P ? <Sequence from={-de} layout="none"><P /></Sequence> : <OffthreadVideo src={staticFile(`clips/${T.id}.mp4`)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />}</Capa></Sequence>; })}
    <Velo /><Parentesco /><Espectro /><Juego /><Frases /><AvisoLidar /><Contador /><Titulo /><Rotulos /><Dial /><Subtitulos /><Cierre />
    {audio && <Audio src={staticFile("audio/mezcla.flac")} />}
  </AbsoluteFill>);
