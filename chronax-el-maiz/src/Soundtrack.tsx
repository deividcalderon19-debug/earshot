import React from 'react';
import {Audio, staticFile} from 'remotion';

/** Pista única: narración, música y efectos ya mezclados y normalizados por tools/mezcla.py (-14 LUFS). */
export const Soundtrack: React.FC = () => <Audio src={staticFile('audio/mezcla.flac')} />;
