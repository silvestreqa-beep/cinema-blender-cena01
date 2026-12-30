---
name: banco-referencias
description: Banco de referências visuais e sonoras do estúdio. Use SEMPRE que o usuário pedir uma cena nova, um vídeo, um estilo, "cria uma cena", "faz um filme", "quer uma cena de..." ou chamar a skill pelo nome. Pergunta qual estilo o usuário quer, mostra as opções existentes e só começa depois que ele escolher; consulta os números do estilo antes de criar e guarda de volta o que foi aprovado.
---

# Banco de referências (skill)

Este é o banco de referências do estúdio. **Nada é criado antes de o usuário escolher o estilo.**

## Ao ser chamada

1. Leia `banco-referencias/estilos.json`.
2. Se `estilos` estiver vazio, avise que o banco está vazio e pergunte ao usuário quais referências adicionar (luz, câmera, textura, som).
3. Se houver estilos, **pergunte qual é o estilo do vídeo** e mostre as opções existentes (nome + resumo + origem).
4. Depois de escolhido o estilo, faça as perguntas específicas daquele estilo definidas em `"perguntas"` (ex.: *câmera na água ou câmera de cima? luz de manhã ou de fim de tarde?*). Sempre mostre as opções; **não adivinhe**.
5. Só comece a produzir depois que o usuário responder tudo.
6. Carregue os quatro arquivos do estilo escolhido (`luz`, `camera`, `textura`, `som`) e siga os números deles. Se o estilo apontar um `estilo.md`, comece qualquer cena com: **"consulta o estilo.md antes de criar"**.

## Como produzir com o que foi escolhido

- Rascunho: Three.js em `rascunho/` (câmera em `cena01/direcao.js` → `cena01/camera.json`) — mesmo arquivo de câmera que o Blender lê.
- Acabamento: `scripts/blender_cena.py` (Cycles CPU) com `estilo.md` + arquivos do banco.
- Nuvem: `.github/workflows/render.yml` (divide em partes, renderiza em paralelo, junta no fim; rode `still` → `video` em baixa → final).
- Fichas: `scripts/render_fichas.py` (4 ângulos, luz neutra, pele em 3 escalas + imperfeição).
- Cena escrita **por segundos** (lugar, tempo e distância; sem adjetivos como "cinematográfico").
- Regra de custo: primeiro 1 imagem parada em baixa; depois vídeo em baixa; só então a versão final.

## Devolver o que foi aprovado ao banco

Quando uma cena for aprovada, acrescente ao banco (na pasta certa) o que funcionou:

- Luz → `banco-referencias/luz/<nome>.md` (números: cor, energia, densidade da neblina).
- Câmera → `banco-referencias/camera/<nome>.md` (altura, lente, fov, duração, movimento em metros/segundos).
- Textura → `banco-referencias/textura/<nome>.md` (escalas, bump, imperfeições).
- Som → `banco-referencias/som/<nome>.md` (segundos de fala, pausas, impactos).
- Se for um estilo novo, registre em `banco-referencias/estilos.json` com `id`, `nome`, `origem`, `resumo`, `perguntas`, `arquivos` e `numeros`.
- Cada referência nova precisa de um `.md` explicando **por que** ela está ali.

A primeira cena dá trabalho; a décima sai quase pronta.
