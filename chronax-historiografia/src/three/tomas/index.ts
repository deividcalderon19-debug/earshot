import type {Escena} from '../motor';
import type {Ctx} from '../util';
import {campus} from './campus';
import {exilio} from './exilio';
import {galeria} from './galeria';
import {hojas} from './hojas';
import {mapa} from './mapa';
import {red} from './red';

export const TOMAS: Record<string, (c: Ctx) => Promise<Escena>> = {mapa, hojas, exilio, campus, red, galeria};
