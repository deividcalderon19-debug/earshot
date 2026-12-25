import {loadFont} from '@remotion/fonts';
import {staticFile} from 'remotion';

const faces: Array<[string, string, string, 'normal' | 'italic']> = [
	['Cormorant Garamond', 'cormorant-garamond-latin-500-normal.woff2', '500', 'normal'],
	['Cormorant Garamond', 'cormorant-garamond-latin-600-normal.woff2', '600', 'normal'],
	['Cormorant Garamond', 'cormorant-garamond-latin-700-normal.woff2', '700', 'normal'],
	['Cormorant Garamond', 'cormorant-garamond-latin-500-italic.woff2', '500', 'italic'],
	['Cormorant Garamond', 'cormorant-garamond-latin-600-italic.woff2', '600', 'italic'],
	['Inter', 'inter-latin-400-normal.woff2', '400', 'normal'],
	['Inter', 'inter-latin-500-normal.woff2', '500', 'normal'],
	['Inter', 'inter-latin-600-normal.woff2', '600', 'normal'],
	['Inter', 'inter-latin-700-normal.woff2', '700', 'normal'],
	['IBM Plex Mono', 'ibm-plex-mono-latin-400-normal.woff2', '400', 'normal'],
	['IBM Plex Mono', 'ibm-plex-mono-latin-500-normal.woff2', '500', 'normal'],
];

let started = false;
export const loadFonts = () => {
	if (started) return;
	started = true;
	for (const [family, file, weight, style] of faces) {
		loadFont({family, url: staticFile(`fonts/${file}`), weight, style});
	}
};
