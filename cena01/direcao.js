// cena01/direcao.js
// Direcao da cena "A Criatura" (30 s) escrita em segundos, como no metodo.
// Este arquivo e a UNICA fonte da camera: o animatic Three.js e o Blender leem os mesmos numeros.
//  0 a  4 s: mar vazio, a balsa pequena no centro, camera parada na altura da agua.
//  4 a 10 s: a agua sobe e a criatura se ergue 13 m.
// 10 a 18 s: a agua cai em cortina e a camera avanca 12 m.
// 18 a 30 s: corte para o olho. Ele abre, procura e encontra a balsa.

export const FPS = 24;
export const DURACAO = 30;

// posicao do olho da criatura (usada no plano 18-30 s)
export const OLHO = { x: 0, y: 11.4, z: -17.1 };

export const CORES = {
  ceu: 0xa9bcc9,      // estilo.md: ceu/neblina mais claro que a agua
  agua: 0x2b4353,     // agua mais escura que o ceu
  criatura: 0x1d2b36, // criatura sempre mais escura que o ceu
  balsa: 0x3a2c20,
  pele: 0xb9b6ac,
  iris: 0x6b4a1c,
};

const lerp = (a, b, k) => a + (b - a) * k;
const clamp01 = (x) => Math.min(1, Math.max(0, x));
const smooth = (x) => { const k = clamp01(x); return k * k * (3 - 2 * k); };
const easeInOut = (x) => { const k = clamp01(x); return k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; };

// Curvas de animacao (funcoes do tempo t em segundos)
export function elevacaoCriatura(t) {
  // 4 a 10 s: sobe 13 m (de -13 ate 0 relativo -> topo a ~13 m acima da agua)
  return lerp(-13, 0, smooth((t - 4) / 6));
}
export function nivelAgua(t) {
  // 0-4: 0 | 4-9: sobe ate 1.6 m | 9-10: segura | 10-13: cai em cortina | 13-30: 0
  if (t < 4) return 0;
  if (t < 9) return 1.6 * smooth((t - 4) / 5);
  if (t < 10) return 1.6;
  if (t < 13) return 1.6 * (1 - smooth((t - 10) / 3));
  return 0;
}
export function cortinaAgua(t) {
  // 10 a 13.5 s: manto de agua cai da criatura (0..1)
  if (t < 10 || t > 13.5) return 0;
  return Math.sin(Math.PI * clamp01((t - 10) / 3.5));
}
export function aberturaOlho(t) {
  // 18 a 21 s: olho abre | 21 a 30: aberto
  return lerp(0.04, 1, smooth((t - 18) / 3));
}
export function olhar(t) {
  // retorna {x, y} deslocamento da pupila: procura (21-26) e encontra a balsa (26-29)
  if (t < 21) return { x: 0, y: 0 };
  if (t < 23.2) return { x: lerp(0, -0.45, smooth((t - 21) / 2.2)), y: 0.05 };
  if (t < 25.2) return { x: lerp(-0.45, 0.45, smooth((t - 23.2) / 2)), y: 0.05 };
  if (t < 27.4) return { x: lerp(0.45, -0.18, smooth((t - 25.2) / 2.2)), y: lerp(0.05, -0.28, smooth((t - 25.2) / 2.2)) };
  return { x: -0.18, y: lerp(-0.28, -0.32, smooth((t - 27.4) / 1.5)) };
}
export function dilatacaoPupila(t) {
  // dilata ao "encontrar" a balsa (26-29 s)
  return lerp(1, 1.25, smooth((t - 26) / 3));
}

// Camera por instante t (s). Retorna { pos:[x,y,z], target:[x,y,z], fov }.
export function cameraAt(t) {
  if (t < 4) {
    return { pos: [0, 1.25, 12], target: [0, 1.2, 0], fov: 35 };
  }
  if (t < 10) {
    const k = smooth((t - 4) / 6);
    return {
      pos: [0, 1.25, 12],
      target: [0, lerp(1.2, 5.6, k), lerp(0, -7, k)],
      fov: 35,
    };
  }
  if (t < 18) {
    // avanca 12 m (z 12 -> 0), subindo 0,6 m
    const k = easeInOut((t - 10) / 8);
    const z = lerp(12, 0, k);
    return {
      pos: [0, lerp(1.25, 1.85, k), z],
      target: [0, lerp(5.6, 6.4, k), lerp(-7, -16, k)],
      fov: 35,
    };
  }
  // corte para o olho: aproxima ~3,4 m em 12 s
  const k = smooth((t - 18) / 12);
  return {
    pos: [lerp(2.4, 0.8, k), lerp(12.2, 11.6, k), lerp(-7.8, -11.2, k)],
    target: [OLHO.x, OLHO.y, OLHO.z],
    fov: 27,
  };
}

export function listarQuadros() {
  const n = Math.round(FPS * DURACAO);
  const frames = [];
  for (let i = 0; i < n; i++) {
    const t = i / FPS;
    const c = cameraAt(t);
    frames.push({ frame: i, t: +t.toFixed(4), pos: c.pos.map((v) => +v.toFixed(4)), target: c.target.map((v) => +v.toFixed(4)), fov: c.fov });
  }
  return frames;
}
