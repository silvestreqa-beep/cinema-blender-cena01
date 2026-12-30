# Cinema em código — replicação do método (Three.js → estilo.md → Blender → GitHub Actions → fichas → cena → banco de referências)

Replicação aqui no **OpenCode** do método ensinado no vídeo
**“Claude Opus 5.6 + Blender: CENAS DE CINEMA sem gerador de vídeo”** — canal **BARO**
(https://www.youtube.com/watch?v=PpE6SFk7SxA, 12 min 02 s).

> Tudo sai de código: rascunho em Three.js, estilo medido em números, acabamento no Blender (Cycles),
> render na nuvem (GitHub Actions) e um banco de referências que vira **skill**.
>
> **Repositório público no GitHub:** https://github.com/silvestreqa-beep/cinema-blender-cena01
> (o workflow de render está lá; no Actions da conta os jobs ficaram em fila `queued` — ver “Alternativas de render na nuvem”.)

---

## Os 6 passos do vídeo e onde cada um está

| Passo do vídeo | O que foi ensinado | Status aqui | Arquivos |
|---|---|---|---|
| **1. Rascunho 3D** | Three.js para testar câmera; 24 quadros/s; FFmpeg costura os quadros em MP4; teste de 5 s | ✅ feito e verificado | `rascunho/teste.html`, `rascunho/render.mjs`, `saida/teste-5s.mp4` |
| **2. Aprender um estilo** | Extrair quadros de 3 vídeos, medir cores/luz/câmera/duração **em números**, salvar `estilo.md` | ✅ feito | `scripts/analisar_estilo.py`, `estilo.md`, `estilo.json`, `referencias-videos/` |
| **3. Motor de render + nuvem** | Blender/Cycles (motor próprio: água, espuma, neblina); GitHub Actions divide em partes, renderiza em máquinas paralelas e junta; se uma falhar, refaz só ela | ✅ feito (workflow pronto; still local validado) | `scripts/blender_cena.py`, `scripts/render_cena.py`, `.github/workflows/render.yml` |
| **4. Fichas (personagem e cenário)** | 4 ângulos, luz neutra; pele em três escalas (grande/média/pequena) + imperfeição (cicatriz, mancha, parte molhada) | ✅ feito | `scripts/blender_fichas.py`, `scripts/render_fichas.py`, `fichas/ficha-*.jpg` |
| **5. A cena, segundo por segundo** | 1 imagem de teste primeiro; animatic e filme leem o **mesmo arquivo de câmera**; texto só com lugar, tempo e distância | ✅ feito (animatic 30 s + stills do Blender) | `cena01/direcao.js`, `cena01/export-camera.mjs`, `cena01/camera.json`, `cena01/animatic.html`, `saida/cena01-animatic.mp4` |
| **6. Banco de referências (skill)** | Banco no GitHub separado por luz/câmera/textura/som, cada pasta com um `.md` explicando por quê; vira skill que pergunta o estilo e só começa depois da escolha | ✅ feito | `banco-referencias/`, `.opencode/skills/banco-referencias/SKILL.md` |

---

## Estrutura das pastas

```
Projeto Padrão/
├─ rascunho/                  # Passo 1 — Three.js (teste 5 s + animatic da cena)
│  ├─ teste.html              #   bloco laranja, chão, câmera em movimento (5 s)
│  ├─ render.mjs              #   node rascunho/render.mjs teste | cena01
│  └─ frames-*/               #   quadros JPEG (gerados; fora do git)
├─ referencias-videos/        # Passo 2 — 3 clipes CC0 (Wikimedia Commons)
├─ estilo.md / estilo.json    # Passo 2 — estilo medido em números
├─ cena01/                    # Passo 5 — direção e câmera compartilhada
│  ├─ direcao.js              #   cameraAt(t) + curvas (água, criatura, olho)
│  ├─ export-camera.mjs       #   gera camera.json (720 quadros @ 24 fps)
│  ├─ camera.json             #   lido pelo Three.js E pelo Blender
│  └─ animatic.html           #   rascunho 3D da cena de 30 s
├─ scripts/
│  ├─ analisar_estilo.py      # Passo 2
│  ├─ blender_cena.py         # Passo 3/5 — motor de render (Cycles, oceano, criatura, névoa, olho)
│  ├─ render_cena.py          # atalho local: still | previa
│  ├─ blender_fichas.py       # Passo 4
│  └─ render_fichas.py        # Passo 4 — roda Blender + monta folhas 2x2
├─ fichas/                    # Passo 4 — ficha-criatura.jpg, ficha-balsa.jpg, ficha-agua.jpg
├─ banco-referencias/         # Passo 6 — luz/, camera/, textura/, som/ + estilos.json
├─ .opencode/skills/banco-referencias/SKILL.md   # Passo 6 — a skill
├─ .github/workflows/render.yml                  # Passo 3 — render na nuvem em partes
└─ saida/                     # vídeos, stills e provas de verificação
   ├─ teste-5s.mp4
   ├─ cena01-animatic.mp4
   ├─ cena01-still*.png
   ├─ cena01-previa.mp4       # prévia curta em baixa (olho abrindo)
   └─ verificacao/            # contact sheets de conferência
```

---

## Passo 1 — Rascunho 3D em Three.js + FFmpeg

O Three.js entrega **fotos**; o FFmpeg cola 24 fotos por segundo em vídeo.

```powershell
node rascunho/render.mjs teste     # 5 s, 120 quadros, 1280x720 @ 24 fps → saida/teste-5s.mp4
node rascunho/render.mjs cena01    # animatic de 30 s (720 quadros) → saida/cena01-animatic.mp4
```

O que o `render.mjs` faz: serve a pasta por HTTP local, abre o **Microsoft Edge headless** via
`playwright-core`, chama `window.__renderAt(t)` quadro a quadro (tempo determinístico, não é tempo real),
salva JPEGs e roda `ffmpeg -framerate 24 -i frame_%05d.jpg -c:v libx264 ...`.

**Resultado:** `saida/teste-5s.mp4` — 1280×720, 24 fps, 5,000 s (120 quadros), verificado com `ffprobe`.

---

## Passo 2 — Estilo em números (`estilo.md`)

Referências usadas (todas **CC0**, Wikimedia Commons, autor Mostafameraji):

| Arquivo | Original | Duração |
|---|---|---|
| `ref01.ogv` | `Ocean_surface_waves_02.ogv` | 20,96 s |
| `ref02.ogv` | `Ocean_surface_waves_05.ogv` | 16,84 s |
| `ref03.ogv` | `Ocean_surface_waves_09.ogv` | 11,04 s |

```powershell
python scripts/analisar_estilo.py   # → estilo.md + estilo.json
```

O script extrai quadros a 2 fps, mede luminância/contraste/saturação/matiz frio/céu−água/movimento e
detecta cortes (`select='gt(scene,0.28)'`). Resultado (média):

| Medida | Valor |
|---|---|
| Luz média | **0,309** |
| Contraste | 0,156 |
| Saturação | 0,452 |
| Céu menos água | **+0,147** (céu sempre mais claro) |
| Azul menos vermelho | +0,140 (paleta fria) |
| Movimento entre amostras (0,5 s) | 0,0297 (lento e contínuo) |
| Planos | 11–16 s (os 3 clipes são takes únicos, sem corte) |

Regras derivadas em `estilo.md`: plano calmo e longo, câmera baixa na linha d'água, luz difusa e fria,
criatura sempre mais escura que o céu, textura em 3 escalas + imperfeição.
**Toda cena nova começa com: “consulta o estilo.md antes de criar.”**

---

## Passo 3 — Motor de render próprio + render na nuvem

### Motor local (Blender 5.3.1 + Cycles CPU)

`scripts/blender_cena.py` monta a cena inteira por código:

- **Oceano**: plane + modificador `OCEAN` (ondas animadas por `time`), subida/descida do nível d'água em 4–13 s.
- **Neblina**: `Volume Scatter` no mundo (densidade 0,0075) + céu frio `(0.50, 0.61, 0.71)`.
- **Criatura**: corpo 40 m de largura, cabeça, 5 cristas, Displace `CLOUDS` + Subdivision 2.
- **Pele**: 3 escalas de bump (dobra grande 0,16 / ruga média 1,6 / poro 11,0) + mancha via ruído de cor.
- **Olho**: esclera, íris, pupila e órbita; abre em 18–21 s (`scale.z`), procura (21–26 s), acha a balsa (26–30 s, pupila dilata 1,25×).
- **Balsa**: 3 troncos + náufrago; balança com o nível da água.
- **Cortina d'água**: cilindro translúcido que desce em 10–13,5 s.
- **Câmera**: lê `cena01/camera.json` (conversão Three→Blender `(x,y,z) → (x,-z,y)`; fov vertical → `lens` com sensor 36 mm).

```powershell
python scripts/render_cena.py still 290 --w 960 --h 540 --samples 16   # 1 quadro (~20 s)
python scripts/render_cena.py still 60,480 --w 640 --h 360 --samples 12
python scripts/render_cena.py previa 456 479 --w 480 --h 270 --samples 6  # animação curta → saida/cena01-previa.mp4
```

Regra de custo do vídeo: **1 imagem parada em baixa → vídeo em baixa → só então a versão final.**

### Render na nuvem (GitHub Actions) — `.github/workflows/render.yml`

- Dispara manualmente (`workflow_dispatch`) com `modo` (`still`/`video`), `inicio`, `fim`, `partes` (padrão 10),
  `largura`, `altura`, `samples`.
- Job **planejar** divide os quadros em N partes (JSON → matriz).
- Job **render** roda em paralelo (`max-parallel: 10`), cada máquina: instala `bpy==5.3.1` (Python 3.13) + FFmpeg,
  renderiza sua faixa com **até 3 tentativas**, codifica `parte-N.mp4` e sobe como artifact.
  Se uma parte falhar, use **“Re-run failed jobs”** — só aquela parte roda de novo.
- Job **montar** baixa todos os artifacts, ordena por índice, concatena com FFmpeg (`-c copy`) e publica `cena01-final.mp4`.
- Custo: conta gratuita = **2.000 min/mês** em repositório privado; por isso a regra acima.

Como disparar (depois de o repositório estar no GitHub):

```powershell
gh workflow run render.yml -f modo=still -f quadro=300 -f largura=960 -f altura=540 -f samples=16
gh workflow run render.yml -f modo=video -f inicio=1 -f fim=720 -f partes=10 -f largura=640 -f altura=360 -f samples=12
gh run list --workflow render.yml
gh run download <id> -n cena01-final -D saida
```

---

## Alternativas de render na nuvem — pesquisa (30/12/2026)

O render na nuvem via **GitHub Actions** ficou preso em `queued` (sem atribuir máquina) mesmo com o repositório
**público** (onde os minutos de runner padrão são grátis e ilimitados) e com o label `ubuntu-24.04`. Isso indica
fila/restrição da conta nova (criada em 30/11/2026) no Actions, não erro de YAML. Enquanto isso, estas são as opções
pesquisadas e o que foi preparado:

| Alternativa | Custo | Como funciona | Situação aqui |
|---|---|---|---|
| **Local — Cycles CPU em paralelo** | R$ 0 | Vários processos do Blender na CPU (40 GB de RAM, 12 threads) | ✅ **Em uso**: `scripts/render_paralelo.py` gera a prévia completa de 30 s (480×270, 6 amostras) em ~32 min. Final 1080p/96 amostras levaria dias. |
| **Local — EEVEE na GPU integrada (Iris Xe)** | R$ 0 | `--engine eevee`; EEVEE usa a GPU via OpenGL mesmo em `-b` | ⚠️ Funciona (~2,5 s/quadro a 640×360 depois de ~2,6 min compilando shaders), mas a água estoura em branco — precisaria ajustar luz/reflexos. |
| **Google Colab (GPU T4 grátis)** | R$ 0 | Notebook `colab/render_cena01_colab.ipynb` clona o repo, baixa Blender 5.3.1 Linux (405 MB) e renderiza com **Cycles CUDA** (`--gpu 1`). Requer escolher o ambiente T4 e clicar em “Conectar”. | 📄 Notebook pronto; `--gpu 1` adicionado e testado com fallback para CPU. É a **melhor rota** para o final 1080p. |
| **SheepIt (fazenda comunitária)** | R$ 0 (paga com tempo de CPU/GPU seu) | Blender 5.3 já suportado; envia-se um `.blend` (até 2 GB), sem scripts. | 📦 `saida/cena01.blend` (0,4 MB, 100% procedural) pronto para upload. Começa com 0 pontos → prioridade baixa; ganham-se pontos rodando o cliente (38 pts/min CPU, 684 pts/min GPU). |
| **Kaggle Notebooks** | R$ 0 | 30 h/semana de GPU T4×2; precisa de conta e `~/.kaggle/kaggle.json` | Sem credencial no PC; mesmo notebook do Colab serve. |
| **Fazendas com crédito de teste** | R$ 0 no teste | Fox Renderfarm (US$ 25), GarageFarm (teste), RebusFarm (25 pontos), Ranch (€ 30) | Exigem cadastro; melhor para 1080p/96 amostras com prazo. |
| **GitHub Actions (repositório público)** | R$ 0 | `.github/workflows/render.yml` já pronto (matriz, retry, montagem) | ⏳ Runs `52799716748` / `52799370000` cancelados após ficarem `queued`. Abrir chamado no GitHub Support se quiser usar. |

**Decisão:** seguimos com o **Cycles CPU paralelo local** para a prévia completa e deixamos o **Colab T4** (ou o
**SheepIt**) como caminho para o render final. Comandos:

```powershell
# prévia completa local (já rodando): 4 workers × 3 threads, 480×270, 6 amostras
python scripts/render_paralelo.py --w 480 --h 270 --samples 6 --workers 4 --threads 3 --bounces 2

# exportar o .blend para o SheepIt (ou backup)
& "C:\Users\silve\canal-ufologia\ferramentas\blender\blender.exe" -b --factory-startup --python scripts/blender_cena.py -- `
  --modo blend --salvar-blend "saida/cena01.blend" --w 1280 --h 720 --samples 32

# Colab: abra colab/render_cena01_colab.ipynb, escolha ambiente T4 GPU e rode as células
```

---

## Passo 4 — Fichas (4 ângulos, luz neutra)

```powershell
python scripts/render_fichas.py --samples 16 --w 512   # → fichas/ficha-criatura.jpg, ficha-balsa.jpg, ficha-agua.jpg
```

- **Criatura** (40 m, pele cinza-clara): dobras grandes, rugas médias, poros pequenos, mancha e cicatriz — `ficha-criatura.jpg`.
- **Balsa**: 3 troncos + náufrago, madeira escura — `ficha-balsa.jpg`.
- **Água**: retalho de oceano com ondas curtas — `ficha-agua.jpg`.
- Como é 3D, os 4 ângulos são o mesmo objeto (olho não muda de lugar entre fotos).

---

## Passo 5 — A cena, segundo por segundo

`cena01/direcao.js` (fonte única da câmera):

| Tempo | O que acontece |
|---|---|
| 0–4 s | mar vazio, a balsa pequena no centro, câmera parada na altura da água (1,25 m) |
| 4–10 s | a água sobe e a criatura se ergue 13 m |
| 10–18 s | a água cai em cortina e a câmera avança 12 m (z 12 → 0) |
| 18–30 s | corte para o olho: abre (18–21 s), procura (21–26 s) e encontra a balsa (26–30 s) |

- **Mesmo arquivo de câmera**: `node cena01/export-camera.mjs` → `cena01/camera.json` (720 quadros).
  O animatic (`animatic.html` + `direcao.js`) e o Blender (`blender_cena.py`) leem esses mesmos números.
- **Resultado**: `saida/cena01-animatic.mp4` (30,000 s, 720 quadros, 1280×720 @ 24 fps) + stills do Blender
  `saida/cena01-still_f60.png` (mar/balsa), `saida/cena01-still.png` (criatura erguida), `saida/cena01-still_f480.png` (olho abrindo)
  + prévia em movimento `saida/cena01-previa.mp4`.

---

## Passo 6 — Banco de referências que vira skill

`banco-referencias/` tem uma pasta por eixo — **luz, camera, textura, som** — e cada uma com um `.md`
explicando **por que** a referência está ali, com os números para reproduzir:

- `luz/estilo-neblina-fria.md`
- `camera/plano-baixo-na-agua.md`
- `textura/pele-tres-escalas.md`
- `som/impacto-e-ambiente.md`
- `estilos.json` — estilos disponíveis + perguntas que a skill faz.

A skill está em `.opencode/skills/banco-referencias/SKILL.md` (OpenCode já a registrou como `banco-referencias`).
Ao ser chamada: lê `estilos.json`, **pergunta qual é o estilo** e mostra as opções, faz as perguntas do estilo
(ex.: “câmera na água ou câmera de cima?”, “luz de manhã ou de fim de tarde?”) e **só começa depois que você escolher**.
Quando uma cena é aprovada, o que funcionou volta para o banco.

---

## O que foi verificado (provas em `saida/verificacao/`)

- `teste-5s.mp4`: 1280×720, 24 fps, duração 5,000 s.
- `cena01-animatic.mp4`: 30,000 s, 24 fps, 720 quadros; contact sheet mostra os 4 planos (balsa → criatura → cortina → olho).
- `cena01-still*.png`: renders reais no Cycles (960×540, 16 amostras).
- `ficha-criatura.jpg`, `ficha-balsa.jpg`, `ficha-agua.jpg`: 4 ângulos cada.
- `cena01-previa.mp4`: prévia em baixa do olho abrindo (480×270, 6 amostras).

## Ferramentas usadas (todas já instaladas no PC)

| Ferramenta | Onde |
|---|---|
| Node.js 26 + `three` + `playwright-core` (Edge headless) | `node_modules/` |
| FFmpeg 9.1 | PATH |
| Blender 5.3.1 | `C:\Users\silve\canal-ufologia\ferramentas\blender\blender.exe` (ou `BLENDER_EXE`) |
| Python 3.15 + Pillow + NumPy | PATH |
| GitHub CLI autenticado (`silvestreqa-beep`) | `gh` |

## Som da cena (sintetizado, 30 s)

`scripts/gerar_som.py` sintetiza em Python puro (NumPy) o áudio de 30 s em estéreo/48 kHz seguindo o mapa de
`banco-referencias/som/impacto-e-ambiente.md`:

| Tempo | Som | RMS medido |
|---|---|---|
| 0–4 s | mar calmo + vento | −27,8 dB |
| 4–10 s | sub grave (32→58 Hz) crescendo | −22,4 dB |
| 10–13,5 s | whoosh (cortina d'água) + respingo | −24,9 dB |
| 18,0 s | impacto seco (42 Hz, decai em 0,07 s) | −9,1 dB |
| 18,1–18,4 s | silêncio antes do olho abrir | −33,8 dB |
| 21,4–25,6 s | batimentos (lub-dub 52 Hz) | −25,8 dB |
| 26–30 s | respiração + ping em 28,2 s (880/1320 Hz) | −22,8 dB |

```powershell
python scripts/gerar_som.py                                  # → saida/cena01-som.wav
python scripts/mux_som.py saida/cena01-previa-completa.mp4   # → saida/cena01-com-som.mp4
```

---

## Próximos passos possíveis

1. **Render na nuvem**: o GitHub Actions ficou em `queued` (conta nova). Alternativas prontas: rodar o notebook
   `colab/render_cena01_colab.ipynb` com GPU T4, enviar `saida/cena01.blend` ao SheepIt, ou abrir chamado no GitHub Support.
   O workflow continua disponível para quando a conta liberar:
   ```powershell
   gh workflow run render.yml -f modo=still -f quadro=300 -f largura=960 -f altura=540 -f samples=16
   gh workflow run render.yml -f modo=video -f inicio=1 -f fim=720 -f partes=10 -f largura=640 -f altura=360 -f samples=12
   ```
2. **Prévia completa local**: `python scripts/render_paralelo.py --w 480 --h 270 --samples 6 --workers 4 --threads 3 --bounces 2`
   → `saida/cena01-previa-completa.mp4` (30 s, 720 quadros, Cycles CPU).
3. Adicionar **som** (ambiente de mar + impactos nos cortes em 4 s, 10 s e 18 s) e **voz** (Algenib), seguindo `banco-referencias/som/`.
4. Criar novas cenas chamando a skill `banco-referencias` (ela pergunta o estilo antes de começar).
5. Devolver ao banco os ajustes aprovados de cada cena.
