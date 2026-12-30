// Exporta o arquivo de camera que os DOIS motores leem (animatic Three.js e render Blender).
// Uso: node cena01/export-camera.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { listarQuadros, FPS, DURACAO, OLHO } from './direcao.js';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const frames = listarQuadros();
const doc = { fps: FPS, duracao: DURACAO, olho: OLHO, frames };
fs.writeFileSync(path.join(ROOT, 'cena01', 'camera.json'), JSON.stringify(doc));
console.log(`cena01/camera.json: ${frames.length} quadros @ ${FPS}fps (${DURACAO}s)`);
