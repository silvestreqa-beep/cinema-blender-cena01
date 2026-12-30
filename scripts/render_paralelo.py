# -*- coding: utf-8 -*-
"""Render local em paralelo (varios processos do Blender) para a previa completa da cena01.
Uso: python scripts/render_paralelo.py --w 384 --h 216 --samples 4 --workers 3 --threads 4 --bounces 2
Saida: saida/cena01-previa-completa.mp4
"""
import os, sys, subprocess, time, shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

ROOT = Path(__file__).resolve().parent.parent
BLENDER = os.environ.get("BLENDER_EXE") or r"C:\Users\silve\canal-ufologia\ferramentas\blender\blender.exe"
SCRIPT = ROOT / "scripts" / "blender_cena.py"
TOTAL = 720


def opt(args, nome, padrao):
    if nome in args:
        i = args.index(nome); v = args[i + 1]; del args[i:i + 2]; return v
    return padrao


def render_chunk(idx, ini, fim, w, h, samples, threads, bounces, qdir):
    qdir.mkdir(parents=True, exist_ok=True)
    for tentativa in (1, 2):
        cmd = [BLENDER, "-b", "--factory-startup", "--python", str(SCRIPT), "--",
               "--modo", "previa", "--frames", f"{ini}-{fim}",
               "--prefixo", str(qdir / "f_"), "--w", w, "--h", h,
               "--samples", samples, "--threads", threads, "--bounces", bounces]
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if r.returncode == 0:
            faltando = [f for f in range(ini, fim + 1) if not (qdir / f"f_{f:04d}.jpg").exists()]
            if not faltando:
                return idx, True, f"{ini}-{fim}"
            print(f"[worker {idx}] faltando {len(faltando)} quadros; tentando de novo", flush=True)
        else:
            print(f"[worker {idx}] falhou (tentativa {tentativa}): " + r.stdout.decode("utf-8", "ignore")[-400:], flush=True)
    return idx, False, f"{ini}-{fim}"


def main():
    args = sys.argv[1:]
    w = opt(args, "--w", "384"); h = opt(args, "--h", "216"); samples = opt(args, "--samples", "4")
    workers = int(opt(args, "--workers", "3")); threads = opt(args, "--threads", "4")
    bounces = opt(args, "--bounces", "2")
    base = ROOT / "saida" / "previa_paralela"
    if base.exists(): shutil.rmtree(base)
    base.mkdir(parents=True)

    tam = TOTAL // workers
    chunks = []
    for i in range(workers):
        ini = i * tam + 1
        fim = TOTAL if i == workers - 1 else (i + 1) * tam
        chunks.append((i, ini, fim))

    t0 = time.time()
    print(f"[paralelo] {TOTAL} quadros, {w}x{h}, {samples} amostras, {workers} workers x {threads} threads", flush=True)
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(render_chunk, i, ini, fim, w, h, samples, threads, bounces, base / f"q{i}") for i, ini, fim in chunks]
        for f in as_completed(futs):
            idx, ok, faixa = f.result()
            print(f"[worker {idx}] {'OK' if ok else 'FALHOU'} ({faixa}) em {time.time() - t0:.0f}s", flush=True)

    faltando = []
    for i in range(workers):
        for f in range(chunks[i][1], chunks[i][2] + 1):
            orig = base / f"q{i}" / f"f_{f:04d}.jpg"
            if not orig.exists(): faltando.append(f)
    if faltando:
        print("FALTANDO:", faltando[:20], "total", len(faltando)); sys.exit(1)

    seq = base / "seq"; seq.mkdir()
    for i in range(workers):
        for f in range(chunks[i][1], chunks[i][2] + 1):
            shutil.copyfile(base / f"q{i}" / f"f_{f:04d}.jpg", seq / f"f_{f:04d}.jpg")
    mp4 = ROOT / "saida" / "cena01-previa-completa.mp4"
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-framerate", "24", "-start_number", "1",
                    "-i", str(seq / "f_%04d.jpg"), "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(mp4)], check=True)
    print(f"[paralelo] PRONTO em {(time.time() - t0) / 60:.1f} min: {mp4.relative_to(ROOT)}", flush=True)


if __name__ == "__main__":
    main()
