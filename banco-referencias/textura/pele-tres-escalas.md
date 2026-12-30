# Textura — pele em três escalas + imperfeição

**Por que esta referência está aqui:** o vídeo ensina que o olho acredita quando grande, médio e pequeno aparecem juntos; e que o que tem defeito parece filmado.

## Receita (`scripts/blender_cena.py`, material `Pele_criatura`)

| Escala | Nó | Scale | Detail | Bump strength | Bump distance |
|---|---|---|---|---|---|
| Grande (dobras) | Noise + Bump 1 | 0,16 | 3,0 (Distortion 1,2) | 0,55 | 0,65 m |
| Média (rugas) | Noise + Bump 2 | 1,6 | 5,0 | 0,32 | 0,12 m |
| Pequena (poros) | Noise + Bump 3 | 11,0 | 2,0 | 0,18 | 0,02 m |

Os três bumps são encadeados (Normal de um entra no outro).

## Imperfeição

- **Mancha / parte molhada**: ruído grande (`Scale 0.35`, `Detail 3`) → ColorRamp escuro `(0.34, 0.37, 0.37)` ↔ claro `(0.48, 0.52, 0.51)` na Base Color.
- **Cicatriz** (ficha): ruído distorcido (`Scale 0.12`, `Detail 6`, `Distortion 2.5`) → faixa escura `(0.30, 0.28, 0.27)`.
- **Pele**: cinza-clara, `Roughness 0.48–0.55`, `Subsurface Weight 0.08`, `Coat Weight 0.28–0.30`.
- **Geometria**: corpo 40 m de largura (escala 20×8×12,5) + Displace `CLOUDS` (força 1,4; noise_scale 3,2) e Subdivision 2.

## Regra

- Só a dobra grande → parece massinha.
- Só o poro → parece lixa.
- Os três tamanhos juntos + uma imperfeição → parece filmado.
