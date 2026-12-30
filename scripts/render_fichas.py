# -*- coding: utf-8 -*-
"""Roda as fichas no Blender e monta as folhas 2x2 (frente, lado, costas, close) com legendas.
Uso: python scripts/render_fichas.py [--samples 20] [--w 640]
"""
import os, sys, subprocess, time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BLENDER = os.environ.get("BLENDER_EXE") or r"C:\Users\silve\canal-ufologia\ferramentas\blender\blender.exe"
BRUTOS = ROOT / "fichas" / "_brutos"


def fonte(tam):
    for p in (r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"):
        try: return ImageFont.truetype(p, tam)
        except Exception: pass
    return ImageFont.load_default()


def montar(ativo, titulo, subtitulo):
    vistas = [("frente", "FRENTE"), ("lado", "LADO"), ("costas", "COSTAS"), ("close", "CLOSE-UP")]
    imgs = [Image.open(BRUTOS / f"{ativo}_{v}.png").convert("RGB") for v, _ in vistas]
    w, h = imgs[0].size
    topo, margem, legenda = 96, 12, 34
    folha = Image.new("RGB", (w * 2 + margem * 3, topo + (h + legenda) * 2 + margem * 3), (18, 20, 24))
    d = ImageDraw.Draw(folha)
    d.text((margem, 14), titulo, fill=(240, 242, 245), font=fonte(30))
    d.text((margem, 54), subtitulo, fill=(160, 172, 186), font=fonte(17))
    for i, ((v, rotulo), im) in enumerate(zip(vistas, imgs)):
        x = margem + (i % 2) * (w + margem)
        y = topo + margem + (i // 2) * (h + legenda + margem)
        folha.paste(im, (x, y))
        d.rectangle([x, y + h, x + w, y + h + legenda], fill=(28, 32, 38))
        d.text((x + 10, y + h + 7), rotulo, fill=(210, 218, 228), font=fonte(18))
    out = ROOT / "fichas" / f"ficha-{ativo}.jpg"
    folha.save(out, quality=90)
    print("folha:", out.relative_to(ROOT), folha.size)


def main():
    args = sys.argv[1:]
    samples = args[args.index("--samples") + 1] if "--samples" in args else "20"
    w = args[args.index("--w") + 1] if "--w" in args else "640"
    BRUTOS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cmd = [BLENDER, "-b", "--factory-startup", "--python", str(ROOT / "scripts" / "blender_fichas.py"), "--",
           "--saida", str(BRUTOS), "--w", w, "--h", w, "--samples", samples]
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = r.stdout.decode("utf-8", "ignore")
    if r.returncode != 0:
        print(out[-3000:]); sys.exit(r.returncode)
    print(f"[blender fichas] {time.time() - t0:.1f}s")
    montar("criatura", "FICHA — CRIATURA", "40 m de largura · pele cinza-clara · dobras grandes / rugas médias / poros pequenos · mancha e cicatriz · luz neutra")
    montar("balsa", "FICHA — BALSA", "3 troncos + náufrago · madeira escura · imperfeições de uso · luz neutra")
    montar("agua", "FICHA — ÁGUA", "retalho de oceano · ondas curtas com espuma · escura contra o céu · luz neutra")


if __name__ == "__main__":
    main()
