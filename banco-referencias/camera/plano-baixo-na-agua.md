# Câmera — plano baixo na linha da água

**Por que esta referência está aqui:** nos três clipes de referência a câmera fica quase na altura da água, com a linha do horizonte no terço inferior do quadro; é isso que dá escala à criatura.

## Números (estilo.md + `cena01/direcao.js`)

| Parâmetro | Valor |
|---|---|
| Altura da câmera na água | 1,25 m |
| Lente (fov vertical) | 35° (≈ 50 mm) |
| Linha do horizonte | terço inferior (≈ 38% da altura) |
| Duração do plano | 11–16 s nas referências; no canal, 4–18 s por bloco |
| Movimento entre amostras de 0,5 s | 0,030 (lento e contínuo) |
| Avanço no plano 10–18 s | 12 m (z 12 → 0) em 8 s |
| Push-in no olho (18–30 s) | 3,4 m em 12 s, fov 27° |

## Como a câmera é compartilhada

1. `cena01/direcao.js` → `cameraAt(t)` devolve `{pos, target, fov}` por instante.
2. `node cena01/export-camera.mjs` grava `cena01/camera.json` (720 quadros @ 24 fps).
3. O animatic Three.js lê `cameraAt(t)`.
4. `scripts/blender_cena.py` lê o MESMO `camera.json` e converte Three→Blender:
   `(x, y, z)_three → (x, -z, y)_blender`; `fov vertical → lens` (sensor 36 mm).

Por isso rascunho e filme encaixam quadro a quadro.

## Opções oferecidas pela skill

- **Câmera na água** (padrão): altura 1,25 m, lente 35 mm.
- **Câmera de cima**: drone a ~40 m, lente 24 mm, visão de mapa.
- **Luz**: manhã fria e difusa (padrão) ou fim de tarde (sol baixo, sombras longas).
