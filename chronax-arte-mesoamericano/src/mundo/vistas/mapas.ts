import { dice, esc } from "../../lib/tiempo";
import { COL } from "../util";
import { vistaMapa } from "../mapa";

const e = (id: string) => esc(id);
export const mapaOlmeca = () => { const t0 = dice("s2", "Posteriormente"); return vistaMapa({
  puntos: [{ id: "treszapotes", t: t0 + 0.25, lado: "centro", dy: 74, tam: 0.42 }, { id: "sanlorenzo", t: t0 + 0.6, lado: "centro", dy: 74, tam: 0.42 }, { id: "laventa", t: t0 + 0.95, lado: "centro", dy: 74, tam: 0.42 }],
  camara: [{ t: t0 - 0.7, en: [-96.4, 18.6], dist: 11, incl: 58, azim: -14 }, { t: t0 + 1.2, en: [-94.75, 18.0], dist: 6.6, incl: 47, azim: -4 }, { t: t0 + 2.6, en: [-94.7, 17.98], dist: 5.7, incl: 42, azim: 5 }] }); };

export const mapaClasico = () => { const a = e("s3").ini; return vistaMapa({
  puntos: [{ id: "teotihuacan", t: a + 0.35, lado: "izq", dy: -16 }, { id: "tajin", t: a + 0.75, lado: "der", dy: -14 }, { id: "montealban", t: a + 1.15, lado: "izq", dy: 22 }, { id: "palenque", t: a + 1.6, lado: "centro", dy: 62 }, { id: "tikal", t: a + 2.0, lado: "centro", dy: -46 }],
  camara: [{ t: a - 0.4, en: [-97.6, 19.2], dist: 13, incl: 60, azim: -12 }, { t: a + 1.7, en: [-94.6, 18.6], dist: 24, incl: 52, azim: 24 }, { t: a + 3.6, en: [-93.9, 18.5], dist: 26, incl: 47, azim: 37 }] }); };

export const mapaVinculos = () => { const a = dice("s3", "aunque"); return vistaMapa({
  puntos: [{ id: "teotihuacan", t: 0, lado: "izq", dy: -16 }, { id: "tajin", t: 0, lado: "der", dy: -14 }, { id: "montealban", t: 0, lado: "izq", dy: 22 }, { id: "palenque", t: 0, lado: "centro", dy: 62 }, { id: "tikal", t: 0, lado: "centro", dy: -46 }],
  arcos: [{ a: "teotihuacan", b: "montealban", t: a + 0.3 }, { a: "teotihuacan", b: "tajin", t: a + 0.7, dur: 0.8 }, { a: "teotihuacan", b: "tikal", t: a + 1.0, dur: 1.5, color: COL.jadeClaro }, { a: "palenque", b: "tikal", t: a + 2.0, dur: 0.8, color: COL.jadeClaro }],
  camara: [{ t: a - 0.4, en: [-94.2, 18.4], dist: 25, incl: 38, azim: 54 }, { t: a + 4.2, en: [-93.95, 18.5], dist: 25, incl: 46, azim: 35 }] }); };

export const mapaEpiclasico = () => { const a = e("s5").ini; return vistaMapa({
  puntos: [{ id: "teotihuacan", t: a - 0.5, lado: "der", dy: -20, apaga: dice("s5", "declive") - 0.1, color: COL.terracota }, { id: "tula", t: a + 1.0, lado: "der", dy: -34 }, { id: "cacaxtla", t: a + 1.2, lado: "der", dy: 4 }, { id: "xochicalco", t: a + 1.4, lado: "centro", dy: 62 }, { id: "chichen", t: a + 1.65, lado: "centro", dy: -46 }],
  camara: [{ t: a - 0.4, en: [-98.85, 19.35], dist: 7, incl: 56, azim: -6 }, { t: a + 0.8, en: [-98.3, 19.4], dist: 9, incl: 52, azim: 2 }, { t: a + 2.1, en: [-93.9, 19.4], dist: 27.5, incl: 46, azim: 30 }, { t: a + 4, en: [-93.9, 19.4], dist: 28.5, incl: 45, azim: 33 }] }); };

export const mapaRedes = () => { const a = dice("s6", "cuyos"); return vistaMapa({
  puntos: [{ id: "cholula", t: a - 1, lado: "der", dy: -18 }, { id: "mixteca", t: a - 0.6, lado: "izq", dy: 24 }, { id: "tenochtitlan", t: a - 0.2, lado: "izq", dy: -20 }, { id: "tajin", t: a, mudo: true, color: COL.jadeClaro, tam: 0.7 }, { id: "palenque", t: a + 1.6, mudo: true, color: COL.jadeClaro, tam: 0.7 }, { id: "chichen", t: a + 2, mudo: true, color: COL.jadeClaro, tam: 0.7 }],
  arcos: [{ a: "cholula", b: "mixteca", t: a - 0.4, dur: 0.8 }, { a: "cholula", b: "tenochtitlan", t: a, dur: 0.6 }, { a: "cholula", b: "tajin", t: a + 0.3, dur: 0.8, color: COL.jadeClaro }, { a: "mixteca", b: "tenochtitlan", t: a + 0.6, dur: 1, alto: 0.45 }, { a: "mixteca", b: "palenque", t: a + 0.9, dur: 1.3, color: COL.jadeClaro }, { a: "palenque", b: "chichen", t: a + 2, dur: 1, color: COL.jadeClaro }],
  camara: [{ t: a - 0.5, en: [-98.3, 18.4], dist: 9.6, incl: 46, azim: -12 }, { t: a + 2, en: [-96.6, 18.6], dist: 17.5, incl: 48, azim: 14 }, { t: a + 5, en: [-94.5, 19.1], dist: 27, incl: 46, azim: 33 }] }); };
