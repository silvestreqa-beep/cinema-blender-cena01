# -*- coding: utf-8 -*-
"""Junta video + som (FFmpeg) sem re-renderizar: python scripts/mux_som.py [video] [wav] [saida]"""
import subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
video = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "saida" / "cena01-previa-completa.mp4")
wav = sys.argv[2] if len(sys.argv) > 2 else str(ROOT / "saida" / "cena01-som.wav")
saida = sys.argv[3] if len(sys.argv) > 3 else str(ROOT / "saida" / "cena01-com-som.mp4")

subprocess.run([
    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
    "-i", video, "-i", wav,
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
    "-shortest", "-movflags", "+faststart", saida,
], check=True)
print("MUX OK:", Path(saida).relative_to(ROOT) if str(saida).startswith(str(ROOT)) else saida)
