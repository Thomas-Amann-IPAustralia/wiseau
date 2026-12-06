"""Kaggle kernel: the leaderboard contenders over wiseau's olmOCR-Bench scans, on one T4.

Runs on a Kaggle notebook with one T4 (16 GB, compute capability 7.5), from the
private dataset `push_contenders.sh` builds: `run_contender.py` and the 579
image-only scans of `prepare.py` (the identical files wiseau and Acrobat read).
On a 4-vCPU CPU Marker took 7 to 24 minutes a page (2026-12-06), so the full
set needs a GPU.

Each contender gets its own virtualenv, so their pins never meet:

  marker       marker-pdf 1.10.1 with the CUDA PyTorch pip resolves
  paddlevl     PaddleOCR 3.8.0's PaddleOCR-VL 1.8 on paddlepaddle-gpu (cu126)
  paddlevl-v1  the same library with pipeline_version="v1": the release on the
               public leaderboard

Two passes, so a time cut leaves comparable results rather than one contender
done and another missing:

  1. every contender on the seeded sample (`run_contender.py --sample 40`):
     160 pages, 40 a category, the same pages for all;
  2. every contender on the whole set; run_contender.py resumes, so the sampled
     pages are not read twice.

Steps go to outputs/kernel-log.jsonl; a failing step never hides the others.
GPU memory is sampled every second (outputs/gpu-mem.csv) with each leg's start
and end in the log. Pages and timings are zipped as outputs.zip; they are scored
back in the repo with score.py. No paid API is called.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

WORK = Path("/kaggle/working")
REPO = WORK / "wiseau"
BENCH = REPO / "benchmarks" / "olmocr_bench"
OUT = WORK / "outputs"
LOG = OUT / "kernel-log.jsonl"
VENVS = Path("/tmp/venvs")          # off /kaggle/working, whose 20 GB is the kernel's output

MARKER_PINS = ["marker-pdf==1.10.1", "six==1.17.0"]
# PaddleOCR's install guide: the GPU wheel comes from Paddle's own index, per CUDA version.
PADDLE_GPU = ["paddlepaddle-gpu==3.2.1", "--index-url", "https://www.paddlepaddle.org.cn/packages/stable/cu126/"]
PADDLE_PINS = ["paddleocr[doc-parser]==3.8.0"]
TORCH_CU126 = ["--index-url", "https://download.pytorch.org/whl/cu126", "torch", "torchvision"]
CONTENDERS = ("paddlevl", "marker", "paddlevl-v1")
VENV_OF = {"marker": "marker", "paddlevl": "paddle", "paddlevl-v1": "paddle"}
ENV = {"PADDLE_PDX_MODEL_SOURCE": "huggingface", "PYTHONUNBUFFERED": "1"}
SAMPLE = "40"
# Kaggle stops a session at 12 h, and a stopped session may keep no output.
STARTED = time.time()
BUDGET = 10.5 * 3600


def log(step: str, **kw) -> None:
    rec = {"step": step, "t": round(time.time(), 1), **kw}
    print(json.dumps(rec)[:3000], flush=True)
    with LOG.open("a") as f:
        f.write(json.dumps(rec) + "\n")


def sh(step: str, cmd, env=None, timeout=None) -> int:
    started = time.time()
    try:
        done = subprocess.run(cmd, shell=isinstance(cmd, str), capture_output=True, text=True,
                              env={**os.environ, **(env or {})}, timeout=timeout)
        log(step, cmd=cmd if isinstance(cmd, str) else " ".join(cmd), rc=done.returncode,
            seconds=round(time.time() - started, 1), stdout=done.stdout[-8000:], stderr=done.stderr[-8000:])
        return done.returncode
    except subprocess.TimeoutExpired as exc:
        tail = exc.stdout[-8000:].decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else str(exc.stdout)[-8000:]
        log(step, cmd=str(cmd), rc=None, error="timeout", seconds=round(time.time() - started, 1), stdout=tail)
        return -1


def remaining() -> float:
    return BUDGET - (time.time() - STARTED)


def setup() -> bool:
    OUT.mkdir(parents=True, exist_ok=True)
    # Kaggle unpacks an uploaded tar into the dataset; accept the tar or the tree.
    tars = sorted(Path("/kaggle/input").rglob("contenders.tar"))
    trees = sorted(p.parents[2] for p in Path("/kaggle/input").rglob("wiseau/benchmarks/olmocr_bench/run_contender.py"))
    if tars:
        shutil.unpack_archive(str(tars[0]), str(WORK), "tar")
    elif trees:
        shutil.copytree(trees[0], REPO, dirs_exist_ok=True)   # /kaggle/input is read-only
    else:
        log("setup", error="neither contenders.tar nor an extracted wiseau/ tree under /kaggle/input")
        return False
    pages = len(list((BENCH / "data" / "image_only").rglob("*.pdf")))
    log("setup", ok=pages == 579, pages=pages)
    return pages > 0


def make_venv(name: str) -> Path | None:
    """An isolated virtualenv. Kaggle's Python has no working `ensurepip`, so the
    stdlib `venv` fails there; `virtualenv` brings its own pip."""
    path = VENVS / name
    if sh(f"{name}:virtualenv", [sys.executable, "-m", "pip", "install", "-q", "virtualenv"]) != 0 or \
            sh(f"{name}:venv", [sys.executable, "-m", "virtualenv", "-q", str(path)]) != 0:
        return None
    return path / "bin" / "python"


def pip(step: str, python: Path, *args: str) -> int:
    return sh(step, [str(python), "-m", "pip", "install", "-q", *args], timeout=3600)


def marker_setup() -> Path | None:
    python = make_venv("marker")
    if python is None or pip("marker:install", python, *MARKER_PINS) != 0:
        return None
    probe = "import torch; print(torch.__version__, torch.cuda.is_available()); print(torch.cuda.get_device_name(0))"
    if sh("marker:cuda", [str(python), "-c", probe]) != 0:
        # pip's default torch may target a CUDA newer than the driver: take the cu126 build instead.
        pip("marker:torch-cu126", python, "--force-reinstall", *TORCH_CU126)
        if sh("marker:cuda-retry", [str(python), "-c", probe]) != 0:
            return None
    sh("marker:versions", f"{python} -m pip list 2>/dev/null | grep -i -E '^(marker-pdf|surya-ocr|torch|transformers) '")
    return python


def paddle_setup() -> Path | None:
    python = make_venv("paddle")
    if python is None or pip("paddle:install-gpu", python, *PADDLE_GPU) != 0 or \
            pip("paddle:install", python, *PADDLE_PINS) != 0:
        return None
    probe = ("import paddle; paddle.utils.run_check(); "
             "print(paddle.__version__, paddle.device.cuda.get_device_capability())")
    if sh("paddle:cuda", [str(python), "-c", probe]) != 0:
        return None
    sh("paddle:versions", f"{python} -m pip list 2>/dev/null | grep -i -E '^(paddlepaddle-gpu|paddleocr|paddlex) '")
    return python


def leg(name: str, python: Path, *args: str, cap: float) -> int:
    if remaining() < 900:
        log("leg-skipped", leg=name, reason="time budget")
        return -2
    log("leg-start", leg=name)
    rc = sh(f"leg:{name}", [str(python), str(BENCH / "run_contender.py"), *args, "--device", "cuda"],
            env=ENV, timeout=int(min(cap, remaining() - 600)))
    log("leg-end", leg=name, rc=rc)
    return rc


def main() -> None:
    if not setup():
        return
    sh("env:nvidia-smi", "nvidia-smi")
    sh("env:cpu", "nproc; free -g; df -h /kaggle/working /tmp")
    sh("env:python", [sys.executable, "--version"])
    sampler = subprocess.Popen("nvidia-smi --query-gpu=timestamp,memory.used,utilization.gpu --format=csv,noheader -l 1 "
                               f"> {OUT / 'gpu-mem.csv'}", shell=True)

    pythons = {"marker": marker_setup(), "paddle": paddle_setup()}
    ready = [c for c in CONTENDERS if pythons[VENV_OF[c]] is not None]
    log("ready", contenders=ready)

    # 1. The seeded sample for every contender: comparable even if pass 2 is cut.
    for name in ready:
        leg(f"{name}-sample", pythons[VENV_OF[name]], name, "--sample", SAMPLE, cap=3 * 3600)
    # 2. The whole set, sharing out what time is left.
    for i, name in enumerate(ready):
        leg(f"{name}-all", pythons[VENV_OF[name]], name, cap=remaining() / (len(ready) - i))

    sampler.terminate()
    shutil.copytree(BENCH / "outputs", OUT / "pages", dirs_exist_ok=True)
    # Kaggle keeps all of /kaggle/working as the kernel's output: leave only the results.
    shutil.rmtree(REPO, ignore_errors=True)
    shutil.make_archive(str(WORK / "outputs"), "zip", OUT)
    log("done")


if __name__ == "__main__":
    main()
