/** Lista de tomas del documental. Cada toma empieza en un segundo de su escena o en la palabra que la motiva y dura hasta la siguiente. */
import {TL, escena, palabra} from './lib/timeline';
import {MAPAS} from './mapas';
import fotos from './data/fotos.json';

export type Ced = {t: string; s?: string; hip?: string | true; der?: boolean; arriba?: boolean};
export type Trans = 'fundido' | 'barrido' | 'iris' | 'zoom' | 'tinta' | 'cortina' | 'corte';
type Cuando = number | string | [string, number];
type Fx = Record<string, unknown>;
type Comun = {en: Cuando; tr?: Trans; ced?: Ced; doc?: string; d?: Record<string, unknown>};
type DeToma = Comun & {toma: string; u?: [number, number]; fx?: Fx; sujeto?: string};
type DeFoto = Comun & {foto: string; estilo?: 'plena' | 'vitrina' | 'mesa'; enc?: number[]; amp?: number; mono?: number; vin?: number};
type DeMapa = Comun & {mapa: string};
type DeDoc = Comun & {doc: string};
type Entrada = DeToma | DeFoto | DeMapa | DeDoc;

const HIP = 'Reconstrucción hipotética';
const H = (t: string, s?: string, x: Partial<Ced> = {}): Ced => ({t, s, hip: true, ...x});
const F = (t: string, s?: string, x: Partial<Ced> = {}): Ced => ({t, s, ...x});
/** niebla de cada clima, para que ninguna reconstrucción se vea recortada contra el fondo */
const CALIDA: Fx = {fcol: '#E2CFA8', niebla0: 240, niebla: 4200, fluz: 1.0, polvo: 60};
const HUMEDA: Fx = {fcol: '#CBD5CC', niebla0: 220, niebla: 3800, fluz: 1.0, polvo: 40};

