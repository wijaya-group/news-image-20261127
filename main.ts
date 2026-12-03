// news-image-20261127 entrypoint (Node 22, standard library only).
// The front page is rendered at build time by render.py and committed here
// as entry.png; this program copies those exact bytes to the output path.
// No network, no randomness, nothing read from outside this repository.

import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const bytes = readFileSync(join(here, 'entry.png'));

mkdirSync(outDir, { recursive: true });
writeFileSync(join(outDir, 'entry.png'), bytes);
