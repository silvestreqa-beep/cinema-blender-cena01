# Luz — mar com neblina fria

**Por que esta referência está aqui:** os três clipes de referência (`referencias-videos/ref01..03`, CC0) mostram que o "ar de cinema" vem de luz difusa e fria, com o céu mais claro que a água.

## Números medidos (estilo.md)

| Medida | Valor |
|---|---|
| Luz média | 0,309 (31% de brilho) |
| Contraste (desvio-padrão) | 0,156 |
| Saturação média | 0,452 |
| Céu menos água | +0,147 de luminância |
| Azul menos vermelho | +0,140 (paleta fria) |

## Aplicação no Blender (`scripts/blender_cena.py`)

- Mundo: cor `(0.50, 0.61, 0.71)` strength `1.15`.
- Neblina: `Volume Scatter` densidade `0.0075`, cor `(0.72, 0.80, 0.86)`, anisotropia `0.25`.
- Sol difuso: energia `3.0`, ângulo `18°` (sombra macia), cor fria `(0.86, 0.92, 1.0)` vindo de `(-28, -18, 38)`.
- Luz de recorte (rim) atrás da criatura: área `90000 W`, tamanho `35`, cor `(0.72, 0.84, 0.95)`.
- Água: base `(0.035, 0.075, 0.105)`, roughness `0.13`, transmissão `0.18`, coat `0.45`.
- Criatura: sempre mais escura que o céu; pele cinza `(0.34–0.48)`.
- View transform `AgX`, look `AgX - Medium High Contrast`.

## O que NÃO fazer

- Não usar laranja/amarelo saturado (quebra a paleta fria).
- Não deixar a criatura mais clara que o céu.
- Não usar sol duro (ângulo pequeno) nem céu azul forte.