export const HISTORIA: Record<string, {fecha: string; tomas: Entrada[]}> = {
	e01: {fecha: 'Poblamiento y primeras aldeas', tomas: [
		{en: 0, mapa: 'beringia', ced: F('Beringia y el poblamiento de América', 'Fechas y rutas siguen en debate', {arriba: true})},
		{en: 'Durante', toma: 'origenes', u: [0, 0.42], tr: 'zoom', fx: {...CALIDA, paso: {modo: 'radio', c: [0, 0], r: [0, 200], t0: 2, t1: 3}, humo: [[3, 2, 0.6, 0.5]], aves: 7}, ced: H('Cazadores-recolectores', 'Cuenca de México, final de la Edad de Hielo')},
		{en: 'recolección', foto: 'tequixquiac', estilo: 'vitrina', tr: 'fundido', ced: F('Punta tipo Clovis', 'Pieza de Utah; el mismo tipo se halló en Sonora')},
		{en: 'domesticar', toma: 'maiz', tr: 'fundido', fx: {polvo: 90, vin: 0.3}, doc: 'maiz', ced: H('Del teocintle al maíz', 'Miles de años de selección')},
		{en: 'establecimiento', toma: 'origenes', u: [0.4, 1], tr: 'barrido', fx: {...CALIDA, paso: {modo: 'radio', c: [0, 0], r: [2, 150], t0: 0.02, t1: 0.42, borde: 3}, humo: [[3, 2, 0.6, 0.5]], aves: 5}, ced: H('De campamento a aldea agrícola', 'Preclásico temprano')},
		{en: 'cerámica', doc: 'piezas', d: {p: [{f: '316301', t: 'Tecomate', s: 'Olmeca, 1250-800 a. C.'}, {f: '312156', t: 'Plato inciso', s: 'Olmeca, siglos IX-VI a. C.'}], pie: 'The Metropolitan Museum of Art, CC0'}, tr: 'cortina'},
		{en: ['Así', 0], mapa: 'mesoamerica', tr: 'fundido', ced: F('Mesoamérica', 'Área cultural, no un país: sus límites cambiaron con el tiempo', {arriba: true})},
	]},
	e02: {fecha: '1200-400 a. C.', tomas: [
		{en: 0, mapa: 'olmeca', ced: F('Redes de intercambio olmecas', 'Rutas esquemáticas', {arriba: true})},
		{en: ['extraordinaria', 0], toma: 'cabeza', tr: 'zoom', fx: {polvo: 80}, ced: F('Cabeza colosal olmeca', 'Escaneo 3D de rmark, CC BY 4.0')},
		{en: ['Venta', 0], toma: 'laventa', tr: 'barrido', fx: {...HUMEDA, agua: 0, agua_esc: 22, aves: 9, humo: [[-60, 120, 4, 2]]}, ced: H('La Venta, Tabasco', 'Hacia 900-400 a. C.')},
		{en: ['grandes', 0], foto: 'laventa_foto', estilo: 'plena', tr: 'fundido', ced: F('La Venta: gran construcción de tierra', 'Fotografía actual')},
		{en: ['Mientras', 0], toma: 'cuicuilco', tr: 'tinta', fx: {...HUMEDA, agua: 0, agua_esc: 22, aves: 8, humo: [[30, -40, 3, 1.6]]}, ced: H('Cuicuilco', 'Basamento circular, sur de la Cuenca de México')},
	]},
	e03: {fecha: '200-900 d. C.', tomas: [
		{en: 0, mapa: 'clasico', ced: F('Regiones del Clásico', 'Áreas de interacción aproximadas', {arriba: true})},
		{en: ['Teotihuacan', 0], toma: 'teo_aerea', tr: 'zoom', fx: {...CALIDA, niebla: 5200, aves: 6, humo: [[300, 260, 6, 5], [-420, 700, 6, 6]]}, ced: H('Teotihuacan', 'Edificios estucados y pintados, siglos III-VI')},
		{en: ['talleres', 0], toma: 'teo_calzada', tr: 'barrido', fx: {...CALIDA, niebla: 3600, aves: 4}, ced: H('Calzada de los Muertos', 'Al fondo, la Pirámide de la Luna')},
		{en: ['Oaxaca', 0], toma: 'montealban', tr: 'cortina', fx: {...CALIDA, niebla: 3400, aves: 7}, ced: H('Monte Albán', 'Gran Plaza zapoteca')},
		{en: ['área', 0], mapa: 'maya', tr: 'fundido'},
		{en: ['registraron', 0], doc: 'glifos', tr: 'iris', ced: F('Escritura jeroglífica maya', 'Se lee por pares de columnas')},
		{en: ['acontecimientos', 0], foto: 'bonampak', estilo: 'plena', tr: 'fundido', ced: F('Murales de Bonampak, Chiapas', 'Músicos, finales del siglo VIII')},
	]},
	e04: {fecha: '300 a. C.-450 d. C.', tomas: [
		{en: 0, mapa: 'occidente', ced: F('Occidente de México', undefined, {arriba: true})},
		{en: ['tumbas', 0], toma: 'tumba', tr: 'barrido', fx: {polvo: 90}, ced: H('Tumba de tiro en corte', 'Tiro vertical, cámaras y ofrenda')},
		{en: ['cerámica', 0], foto: 'colima_perro', estilo: 'vitrina', tr: 'fundido', ced: F('Perro de cerámica', 'Colima, tradición de las tumbas de tiro')},
		{en: ['cotidianas', 0], doc: 'piezas', d: {fotos: [{f: 'casa_nayarit', t: 'Casa con figuras', s: 'Nayarit'}, {f: 'ameca', t: 'Figura estilo Ameca', s: 'Jalisco'}]}, tr: 'cortina'},
		{en: ['musicales', 0], toma: 'guachimontones', tr: 'zoom', fx: {...HUMEDA, aves: 8, humo: [[60, 60, 3, 2], [-90, 30, 3, 2]]}, ced: H('Los Guachimontones, Teuchitlán', 'Arquitectura circular, Jalisco')},
	]},
	e05: {fecha: 'Siglos VII-X', tomas: [
		{en: 0, doc: 'siglos', ced: F('Entre el Clásico y el Posclásico', 'Apogeo aproximado de cada centro', {arriba: true})},
		{en: ['caída', 0], mapa: 'reorganiza', tr: 'fundido', ced: F('Cambian los centros, no los pueblos', 'Los pueblos mayas permanecen hasta hoy', {arriba: true})},
		{en: ['Ciudades', 1], foto: 'cacaxtla', estilo: 'plena', tr: 'zoom', ced: F('Murales de Cacaxtla, Tlaxcala', 'Hacia 650-900')},
		{en: ['Xochicalco', 0], toma: 'xochicalco', tr: 'barrido', fx: {...CALIDA, niebla: 2600, aves: 6}, ced: H('Xochicalco, Morelos', 'Templo de las Serpientes Emplumadas')},
		{en: ['adquirieron', 0], toma: 'tula', tr: 'tinta', fx: {...CALIDA, niebla: 2600, paso: {modo: 'altura', z: [18, 4], t0: 0.5, t1: 0.86, borde: 1.2}, aves: 5}, ced: H('Tula y sus atlantes', 'Del edificio techado a los restos actuales')},
		{en: ['comerciales', 0], toma: 'xochicalco_aerea', tr: 'fundido', fx: {...CALIDA, niebla: 3600, aves: 7}, ced: H('Xochicalco', 'Ciudad en terrazas')},
	]},
	e06: {fecha: '900-1521', tomas: [
		{en: 0, mapa: 'posclasico', ced: F('Poderes regionales del Posclásico', 'Áreas aproximadas', {arriba: true})},
		{en: ['Chichén', 0], toma: 'chichen', tr: 'zoom', fx: {...HUMEDA, niebla: 2800, aves: 8}, ced: H('Chichén Itzá, Yucatán', 'El Castillo')},
		{en: ['purépechas', 0], toma: 'yacatas', tr: 'barrido', fx: {...HUMEDA, agua: -30, agua_esc: 18, paso: {modo: 'altura', z: [0, 60], t0: 0.12, t1: 0.62, borde: 1.6, trazo: 1}, aves: 9, humo: [[40, -30, 8, 2]]}, ced: H('Yácatas de Tzintzuntzan', 'Al fondo, el lago de Pátzcuaro')},
		{en: ['Oaxaca', 0], toma: 'mitla', tr: 'cortina', fx: {...CALIDA, polvo: 70}, ced: H('Mitla, Oaxaca', 'Mosaico de grecas en piedra')},
		{en: ['elaborados', 0], foto: 'mitla_foto', estilo: 'plena', tr: 'fundido', enc: [0.36, 0.4, 1.05, 0.3, 0.42, 1.6], ced: F('Grecas de Mitla', 'Fotografía actual')},
	]},
	e07: {fecha: '1325-1521', tomas: [
		{en: 0, toma: 'tenochtitlan', tr: 'zoom', fx: {...CALIDA, niebla: 11000, niebla0: 700, agua: 0, agua_esc: 34, aves: 8, humo: [[60, 0, 40, 4], [900, -300, 6, 8], [-700, 500, 6, 8]]}, ced: H('México-Tenochtitlan', 'Hacia 1519. Al fondo, el dique de Nezahualcóyotl')},
		{en: ['lacustre', 0], toma: 'chinampas', tr: 'fundido', fx: {...HUMEDA, agua: 0, agua_esc: 5, aves: 6}, doc: 'chinampa', ced: H('Chinampas', 'Parcelas de cultivo ganadas al lago')},
		{en: ['calzadas', 0], toma: 'mercado', tr: 'barrido', fx: {...CALIDA, niebla: 1500, polvo: 90}, ced: H('Mercado de Tlatelolco')},
		{en: ['poder', 0], toma: 'templo_mayor', tr: 'cortina', fx: {...CALIDA, niebla: 2600, humo: [[0, -6, 32, 1.2], [0, 6, 32, 1.2]], aves: 5}, ced: H('Templo Mayor', 'Adoratorios de Tláloc y Huitzilopochtli')},
		{en: ['tributario', 0], foto: 'mendocino_tributo', estilo: 'plena', tr: 'fundido', vin: 0.2, ced: F('Matrícula de tributos en el Códice Mendoza', 'Hacia 1541, Biblioteca Bodleiana')},
		{en: ['Sin', 0], mapa: 'tributo', tr: 'fundido', ced: F('Triple Alianza, señoríos y Estado purépecha', 'Hacia 1519, límites aproximados', {arriba: true})},
		{en: ['independientes', 0], doc: 'piedras', tr: 'iris', d: {fotos: [{f: 'piedra_sol', t: 'Piedra del Sol', s: 'Fotografía de 1915'}, {f: 'coyolxauhqui', t: 'Coyolxauhqui', s: 'Templo Mayor, hallada en 1978'}]}},
	]},
	e08: {fecha: '1488-1518', tomas: [
		{en: 0, toma: 'barco', tr: 'zoom', fx: {fcol: '#E7CFAE', niebla0: 60, niebla: 900, agua: 0, agua_tol: 1.4, agua_esc: 7, aves: 7}, ced: H('Nao de fines del siglo XV')},
		{en: ['Portugal', 0], mapa: 'exploraciones', tr: 'iris', ced: F('Rutas portuguesas y castellanas', 'Trazos simplificados', {arriba: true})},
		{en: ['Colón', 0], foto: 'colon', estilo: 'vitrina', tr: 'fundido', ced: F('Supuesto retrato de Cristóbal Colón', 'Sebastiano del Piombo, 1519')},
		{en: ['1492', 0], foto: 'lacosa', estilo: 'plena', tr: 'cortina', enc: [0.22, 0.5, 1, 0.34, 0.5, 1.25], ced: F('Carta de Juan de la Cosa', '1500, Museo Naval de Madrid')},
		{en: ['costas', 1], mapa: 'caribe', tr: 'zoom', ced: F('Expediciones desde Cuba', '1517 y 1518', {arriba: true})},
	]},
	e09: {fecha: '1519-1521', tomas: [
		{en: 0, foto: 'cortes', estilo: 'vitrina', ced: F('Hernán Cortés', 'José Salomé Pina, hacia 1879')},
		{en: ['rivalidades', 0], mapa: 'alianzas', tr: 'zoom', ced: F('Poderes y alianzas indígenas', 'Ruta de 1519', {arriba: true})},
		{en: ['tlaxcaltecas', 0], foto: 'lienzo', estilo: 'plena', tr: 'fundido', enc: [0.25, 0.45, 1.02, 0.6, 0.45, 1.02], ced: F('Cortés y Malintzin', 'Lámina del Lienzo de Tlaxcala')},
		{en: ['derrota', 0], foto: 'moctezuma', estilo: 'vitrina', tr: 'fundido', ced: F('Moctezuma Xocoyotzin', 'Códice Florentino, libro IX, siglo XVI')},
		{en: ['epidemias', 0], foto: 'viruela', estilo: 'mesa', tr: 'tinta', ced: F('Enfermos de viruela', 'Códice Florentino, libro XII')},
		{en: ['1521', 0], foto: 'conquista_pintura', estilo: 'vitrina', tr: 'fundido', ced: F('Conquista de Tenochtitlan', 'Óleo anónimo, segunda mitad del siglo XVII')},
		{en: ['marcó', 0], toma: 'conquista', tr: 'zoom', fx: {...CALIDA, niebla: 3600, paso: {modo: 'x', dir: [1, 0], r: [-520, 520], t0: 0.1, t1: 0.72, borde: 16}, humo: [[60, 40, 20, 5], [-120, -80, 10, 5]], aves: 5}, ced: H('De Tenochtitlan a la ciudad colonial', 'Traza española sobre la ciudad mexica')},
	]},
	e10: {fecha: '1524-1590', tomas: [
		{en: 0, mapa: 'conventos', ced: F('Primeros centros de evangelización', undefined, {arriba: true})},
		{en: ['dominicos', 0], toma: 'convento', tr: 'zoom', fx: {...HUMEDA, niebla: 1500, niebla0: 100, aves: 8}, ced: H('Convento del siglo XVI', 'Templo, atrio, cruz y capilla posa')},
		{en: ['escuelas', 0], foto: 'valades', estilo: 'mesa', tr: 'cortina', ced: F('Enseñanza con imágenes', 'Diego Valadés, Rhetorica christiana, 1579')},
		{en: ['lenguas', 0], doc: 'florentino', tr: 'fundido', ced: F('Códice Florentino', 'Náhuatl y español, equipo de Sahagún, siglo XVI')},
		{en: ['persecución', 0], foto: 'destruccion', estilo: 'mesa', tr: 'tinta', ced: F('Quema de imágenes y ropas rituales', 'Descripción de Tlaxcala, hacia 1585')},
	]},
	e11: {fecha: '1530-1598', tomas: [
		{en: 0, mapa: 'expansion', ced: F('Expansión novohispana', 'Reinos y provincias, límites aproximados', {arriba: true})},
		{en: ['yacimientos', 0], toma: 'mina', tr: 'barrido', fx: {polvo: 110, pcol: '#FFD79A'}, ced: H('Mina de plata en corte', 'Tiro, malacate, galerías y veta')},
		{en: ['creación', 0], mapa: 'camino', tr: 'fundido', ced: F('Camino Real de Tierra Adentro', 'De México a Santa Fe', {arriba: true})},
		{en: ['norte', 1], mapa: 'chichimeca', tr: 'zoom', ced: F('Guerra Chichimeca', 'Territorio de pueblos no sujetos a la Corona', {arriba: true})},
	]},
	e12: {fecha: 'Siglo XVI', tomas: [
		{en: 0, toma: 'plaza_pueblo', tr: 'zoom', fx: {...CALIDA, niebla: 1800, aves: 6}, ced: H('Plaza de un pueblo de indios', 'Iglesia, casas de comunidad y mercado')},
		{en: ['comunidades', 0], foto: 'osuna', estilo: 'mesa', tr: 'fundido', ced: F('Texcoco, México y Tlacopan', 'Códice Osuna, 1565')},
		{en: ['tributos', 0], doc: 'encomienda', tr: 'cortina', ced: F('Quién recibe el tributo', 'Esquema simplificado', {arriba: true})},
		{en: ['epidemias', 0], mapa: 'pueblos', tr: 'fundido', ced: F('Pueblos y cabeceras del centro', undefined, {arriba: true})},
		{en: ['condiciones', 0], foto: 'cochinilla', estilo: 'vitrina', tr: 'fundido', ced: F('Recolección de grana cochinilla', 'José Antonio de Alzate, 1777')},
	]},
	e13: {fecha: 'Siglo XVII y primera mitad del XVIII', tomas: [
		{en: 0, toma: 'fachada', tr: 'zoom', fx: {...CALIDA, niebla: 1500, niebla0: 90, paso: {modo: 'altura', z: [0, 34], t0: 0.08, t1: 0.86, borde: 0.7, trazo: 1, suave: 0}, aves: 6}, ced: H('Fachada barroca', 'Construcción por cuerpos')},
		{en: ['contexto', 0], foto: 'castas_mena', estilo: 'plena', tr: 'fundido', enc: [0.5, 0.62, 1.05, 0.5, 0.46, 1.35], ced: F('Pintura de castas', 'Luis de Mena, hacia 1750')},
		{en: ['africanas', 0], foto: 'casta_africana', estilo: 'plena', tr: 'fundido', ced: F('Pintura de castas', 'Anónimo, siglo XVIII')},
		{en: ['barroco', 0], toma: 'retablo', tr: 'iris', fx: {polvo: 130, pcol: '#FFD27A'}, ced: H('Retablo dorado')},
		{en: ['así', 0], doc: 'libro', tr: 'cortina', d: {a: 'sorjuana_texto'}, ced: F('Villancicos con versos en náhuatl', 'Sor Juana Inés de la Cruz')},
		{en: ['Sor', 0], foto: 'sorjuana', estilo: 'plena', tr: 'fundido', ced: F('Sor Juana Inés de la Cruz', 'Retrato novohispano, siglo XVIII')},
	]},
	e14: {fecha: '1700-1788', tomas: [
		{en: 0, foto: 'carlos3', estilo: 'plena', ced: F('Carlos III', 'Anton Raphael Mengs, 1767')},
		{en: ['administración', 0], mapa: 'intendencias', tr: 'zoom', ced: F('Intendencias de 1786', undefined, {arriba: true})},
		{en: ['recaudación', 0], toma: 'moneda', tr: 'fundido', fx: {polvo: 80, exp: 1.35}, ced: H('Real de a ocho columnario', 'Acuñado en México entre 1732 y 1772')},
		{en: ['comercio', 0], mapa: 'comercio', tr: 'iris', ced: F('Flotas y galeón de Manila', undefined, {arriba: true})},
		{en: ['favorecieron', 0], foto: 'valenciana', estilo: 'plena', tr: 'fundido', ced: F('Templo de La Valenciana, Guanajuato', 'Pagado con la bonanza minera')},
		{en: ['criollos', 0], foto: 'alzate', estilo: 'vitrina', tr: 'fundido', ced: F('José Antonio de Alzate', 'Científico y editor novohispano')},
	]},
	e15: {fecha: '1780-1810', tomas: [
		{en: 0, foto: 'clavijero', estilo: 'vitrina', ced: F('Francisco Xavier Clavijero', 'Jesuita e historiador, 1731-1787')},
		{en: ['identidad', 0], doc: 'libro', tr: 'cortina', d: {a: 'clavijero_portada'}, ced: F('Storia antica del Messico', 'Cesena, 1780')},
		{en: ['desigualdades', 0], foto: 'alzate_mapa', estilo: 'plena', tr: 'fundido', enc: [0.62, 0.62, 1.4, 0.48, 0.5, 1.02], ced: F('Mapa de la América septentrional', 'José Antonio de Alzate, 1768')},
		{en: ['1808', 0], mapa: 'napoleon', tr: 'zoom', ced: F('La Península en 1808', 'Avance francés, trazo esquemático', {arriba: true})},
		{en: ['crisis', 0], toma: 'cabildo', tr: 'fundido', fx: {polvo: 90, pcol: '#FFD79A'}, ced: H('Junta del Ayuntamiento de México', '1808')},
		{en: ['autonomía', 0], doc: 'crisis1808', tr: 'cortina', d: {foto: 'iturrigaray'}},
	]},
	e16: {fecha: '1810-1815', tomas: [
		{en: 0, toma: 'dolores', tr: 'zoom', fx: {fcol: '#3A4A63', fluz: 0.5, niebla0: 40, niebla: 420, polvo: 70, pcol: '#FFB45A', exp: 1.25}, ced: H('Dolores', 'Madrugada del 16 de septiembre de 1810')},
		{en: ['Hidalgo', 0], doc: 'retratos', tr: 'cortina', d: {fotos: [{f: 'hidalgo', t: 'Miguel Hidalgo'}, {f: 'allende', t: 'Ignacio Allende'}, {f: 'aldama', t: 'Juan Aldama'}, {f: 'josefa', t: 'Josefa Ortiz de Domínguez'}], pie: 'Óleos pintados entre 1807 y 1912'}},
		{en: ['movimiento', 0], mapa: 'hidalgo', tr: 'fundido', ced: F('Campaña de Hidalgo', 'De Dolores al norte, 1810-1811', {arriba: true})},
		{en: ['José', 0], foto: 'morelos', estilo: 'plena', tr: 'fundido', ced: F('José María Morelos', 'Grabado del siglo XIX')},
		{en: ['lucha', 0], mapa: 'morelos', tr: 'zoom', ced: F('La insurgencia en el sur', '1811-1814', {arriba: true})},
		{en: ['Congreso', 0], doc: 'sentimientos', tr: 'cortina', ced: F('Sentimientos de la Nación', 'Transcripción parcial')},
		{en: ['Constitución', 0], foto: 'apatzingan', estilo: 'mesa', tr: 'fundido', ced: F('Decreto Constitucional de Apatzingán', '22 de octubre de 1814, reimpreso en 1821')},
	]},
	e17: {fecha: '1815-1823', tomas: [
		{en: 0, mapa: 'sur1821', ced: F('Las guerrillas del sur', undefined, {arriba: true})},
		{en: ['1821', 0], doc: 'retratos', tr: 'cortina', d: {fotos: [{f: 'iturbide', t: 'Agustín de Iturbide'}, {f: 'guerrero', t: 'Vicente Guerrero'}]}},
		{en: ['alianza', 0], doc: 'iguala', tr: 'fundido', ced: F('Plan de Iguala', '24 de febrero de 1821')},
		{en: ['entrada', 0], foto: 'trigarante', estilo: 'plena', tr: 'zoom', ced: F('Entrada del Ejército Trigarante', '27 de septiembre de 1821, óleo anónimo')},
		{en: ['consumó', 0], toma: 'plaza_mayor', tr: 'fundido', fx: {...CALIDA, niebla: 2400, aves: 10}, ced: H('Plaza Mayor de México', '1821')},
		{en: ['establecimiento', 0], mapa: 'imperio', tr: 'zoom', ced: F('Primer Imperio Mexicano', 'Extensión máxima, 1822', {arriba: true})},
		{en: ['caída', 0], foto: 'manifiesto', estilo: 'mesa', tr: 'fundido', ced: F('Manifiesto de Iturbide', 'Escrito en el exilio, 1823')},
	]},
	e18: {fecha: '1824-1846', tomas: [
		{en: 0, foto: 'constitucion1824', estilo: 'mesa', ced: F('Constitución de 1824', 'Portada de la edición original')},
		{en: ['república', 0], toma: 'congreso', tr: 'zoom', fx: {polvo: 90, pcol: '#FFE0A6'}, ced: H('Sesión del Congreso', 'Década de 1820')},
		{en: ['federalistas', 0], mapa: 'federal', tr: 'fundido', ced: F('Dos formas de organizar el país', undefined, {arriba: true})},
		{en: ['Antonio', 0], foto: 'santaanna', estilo: 'plena', tr: 'fundido', ced: F('Antonio López de Santa Anna')},
		{en: ['dominantes', 0], doc: 'retratos', tr: 'cortina', d: {fotos: [{f: 'victoria', t: 'Guadalupe Victoria'}, {f: 'gomezfarias', t: 'Valentín Gómez Farías'}]}},
		{en: ['inestabilidad', 0], doc: 'constituciones', tr: 'fundido', ced: F('Tres constituciones en dos décadas', undefined, {arriba: true})},
	]},
	e19: {fecha: '1836-1848', tomas: [
		{en: 0, mapa: 'texas', ced: F('Texas, 1836-1845', undefined, {arriba: true})},
		{en: ['tensiones', 0], foto: 'disturnell', estilo: 'plena', tr: 'fundido', enc: [0.55, 0.4, 1.3, 0.45, 0.5, 1.02], ced: F('Mapa de Disturnell, 1847', 'Se usó en la negociación del tratado')},
		{en: ['1846', 0], foto: 'nebel_plaza', estilo: 'plena', enc: [0.4, 0.5, 1.0, 0.6, 0.5, 1.08], tr: 'zoom', ced: F('Tropas de Winfield Scott en la capital', 'Carl Nebel, 1851')},
		{en: ['concluyó', 0], foto: 'chapultepec_1847', estilo: 'plena', tr: 'fundido', ced: F('Asalto a Chapultepec, 1847', 'Litografía de E. B. y E. C. Kellogg, 1847')},
		{en: ['firma', 0], foto: 'tratado', estilo: 'mesa', tr: 'cortina', ced: F('Tratado de Guadalupe Hidalgo', '2 de febrero de 1848')},
		{en: ['México', 0], mapa: 'perdida', tr: 'fundido', ced: F('El territorio antes y después', undefined, {arriba: true})},
	]},
	e20: {fecha: '1854-1861', tomas: [
		{en: 0, foto: 'alvarez', estilo: 'vitrina', ced: F('Juan Álvarez', 'Dirigente de la Revolución de Ayutla')},
		{en: ['liberales', 0], foto: 'juarez', estilo: 'plena', tr: 'fundido', ced: F('Benito Juárez', 'Óleo de Pelegrín Clavé, hacia 1862')},
		{en: ['leyes', 0], foto: 'lerdo_miguel', estilo: 'vitrina', tr: 'fundido', ced: F('Miguel Lerdo de Tejada', 'Autor de la ley de desamortización de 1856')},
		{en: ['Constitución', 0], doc: 'c1857', tr: 'cortina', ced: F('Constitución de 1857', 'Paráfrasis de los artículos 3, 7 y 13')},
		{en: ['conservadores', 0], mapa: 'reforma', tr: 'zoom', ced: F('Dos gobiernos, 1858-1861', undefined, {arriba: true})},
		{en: ['nueva', 0], doc: 'iglesia_estado', tr: 'fundido', ced: F('Leyes de Reforma, 1859-1860', undefined, {arriba: true})},
	]},
	e21: {fecha: '1861-1867', tomas: [
		{en: 0, mapa: 'potencias', ced: F('La intervención tripartita', undefined, {arriba: true})},
		{en: ['Francia', 0], foto: 'puebla', estilo: 'plena', tr: 'fundido', ced: F('Batalla de Puebla, 5 de mayo de 1862')},
		{en: ['monarquía', 0], doc: 'retratos', tr: 'cortina', d: {fotos: [{f: 'maximiliano', t: 'Maximiliano de Habsburgo'}, {f: 'carlota', t: 'Carlota de Bélgica'}], pie: 'Fotografías de la década de 1860'}},
		{en: ['Aunque', 0], toma: 'chapultepec', tr: 'zoom', fx: {...HUMEDA, niebla: 2200, niebla0: 160, aves: 9}, ced: H('Castillo de Chapultepec', 'Residencia imperial, hacia 1865')},
		{en: ['republicano', 0], mapa: 'itinerante', tr: 'fundido', ced: F('El gobierno de Juárez, en marcha', undefined, {arriba: true})},
		{en: ['caída', 0], foto: 'queretaro_1867', estilo: 'plena', tr: 'fundido', ced: F('Querétaro, donde cayó el Segundo Imperio', 'El Museo Universal, 1867')},
	]},
	e22: {fecha: '1867-1876', tomas: [
		{en: 0, doc: 'retratos', d: {fotos: [{f: 'juarez', t: 'Benito Juárez', s: 'Presidente hasta 1872'}, {f: 'lerdo_sebastian', t: 'Sebastián Lerdo de Tejada', s: 'Presidente de 1872 a 1876'}]}},
		{en: ['instituciones', 0], toma: 'tren_fondo', sujeto: 'tren_convoy', tr: 'zoom', fx: {fcol: '#C9D3CE', niebla0: 60, niebla: 620, exp: 1.45, vapor: [[5, 0, 34.7, 0.8]], aves: 7}, ced: H('Ferrocarril Mexicano', 'Viaducto de hierro en la sierra')},
		{en: ['códigos', 0], foto: 'periodico', estilo: 'mesa', tr: 'fundido', ced: F('El Monitor Republicano', 'Ciudad de México, 17 de enero de 1858')},
		{en: ['ferroviario', 0], mapa: 'fc1873', tr: 'barrido', ced: F('Línea México-Veracruz', undefined, {arriba: true})},
		{en: ['rebeliones', 0], foto: 'catedral_1880s', estilo: 'plena', tr: 'fundido', ced: F('Plaza Mayor y Catedral de México', 'William H. Jackson, década de 1880')},
	]},
	e23: {fecha: '1876-1910', tomas: [
		{en: 0, foto: 'diaz', estilo: 'vitrina', ced: F('Porfirio Díaz')},
		{en: ['prolongado', 0], mapa: 'rieles', tr: 'zoom', ced: F('La red ferroviaria', '1876-1910', {arriba: true})},
		{en: ['minería', 0], toma: 'loco_fondo', sujeto: 'loco_convoy', tr: 'barrido', fx: {fcol: '#DCCBA8', niebla0: 40, niebla: 520, exp: 1.4, vapor: [[5, 0, 34.7, 0.9]], aves: 4}, ced: H('Locomotora de vapor 4-6-0')},
		{en: ['ciudades', 0], foto: 'reforma_paseo', estilo: 'plena', tr: 'fundido', ced: F('Paseo de la Reforma', 'Ciudad de México, 1906')},
		{en: ['gobierno', 0], foto: 'orizaba_fabrica', estilo: 'plena', tr: 'cortina', ced: F('Fábrica textil de Orizaba, Veracruz', 'Hacia 1900')},
		{en: ['élites', 0], foto: 'diaz_acto', estilo: 'vitrina', tr: 'fundido', ced: F('Porfirio Díaz y su gabinete')},
	]},
	e24: {fecha: '1900-1910', tomas: [
		{en: 0, toma: 'hacienda', tr: 'zoom', fx: {...CALIDA, niebla: 1900, aves: 5}, ced: H('Hacienda pulquera', 'Escena tipo, hacia 1900')},
		{en: ['comunidades', 0], toma: 'jacales', tr: 'barrido', fx: {...CALIDA, niebla: 1500, humo: [[12, 8, 3, 0.7]]}, ced: H('Jacales de peones')},
		{en: ['perdieron', 0], doc: 'tierra', tr: 'cortina', ced: F('Concentración de la tierra', 'Representación gráfica, no a escala', {arriba: true})},
		{en: ['agrícolas', 0], foto: 'cananea', estilo: 'plena', tr: 'fundido', ced: F('Huelga de Cananea, Sonora', 'William C. Greene habla a los mineros, 1906')},
		{en: ['huelgas', 0], mapa: 'huelgas', tr: 'zoom', ced: F('Cananea y Río Blanco', undefined, {arriba: true})},
		{en: ['prensa', 0], doc: 'prensa', tr: 'fundido', d: {fotos: ['ahuizote_1903', 'regeneracion']}, ced: F('Prensa de oposición', 'El Hijo del Ahuizote, 1903, y Regeneración, 1914')},
		{en: ['Ricardo', 0], foto: 'flores_magon', estilo: 'plena', tr: 'fundido', ced: F('Ricardo Flores Magón')},
	]},
	e25: {fecha: '1908-1911', tomas: [
		{en: 0, foto: 'madero', estilo: 'vitrina', ced: F('Francisco I. Madero')},
		{en: ['Su', 0], doc: 'sanluis', tr: 'cortina', ced: F('Plan de San Luis', '5 de octubre de 1910')},
		{en: ['1910', 0], mapa: 'maderismo', tr: 'zoom', ced: F('Focos del levantamiento', '1910-1911', {arriba: true})},
		{en: ['caída', 0], foto: 'madero_entrada', estilo: 'plena', tr: 'fundido', ced: F('Madero entre sus partidarios', '1911')},
		{en: ['aliados', 0], foto: 'orozco_foto', estilo: 'plena', tr: 'fundido', ced: F('Pascual Orozco', 'Chihuahua')},
		{en: ['Zapata', 0], foto: 'zapata', estilo: 'plena', tr: 'zoom', ced: F('Emiliano Zapata')},
		{en: ['tierras', 0], foto: 'zapatistas', estilo: 'plena', tr: 'fundido', ced: F('Plan de Ayala, noviembre de 1911', 'Restitución de tierras a los pueblos')},
	]},
	e26: {fecha: '1913-1917', tomas: [
		{en: 0, foto: 'pino_suarez', estilo: 'vitrina', ced: F('José María Pino Suárez', 'Vicepresidente, 1911-1913')},
		{en: ['Venustiano', 0], foto: 'carranza', estilo: 'plena', tr: 'fundido', ced: F('Venustiano Carranza')},
		{en: ['Victoriano', 0], foto: 'huerta', estilo: 'vitrina', tr: 'fundido', ced: F('Victoriano Huerta')},
		{en: ['derrota', 0], mapa: 'constitucionalistas', tr: 'zoom', ced: F('Ejércitos revolucionarios', 'Avances de 1913 y 1914', {arriba: true})},
		{en: ['diferencias', 0], foto: 'villa', estilo: 'plena', tr: 'fundido', ced: F('Francisco Villa')},
		{en: ['conflictos', 0], foto: 'obregon', estilo: 'plena', tr: 'fundido', ced: F('Álvaro Obregón')},
		{en: ['promulgación', 0], toma: 'constituyente', tr: 'zoom', fx: {polvo: 90, pcol: '#FFE0A6'}, ced: H('Congreso Constituyente', 'Teatro de Querétaro, 1916-1917')},
		{en: ['derechos', 0], doc: 'articulos', tr: 'cortina', ced: F('Constitución de 1917', 'Extractos del texto original')},
	]},
	e27: {fecha: '1920-1929', tomas: [
		{en: 0, foto: 'revolucion_ruinas', estilo: 'plena', ced: F('Refugiados en un tren cerca de Torreón', 'Años de la Revolución')},
		{en: ['instituciones', 0], doc: 'retratos', tr: 'fundido', d: {fotos: [{f: 'obregon', t: 'Álvaro Obregón', s: 'Presidente de 1920 a 1924'}, {f: 'vasconcelos', t: 'José Vasconcelos', s: 'Educación, de 1921 a 1924'}]}},
		{en: ['educación', 0], toma: 'escuela', tr: 'zoom', fx: {...HUMEDA, niebla: 1300, niebla0: 80, aves: 6}, ced: H('Escuela rural', 'Década de 1920')},
		{en: ['Plutarco', 0], foto: 'calles', estilo: 'vitrina', tr: 'fundido', ced: F('Plutarco Elías Calles', 'Presidente de 1924 a 1928')},
		{en: ['Banco', 0], foto: 'banxico', estilo: 'plena', tr: 'fundido', ced: F('Banco de México', 'Fundado el 1 de septiembre de 1925')},
		{en: ['conflictos', 0], mapa: 'cristera', tr: 'zoom', ced: F('Guerra Cristera', undefined, {arriba: true})},
		{en: ['dieron', 0], foto: 'cristeros', estilo: 'vitrina', tr: 'fundido', ced: F('Amnistía cristera', 'San Gabriel, Jalisco, 1929')},
		{en: ['1929', 0], doc: 'instituciones', tr: 'cortina', ced: F('Instituciones de la posrevolución', undefined, {arriba: true})},
	]},
	e28: {fecha: '1934-1940', tomas: [
		{en: 0, foto: 'cardenas', estilo: 'plena', enc: [0.55, 0.5, 1.0, 0.7, 0.44, 1.08], ced: F('Lázaro Cárdenas', 'Nacionalización de los ferrocarriles, 1937')},
		{en: ['gobierno', 0], doc: 'reparto', tr: 'cortina', ced: F('Reparto agrario', 'Representación gráfica', {arriba: true})},
		{en: ['organizaciones', 0], foto: 'campesinos', estilo: 'vitrina', tr: 'fundido', ced: F('Cárdenas con campesinos', 'Hacia 1934')},
		{en: ['cultural', 0], foto: 'indigenismo', estilo: 'plena', tr: 'fundido', ced: F('Castillo de Chapultepec en 1884', 'Museo Nacional de Historia por ley de 1939')},
		{en: ['1938', 0], mapa: 'petroleo', tr: 'zoom', ced: F('Regiones petroleras', undefined, {arriba: true})},
		{en: ['conflicto', 0], toma: 'petroleo', tr: 'barrido', fx: {...CALIDA, niebla: 1500, niebla0: 80, humo: [[8, 20, 14, 1.4]], hcol: '#7A7068'}, ced: H('Campo petrolero', 'Década de 1930')},
		{en: ['compañías', 0], doc: 'expropiacion', tr: 'cortina', ced: F('Decreto de expropiación', '18 de marzo de 1938')},
	]},
	e29: {fecha: '1940-1970', tomas: [
		{en: 0, toma: 'ciudad', u: [0, 0.6], tr: 'zoom', fx: {fcol: '#D3D8D6', niebla0: 200, niebla: 2600, paso: {modo: 'x', dir: [0.4, 0.92], r: [-260, 900], t0: 0.14, t1: 0.72, borde: 18, trazo: 1}, aves: 4}, ced: H('Ciudad de México, de 1930 a 1960', 'Volúmenes urbanos esquemáticos')},
		{en: ['construyeron', 0], foto: 'presa', estilo: 'plena', tr: 'fundido', ced: F('Presa Álvaro Obregón, Sonora', 'Construida entre 1947 y 1952')},
		{en: ['escuelas', 0], foto: 'cu', estilo: 'plena', tr: 'fundido', ced: F('Biblioteca Central, Ciudad Universitaria', 'Campus inaugurado en 1952')},
		{en: ['expansión', 0], mapa: 'migracion', tr: 'zoom', ced: F('Del campo a la ciudad', 'Flujos esquemáticos', {arriba: true})},
		{en: ['centros', 0], doc: 'cine', tr: 'cortina', ced: F('Época de oro del cine', 'Tito Guízar, Esther Fernández y Luis Aguilar')},
		{en: ['Sin', 0], foto: 'latino', estilo: 'plena', tr: 'fundido', ced: F('Torre Latinoamericana', 'Terminada en 1956')},
		{en: ['sistema', 0], toma: 'ciudad', u: [0.5, 1], tr: 'fundido', fx: {fcol: '#D3D8D6', niebla0: 200, niebla: 2600, est: ['b'], aves: 4}, ced: H('La capital hacia 1960', 'Volúmenes urbanos esquemáticos')},
	]},
	e30: {fecha: '1968-1982', tomas: [
		{en: 0, foto: 'm68_a', estilo: 'plena', ced: F('Movimiento estudiantil de 1968')},
		{en: ['represión', 0], foto: 'm68_b', estilo: 'plena', tr: 'fundido', ced: F('Movilización estudiantil, 1968')},
		{en: ['límites', 0], foto: 'tlatelolco', estilo: 'plena', tr: 'fundido', ced: F('Plaza de las Tres Culturas, Tlatelolco', 'Estela en memoria de las víctimas')},
		{en: ['Luis', 0], doc: 'retratos', tr: 'cortina', d: {fotos: [{f: 'echeverria', t: 'Luis Echeverría', s: '1970-1976'}, {f: 'lopezportillo', t: 'José López Portillo', s: '1976-1982'}]}},
		{en: ['endeudamiento', 0], doc: 'deuda', tr: 'fundido', ced: F('Deuda externa total de México', undefined, {arriba: true})},
		{en: ['ingresos', 0], foto: 'plataforma', estilo: 'plena', tr: 'fundido', ced: F('Torre Ejecutiva de Pemex', 'Ciudad de México')},
		{en: ['punto', 0], doc: 'crisis82', tr: 'cortina'},
	]},
	e31: {fecha: '1982-1994', tomas: [
		{en: 0, doc: 'retratos', d: {fotos: [{f: 'delamadrid', t: 'Miguel de la Madrid', s: '1982-1988'}, {f: 'salinas', t: 'Carlos Salinas de Gortari', s: '1988-1994'}]}},
		{en: ['reorganización', 0], foto: 'industria', estilo: 'plena', tr: 'fundido', ced: F('Maquiladora textil', 'Fotografía de 2007')},
		{en: ['profundizó', 0], toma: 'puerto', tr: 'zoom', fx: {fcol: '#D5DBDA', niebla0: 150, niebla: 1800, agua: 0, agua_tol: 0.7, agua_esc: 12, aves: 8}, ced: H('Puerto de contenedores', 'Escena tipo, década de 1990')},
		{en: ['1994', 0], mapa: 'tlcan', tr: 'iris', ced: F('Tratado de Libre Comercio de América del Norte', 'En vigor desde el 1 de enero de 1994', {arriba: true})},
		{en: ['relaciones', 0], foto: 'tlcan_firma', estilo: 'vitrina', tr: 'fundido', ced: F('Rúbrica del tratado', 'San Antonio, Texas, 7 de octubre de 1992')},
		{en: ['contexto', 0], foto: 'cdmx_actual', estilo: 'plena', tr: 'fundido', ced: F('Ciudad de México')},
	]},
	e32: {fecha: '', tomas: [
		{en: 0, toma: 'teo_aerea', u: [0.55, 1], tr: 'zoom', fx: {...CALIDA, niebla: 3600, aves: 6}},
		{en: 2.6, toma: 'fachada', u: [0.45, 1], tr: 'zoom', fx: {...CALIDA, niebla: 1500, niebla0: 90, est: ['b'], aves: 6}},
		{en: 5.2, toma: 'loco_fondo', sujeto: 'loco_convoy', u: [0.3, 1], tr: 'zoom', fx: {fcol: '#DCCBA8', niebla0: 40, niebla: 520, exp: 1.4, vapor: [[5, 0, 34.7, 0.9]]}},
		{en: 7.8, foto: 'zapata', estilo: 'plena', tr: 'zoom'},
		{en: ['Comprender', 0], toma: 'ciudad', u: [0, 0.9], tr: 'zoom', fx: {fcol: '#D3D8D6', niebla0: 200, niebla: 2600, est: ['c'], aves: 6}},
		{en: ['pueblos', 0], doc: 'mosaico', tr: 'fundido', d: {fotos: ['colima_perro', 'sorjuana', 'morelos', 'juarez', 'zapatistas', 'peones', 'm68_a', 'bonampak', 'lienzo', 'campesinos', 'mitla_foto', 'zapata']}},
	]},
};

