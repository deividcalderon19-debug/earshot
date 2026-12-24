import type {Escena} from '../motor';
import type {Ctx} from '../util';
import {e1} from './e1';
import {e2a, e2b} from './e2';
import {e3} from './e3';
import {e4} from './e4';
import {e5a, e5b, e5c, e5d} from './e5';
import {e6a, e6b, e6c, e6d} from './e6';
import {e7a, e7b, e7c} from './e7';
import {e8a, e8b} from './e8';

export const TOMAS: Record<string, (c: Ctx) => Promise<Escena>> = {e1, e2a, e2b, e3, e4, e5a, e5b, e5c, e5d, e6a, e6b, e6c, e6d, e7a, e7b, e7c, e8a, e8b};
