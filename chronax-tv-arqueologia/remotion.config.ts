import { existsSync } from "node:fs";
import { Config } from "@remotion/cli/config";

// Si el entorno no puede descargar el navegador de Remotion, se usa uno local indicado en REMOTION_CHROME.
const local = process.env.REMOTION_CHROME ?? "/opt/pw-browsers/headless_shell_as_downloaded/chrome-headless-shell";
if (existsSync(local)) Config.setBrowserExecutable(local);
Config.setChromiumOpenGlRenderer("swangle");       // con GPU conviene «angle»
Config.setVideoImageFormat("jpeg");
Config.setJpegQuality(95);
Config.setDelayRenderTimeoutInMilliseconds(180000);