export const CREDITOS_FOTO = fotos as unknown as Record<string, {w: number; h: number; titulo: string; autor: string; fecha: string; licencia: string; url: string; corto: string}>;
export type Plano = {id: string; esc: string; acto: number; f0: number; f1: number; n: number; tipo: 'toma' | 'foto' | 'mapa' | 'doc'; tr: Trans; ced?: Ced; toma?: string; sujeto?: string; u?: [number, number]; fx?: Fx; foto?: string; estilo?: string; enc?: number[]; amp?: number; mono?: number; vin?: number; w?: number; h?: number; mapa?: string; ritmo?: number; doc?: string; d?: Record<string, unknown>};
export const TR = 12;
const FPS = TL.fps;
const VITRINA = {w: 860, h: 1000};
export const PLANOS: Plano[] = Object.entries(HISTORIA).flatMap(([esc, {tomas}]) => {
	const E = escena(esc);
	const en = tomas.map((x, i) => (i === 0 ? E.f0 : E.f0 + Math.round((typeof x.en === 'number' ? x.en : (Array.isArray(x.en) ? palabra(esc, x.en[0], x.en[1]) : palabra(esc, x.en)) - 0.2) * FPS)));
	return tomas.map((x, i): Plano => {
		const f0 = en[i];
		const f1 = (i + 1 < tomas.length ? en[i + 1] : E.f1) + TR;
		if (f1 - f0 < 40) throw new Error(`${esc}: toma ${i} de ${f1 - f0} cuadros`);
		const q: Plano = {id: `${esc}_${i}`, esc, acto: E.acto, f0, f1, n: f1 - f0, tipo: 'doc', tr: x.tr ?? (i ? 'fundido' : 'corte'), ced: x.ced, doc: x.doc, d: x.d};
		if ('toma' in x) return {...q, tipo: 'toma', toma: x.toma, sujeto: x.sujeto, u: x.u, fx: x.fx};
		if ('mapa' in x) { const c = MAPAS[x.mapa].cam; return {...q, tipo: 'mapa', mapa: x.mapa, ritmo: Math.max(1, Math.min(1.8, c[c.length - 1].t / (q.n / FPS)))}; }
		if ('foto' in x) {
			const m = CREDITOS_FOTO[x.foto] ?? {w: 1200, h: 1500}; // tools/exporta.mjs avisa si falta alguna
			const e = x.estilo ?? 'plena';
			const k = Math.min(VITRINA.w / m.w, VITRINA.h / m.h);
			const [w, h] = e === 'plena' ? [1080, 1920] : [Math.round((m.w * k) / 2) * 2, Math.round((m.h * k) / 2) * 2];
			return {...q, tipo: 'foto', foto: x.foto, estilo: e, enc: x.enc ?? (e === 'plena' ? undefined : [0.5, 0.5, 1.02, 0.5, 0.5, 1.1]), amp: x.amp, mono: x.mono, vin: x.vin ?? (e === 'plena' ? undefined : 0.12), w, h};
		}
		return q;
	});
});
export {HIP, MAPAS};
