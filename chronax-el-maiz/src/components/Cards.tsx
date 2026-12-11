import React from 'react';
import {Img, staticFile} from 'remotion';
import {C} from '../theme';
import {tornPolygon} from './Editorial';

/** Fotografía montada como pieza de collage: papel crema, borde rasgado opcional y sombra suave. */
export const PhotoCard: React.FC<{
	src: string;
	w: number;
	h: number;
	x: number;
	y: number;
	rot?: number;
	scale?: number;
	opacity?: number;
	torn?: number; // semilla del rasgado (0 = sin rasgar)
	border?: number;
	zoom?: number; // zoom interno (Ken Burns)
	focus?: [number, number]; // punto focal en % para el zoom
	style?: React.CSSProperties;
}> = ({src, w, h, x, y, rot = 0, scale = 1, opacity = 1, torn = 0, border = 14, zoom = 1, focus = [50, 50], style}) => (
	<div
		style={{
			position: 'absolute',
			left: x - w / 2,
			top: y - h / 2,
			width: w,
			height: h,
			transform: `rotate(${rot}deg) scale(${scale})`,
			opacity,
			filter: 'drop-shadow(0 18px 26px rgba(0,0,0,0.45)) drop-shadow(0 3px 5px rgba(0,0,0,0.35))',
			...style,
		}}
	>
		<div
			style={{
				position: 'absolute',
				inset: 0,
				background: C.crema,
				clipPath: torn ? tornPolygon(torn, 1.6, 30) : undefined,
				backgroundImage: `url(${staticFile('tex/papel.jpg')})`,
				backgroundSize: 'cover',
			}}
		>
			<div style={{position: 'absolute', inset: border, overflow: 'hidden', background: C.obsidiana}}>
				<Img
					src={staticFile(src)}
					style={{
						width: '100%',
						height: '100%',
						objectFit: 'cover',
						transform: `scale(${zoom})`,
						transformOrigin: `${focus[0]}% ${focus[1]}%`,
					}}
				/>
			</div>
		</div>
	</div>
);

/** Objeto recortado (silueta) con sombra de contacto. */
export const Cutout: React.FC<{
	src: string;
	h: number;
	x: number;
	y: number; // base del objeto
	rot?: number;
	scale?: number;
	opacity?: number;
	shadow?: number;
	light?: number; // 0..1 brillo
	style?: React.CSSProperties;
}> = ({src, h, x, y, rot = 0, scale = 1, opacity = 1, shadow = 0.55, light = 1, style}) => (
	<div
		style={{
			position: 'absolute',
			left: x,
			top: y,
			height: h,
			transform: `translate(-50%, -100%) rotate(${rot}deg) scale(${scale})`,
			transformOrigin: '50% 100%',
			opacity,
			...style,
		}}
	>
		<Img
			src={staticFile(src)}
			style={{
				height: h,
				width: 'auto',
				display: 'block',
				filter: `drop-shadow(0 26px 30px rgba(0,0,0,${shadow})) brightness(${light})`,
			}}
		/>
	</div>
);
