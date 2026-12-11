import {Config} from '@remotion/cli/config';

// En este entorno Remotion no puede descargar su navegador; se usa el chrome-headless-shell local.
// Fuera de él, deja la variable vacía y Remotion usará el suyo.
const localShell = process.env.REMOTION_CHROME ?? '/opt/pw-browsers/headless_shell_as_downloaded/chrome-headless-shell';
import {existsSync} from 'node:fs';
if (localShell && existsSync(localShell)) {
	Config.setBrowserExecutable(localShell);
}
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(95);
Config.setConcurrency(4);
Config.setChromiumOpenGlRenderer('swangle');
