import * as THREE from 'three';
import type {Camara, V3} from '../three/motor';

/** Devuelve una función que lleva puntos del mundo a píxeles del cuadro con la cámara de la toma. */
export const proyector = (k: Camara, w = 1080, h = 1920) => {
	const cam = new THREE.PerspectiveCamera(k.fov, w / h, 0.05, 400);
	cam.position.set(...k.p);
	cam.lookAt(...k.m);
	if (k.rol) cam.rotateZ(k.rol);
	cam.updateMatrixWorld();
	cam.updateProjectionMatrix();
	return (q: V3): [number, number] => {
		const v = new THREE.Vector3(...q).project(cam);
		return [(v.x * 0.5 + 0.5) * w, (0.5 - v.y * 0.5) * h];
	};
};
