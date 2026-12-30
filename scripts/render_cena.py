# -*- coding: utf-8 -*-
"""Atalho para renderizar a cena01 no Blender (local).
Uso:
  python scripts/render_cena.py still 300                 # um quadro (t = (300-1)/24 s)
  python scripts/render_cena.py still 50,300,480          # varios quadros
  python scripts/render_cena.py previa 241 384            # previa em baixa (quadros 1-based)
  python scripts/render_cena.py previa 241 384 --w 640 --h 360 --samples 12
Blender: variavel BLENDER_EXE ou o Blender do canal-ufologia.
"""
import os, sys, subprocess, shutil, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLENDER = os.environ.get("BLENDER_EXE") or r"C:\Users\silve\canal-ufologia\ferramentas\blender\blender.exe"
SCRIPT = ROOT / "scripts" / "blender_cena.py"


def opt(args, nome, padrao):
    if nome in args:
        i = args.index(nome); v = args[i + 1]; del args[i:i + 2]; return v
    return padrao


def run_blender(extra):
    cmd = [BLENDER, "-b", "--factory-startup", "--python", str(SCRIPT), "--"] + extra
    t0 = time.time()
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = r.stdout.decode("utf-8", "ignore")
    linhas = [l for l in out.splitlines() if ("OK:" in l or "Error" in l or "Traceback" in l or "Saved" in l or "Time:" in l)]
    print("\n".join(linhas[-12:]))
    if r.returncode != 0:
        print(out[-3000:]); sys.exit(r.returncode)
    print(f"[blender] {time.time() - t0:.1f}s")


def main():
    args = sys.argv[1:]
    modo = args.pop(0) if args else "still"
    w = opt(args, "--w", None); h = opt(args, "--h", None); samples = opt(args, "--samples", None)

    if modo == "still":
        frames = args[0] if args else "300"
        extra = ["--modo", "still", "--frames", frames,
                 "--saida", str(ROOT / "saida" / "cena01-still.png"),
                 "--w", w or "960", "--h", h or "540", "--samples", samples or "24"]
        run_blender(extra)

    elif modo == "previa":
        a, b = int(args[0]), int(args[1])
        pasta = ROOT / "saida" / "previa"
        if pasta.exists(): shutil.rmtree(pasta)
        pasta.mkdir(parents=True)
        extra = ["--modo", "previa", "--frames", f"{a}-{b}",
                 "--prefixo", str(pasta / "f_"),
                 "--w", w or "640", "--h", h or "360", "--samples", samples or "12"]
        run_blender(extra)
        mp4 = ROOT / "saida" / "cena01-previa.mp4"
        subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-framerate", "24",
                        "-start_number", str(a), "-i", str(pasta / "f_%04d.jpg"),
                        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                        "-movflags", "+faststart", str(mp4)], check=True)
        print("Previa:", mp4.relative_to(ROOT), f"({(b - a + 1) / 24:.1f}s)")
    else:
        print("Modo desconhecido:", modo); sys.exit(1)


if __name__ == "__main__":
    main()
