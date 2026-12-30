# -*- coding: utf-8 -*-
"""Passo 2 do metodo: transforma 3 videos de referencia em um estilo.md com numeros.
Uso: python scripts/analisar_estilo.py
Le: referencias-videos/*.ogv (ou .mp4/.webm/.mov)
Escreve: estilo.md e estilo.json
"""
import subprocess, re, json, glob, os, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
VIDS = sorted(glob.glob(str(ROOT / "referencias-videos" / "ref*.*")))
W, H = 160, 90
SAMPLE_FPS = 2.0


def run(cmd):
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def probe(path):
    r = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
             "-show_entries", "stream=width,height,r_frame_rate:format=duration",
             "-of", "json", path])
    j = json.loads(r.stdout.decode("utf-8", "ignore"))
    st = j["streams"][0]
    num, den = st["r_frame_rate"].split("/")
    return {"w": st["width"], "h": st["height"], "fps": round(float(num) / float(den), 2),
            "dur": float(j["format"]["duration"])}


def cuts(path, thr=0.28):
    r = run(["ffmpeg", "-hide_banner", "-i", path, "-vf",
             f"select='gt(scene,{thr})',showinfo", "-an", "-f", "null", "-"])
    txt = r.stderr.decode("utf-8", "ignore")
    ts = sorted(set(float(x) for x in re.findall(r"pts_time:([0-9.]+)", txt)))
    return ts


