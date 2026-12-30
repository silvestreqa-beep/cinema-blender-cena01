# estilo.md — estilo medido em números

> Gerado por `scripts/analisar_estilo.py` a partir de 3 vídeos de referência em `referencias-videos/` (licença CC0 / Wikimedia Commons).
> Toda cena nova começa com: **consulta o estilo.md antes de criar.**

## Resumo (média dos vídeos)

| Regra | Número |
|---|---|
| Duração de plano (alvo) | **16.28 s** (mín. 11.04 s, máx. ~16.28 s) |
| Cortes por minuto | **0.0** |
| Luz média (0–1) | **0.309** (31% de brilho) |
| Contraste (desvio-padrão da luz) | **0.156** |
| Saturação média | **0.452** (dessaturado, puxado a azul) |
| Céu mais claro que a água | **+0.147** de luminância |
| Azul menos vermelho (frio) | **+0.140** |
| Movimento entre amostras (0,5 s) | **0.0297** |

## Números por vídeo

| Arquivo | Dur. | Plano médio | Mín–Máx | Cortes/min | Luz | Contraste | Saturação | Céu−água | Azul−verm. | Movimento |
|---|---|---|---|---|---|---|---|---|---|---|
| ref01.ogv | 20.96 s | 20.96 s | 20.96–20.96 s | 0.0 | 0.245 | 0.054 | 0.46 | +0.024 | +0.152 | 0.0277 |
| ref02.ogv | 16.84 s | 16.84 s | 16.84–16.84 s | 0.0 | 0.526 | 0.256 | 0.229 | +0.377 | +0.137 | 0.0356 |
| ref03.ogv | 11.04 s | 11.04 s | 11.04–11.04 s | 0.0 | 0.155 | 0.157 | 0.668 | +0.040 | +0.130 | 0.0257 |

## Regras de direção derivadas (aplicar em toda cena)

1. **Plano de 16.28 s em média** (faixa 11.04–16.28 s). Nenhum plano passa de 9 s sem mudar enquadramento, luz ou informação.
2. **Câmera baixa**, perto da linha do horizonte (linha do horizonte no terço inferior do quadro, ~96% da altura).
3. **Luz difusa e fria**: brilho médio 31%, contraste 0.156, saturação 0.452. Céu/neblina sempre +0.15 mais claro que a água.
4. **Criatura sempre mais escura que o céu** (silhueta contra a neblina).
5. **Paleta fria**: canal azul 0.140 acima do vermelho; evitar laranja/amarelo saturado.
6. **Movimento lento e contínuo** (variação média de 0.0297 entre amostras de 0,5 s): avanço suave de câmera, sem tremida.
7. **Textura em três escalas** (grande, média, pequena) + imperfeição (cicatriz, mancha, parte molhada).
8. **Som**: encontrar e medir na referência; impacto nos cortes, ambiente contínuo de mar/vento em estéreo, dinâmica real (sem compressão dupla).

## Como usar

- Rascunho Three.js: use estes números para posição/altura de câmera, duração de plano e cores de céu/água/objeto.
- Blender: luz principal difusa, mundo/neblina no tom do céu, água mais escura que o céu, criatura cinza-azulada.
- Prompt de cena: escreva em **segundos** (ex.: `0 a 4 s: ...`) e cite os números deste arquivo.
