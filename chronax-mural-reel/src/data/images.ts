// Registro de imágenes generado por tools/build_registry.py: dimensiones, tipo de documento y crédito.
import registry from "./images.json";

export type ImageKind = "original" | "sitio" | "museo" | "replica" | "reconstruccion" | "maqueta" | "esquema";

export type ImageInfo = {
  key: string;
  src: string;
  w: number;
  h: number;
  kind: ImageKind;
  title: string;
  credit: string;
  license: string;
  author: string;
  source: string | null;
  date: string | null;
};

const isKind = (k: string): k is ImageKind => ["original", "sitio", "museo", "replica", "reconstruccion", "maqueta", "esquema"].includes(k);

const all: Record<string, ImageInfo> = {};
for (const [key, v] of Object.entries(registry)) {
  if (isKind(v.kind)) all[key] = { ...v, kind: v.kind, source: v.source ?? null, date: v.date ?? null };
}

/** Primera imagen disponible de la lista (las descargas pueden faltar). */
export const pick = (...keys: string[]): ImageInfo | undefined => keys.map((k) => all[k]).find(Boolean);
export const IMAGES = all;

/** Nombre del sitio: primer tramo del título ("Bonampak, Estructura 1…" → "Bonampak"). */
export const siteOf = (img: ImageInfo): string => {
  const head = img.title.split(/[,·:]/)[0].trim();
  return /^Mural teotihuacano/.test(head) ? "Teotihuacán" : head;
};
