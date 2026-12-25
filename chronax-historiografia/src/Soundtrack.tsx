import React from 'react';
import {Audio, staticFile} from 'remotion';

/** Pista única: narración, música y efectos ya mezclados por tools/mezcla.py. */
export const Soundtrack: React.FC = () => <Audio src={staticFile('audio/mezcla.flac')} />;