def frames(path):
    r = run(["ffmpeg", "-v", "error", "-i", path, "-vf",
             f"fps={SAMPLE_FPS},scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    arr = np.frombuffer(r.stdout, np.uint8)
    n = len(arr) // (W * H * 3)
    return arr[: n * W * H * 3].reshape(n, H, W, 3).astype(np.float32) / 255.0


def luminance(rgb):
    return rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722


def rgb_to_hsv_deg(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mx = np.max(rgb, axis=-1); mn = np.min(rgb, axis=-1); d = mx - mn
    sat = np.where(mx > 0, d / np.maximum(mx, 1e-6), 0)
    hue = np.zeros_like(mx)
    m = d > 1e-6
    hue[m & (mx == r)] = ((g - b) / np.maximum(d, 1e-6))[m & (mx == r)] % 6
    hue[m & (mx == g)] = ((b - r) / np.maximum(d, 1e-6) + 2)[m & (mx == g)]
    hue[m & (mx == b)] = ((r - g) / np.maximum(d, 1e-6) + 4)[m & (mx == b)]
    return hue * 60.0, sat


def analyze(path):
    info = probe(path)
    ct = cuts(path)
    bounds = [0.0] + ct + [info["dur"]]
    shots = [round(bounds[i + 1] - bounds[i], 2) for i in range(len(bounds) - 1)]
    fr = frames(path)  # (n, H, W, 3) 0..1
    lum = luminance(fr)
    hue, sat = rgb_to_hsv_deg(fr)
    # brilho: media, contraste (desvio), % sombras e altas luzes
    mean_l = float(lum.mean()); std_l = float(lum.std())
    shadows = float((lum < 0.15).mean()); highs = float((lum > 0.85).mean())
    # ceu vs agua: terco superior vs terco inferior
    top = float(lum[:, : H // 3].mean()); bot = float(lum[:, H // 3:].mean())
    # saturacao so onde ha cor
    mean_sat = float(sat[lum > 0.02].mean())
    # matiz dominante (moda em bins de 15 graus saturados)
    sel_hue = hue[sat > 0.12]
    if len(sel_hue) > 50:
        hist, edges = np.histogram(sel_hue, bins=24, range=(0, 360))
        dom_hue = float((edges[hist.argmax()] + edges[hist.argmax() + 1]) / 2)
    else:
        dom_hue = None
    # movimento (proxy de movimento de camera): diferenca media entre amostras consecutivas
    diffs = np.abs(np.diff(lum, axis=0))
    motion = float(diffs.mean())
    # frio/quente: azul - vermelho medio
    bmr = float((fr[..., 2] - fr[..., 0]).mean())
    # camera baixa: heuristica - linha do horizonte no terco inferior (transicao forte de brilho)
    #   usando gradiente vertical medio da luminancia
    vert = np.abs(np.diff(lum.mean(axis=(0, 2)))).argmax() / H if lum.shape[1] > 2 else 0.5
    return {
        "arquivo": os.path.basename(path), "largura": info["w"], "altura": info["h"],
        "fps": info["fps"], "duracao_s": round(info["dur"], 2),
        "cortes_s": [round(c, 2) for c in ct], "planos_s": shots,
        "plano_medio_s": round(float(np.mean(shots)), 2),
        "plano_min_s": round(float(np.min(shots)), 2), "plano_max_s": round(float(np.max(shots)), 2),
        "cortes_por_min": round(len(ct) / info["dur"] * 60, 1),
        "luz_media": round(mean_l, 3), "contraste": round(std_l, 3),
        "sombras_frac": round(shadows, 3), "altas_luz_frac": round(highs, 3),
        "ceu_medio": round(top, 3), "agua_media": round(bot, 3),
        "ceu_menos_agua": round(top - bot, 3),
        "saturacao_media": round(mean_sat, 3), "matiz_dominante_grau": dom_hue,
        "azul_menos_vermelho": round(bmr, 3),
        "movimento_entre_amostras": round(motion, 4),
        "linha_horizonte_rel": round(float(vert), 2),
    }


def media(vals, key):
    return float(np.mean([v[key] for v in vals if v[key] is not None]))


def main():
    if len(VIDS) < 1:
        print("Sem videos em referencias-videos/"); sys.exit(1)
    res = [analyze(v) for v in VIDS]
    agg = {
        "n_videos": len(res),
        "plano_medio_s": round(media(res, "plano_medio_s"), 2),
        "plano_min_s": round(min(v["plano_min_s"] for v in res), 2),
        "plano_max_s": round(float(np.mean([v["plano_max_s"] for v in res])), 2),
        "cortes_por_min": round(media(res, "cortes_por_min"), 1),
        "luz_media": round(media(res, "luz_media"), 3),
        "contraste": round(media(res, "contraste"), 3),
        "saturacao_media": round(media(res, "saturacao_media"), 3),
        "ceu_menos_agua": round(media(res, "ceu_menos_agua"), 3),
        "azul_menos_vermelho": round(media(res, "azul_menos_vermelho"), 3),
        "movimento_entre_amostras": round(media(res, "movimento_entre_amostras"), 4),
    }
    out = {"resumo": agg, "por_video": res}
    (ROOT / "estilo.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    def pct(x):
        return f"{x*100:.0f}%"

    md = []
    md.append("# estilo.md — estilo medido em números\n")
    md.append("> Gerado por `scripts/analisar_estilo.py` a partir de "
              f"{len(res)} vídeos de referência em `referencias-videos/` (licença CC0 / Wikimedia Commons).\n"
              "> Toda cena nova começa com: **consulta o estilo.md antes de criar.**\n")
    md.append("## Resumo (média dos vídeos)\n")
    md.append("| Regra | Número |")
    md.append("|---|---|")
    md.append(f"| Duração de plano (alvo) | **{agg['plano_medio_s']} s** (mín. {agg['plano_min_s']} s, máx. ~{agg['plano_max_s']} s) |")
    md.append(f"| Cortes por minuto | **{agg['cortes_por_min']}** |")
    md.append(f"| Luz média (0–1) | **{agg['luz_media']}** ({pct(agg['luz_media'])} de brilho) |")
    md.append(f"| Contraste (desvio-padrão da luz) | **{agg['contraste']}** |")
    md.append(f"| Saturação média | **{agg['saturacao_media']}** (dessaturado, puxado a azul) |")
    md.append(f"| Céu mais claro que a água | **{agg['ceu_menos_agua']:+.3f}** de luminância |")
    md.append(f"| Azul menos vermelho (frio) | **{agg['azul_menos_vermelho']:+.3f}** |")
    md.append(f"| Movimento entre amostras (0,5 s) | **{agg['movimento_entre_amostras']}** |")
    md.append("\n## Números por vídeo\n")
    md.append("| Arquivo | Dur. | Plano médio | Mín–Máx | Cortes/min | Luz | Contraste | Saturação | Céu−água | Azul−verm. | Movimento |")
    md.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for v in res:
        md.append(f"| {v['arquivo']} | {v['duracao_s']} s | {v['plano_medio_s']} s | {v['plano_min_s']}–{v['plano_max_s']} s | "
                  f"{v['cortes_por_min']} | {v['luz_media']} | {v['contraste']} | {v['saturacao_media']} | "
                  f"{v['ceu_menos_agua']:+.3f} | {v['azul_menos_vermelho']:+.3f} | {v['movimento_entre_amostras']} |")
    md.append("\n## Regras de direção derivadas (aplicar em toda cena)\n")
    md.append(f"1. **Plano de {agg['plano_medio_s']} s em média** (faixa {agg['plano_min_s']}–{agg['plano_max_s']} s). Nenhum plano passa de 9 s sem mudar enquadramento, luz ou informação.")
    md.append(f"2. **Câmera baixa**, perto da linha do horizonte (linha do horizonte no terço inferior do quadro, ~{res[0]['linha_horizonte_rel']:.0%} da altura).")
    md.append(f"3. **Luz difusa e fria**: brilho médio {pct(agg['luz_media'])}, contraste {agg['contraste']}, saturação {agg['saturacao_media']}. Céu/neblina sempre {agg['ceu_menos_agua']:+.2f} mais claro que a água.")
    md.append(f"4. **Criatura sempre mais escura que o céu** (silhueta contra a neblina).")
    md.append(f"5. **Paleta fria**: canal azul {abs(agg['azul_menos_vermelho']):.3f} acima do vermelho; evitar laranja/amarelo saturado.")
    md.append(f"6. **Movimento lento e contínuo** (variação média de {agg['movimento_entre_amostras']} entre amostras de 0,5 s): avanço suave de câmera, sem tremida.")
    md.append("7. **Textura em três escalas** (grande, média, pequena) + imperfeição (cicatriz, mancha, parte molhada).")
    md.append("8. **Som**: encontrar e medir na referência; impacto nos cortes, ambiente contínuo de mar/vento em estéreo, dinâmica real (sem compressão dupla).\n")
    md.append("## Como usar\n")
    md.append("- Rascunho Three.js: use estes números para posição/altura de câmera, duração de plano e cores de céu/água/objeto.")
    md.append("- Blender: luz principal difusa, mundo/neblina no tom do céu, água mais escura que o céu, criatura cinza-azulada.")
    md.append("- Prompt de cena: escreva em **segundos** (ex.: `0 a 4 s: ...`) e cite os números deste arquivo.")
    (ROOT / "estilo.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("estilo.md e estilo.json gerados com", len(res), "videos.")
    print(json.dumps(agg, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
