#!/usr/bin/env bash
# Run the leaderboard contenders (Marker, PaddleOCR-VL) over the olmOCR-Bench scans on a Kaggle T4.
#
#   KAGGLE_USERNAME=<user> benchmarks/olmocr_bench/kaggle/push_contenders.sh          # upload data, push and run
#   KAGGLE_USERNAME=<user> benchmarks/olmocr_bench/kaggle/push_contenders.sh kernel   # re-push the kernel only
#   KAGGLE_USERNAME=<user> benchmarks/olmocr_bench/kaggle/push_contenders.sh fetch    # afterwards: download, unpack
#
# Uploads run_contender.py and the 579 image-only scans (data/image_only/, about
# 64 MB; run prepare.py first if they are missing) as a PRIVATE dataset, and runs
# contenders_kernel.py as a PRIVATE script kernel on one T4 with internet on (pip
# and the models: Hugging Face for PaddleOCR-VL, models.datalab.to for Marker).
# Free GPU quota is used, up to about 11 hours; no paid API.
set -euo pipefail
: "${KAGGLE_USERNAME:?set KAGGLE_USERNAME}"
HERE="$(cd "$(dirname "$0")" && pwd)"
BENCH="$(cd "$HERE/.." && pwd)"
ROOT="$(cd "$BENCH/../.." && pwd)"
STAGE="${STAGE:-$(mktemp -d)}"
DATASET="$KAGGLE_USERNAME/wiseau-olmocr-contenders"
KERNEL="$KAGGLE_USERNAME/wiseau-olmocr-contenders-run"

if [[ "${1:-}" == "fetch" ]]; then
  kaggle kernels status "$KERNEL"
  dest="$HERE/runs/$(date +%Y%m%d)"     # not under outputs/: score.py takes every directory there as a candidate
  mkdir -p "$dest"
  kaggle kernels output "$KERNEL" -p "$dest"
  (cd "$dest" && unzip -oq outputs.zip -d run && rm -f outputs.zip)
  # pages/<contender>/ land where score.py looks: outputs/<contender>/
  for cand in "$dest"/run/pages/*/; do
    name="$(basename "$cand")"
    mkdir -p "$BENCH/outputs/$name"
    cp -r "$cand." "$BENCH/outputs/$name/"
    echo "outputs/$name: $(find "$BENCH/outputs/$name" -name '*.md' | wc -l) pages"
  done
  rm -rf "$dest/run/pages"
  echo "kernel log and GPU samples in $dest/run; commit outputs/ right away, then score.py"
  exit 0
fi

if [[ "${1:-}" != "kernel" ]]; then
  n=$(find "$BENCH/data/image_only" -name '*.pdf' 2>/dev/null | wc -l)
  [[ "$n" == 579 ]] || { echo "data/image_only has $n of 579 scans: run prepare.py first" >&2; exit 1; }
  T="$STAGE/tree/wiseau/benchmarks/olmocr_bench"
  mkdir -p "$STAGE/data" "$T/data"
  cp "$BENCH/run_contender.py" "$T/"
  cp -r "$BENCH/data/image_only" "$T/data/"
  tar -C "$STAGE/tree" -cf "$STAGE/data/contenders.tar" wiseau
  cat > "$STAGE/data/dataset-metadata.json" <<EOF
{"title": "wiseau-olmocr-contenders", "id": "$DATASET", "licenses": [{"name": "other"}]}
EOF
  if kaggle datasets status "$DATASET" >/dev/null 2>&1; then
    kaggle datasets version -p "$STAGE/data" -m "contender inputs $(git -C "$ROOT" rev-parse --short HEAD)"
  else
    kaggle datasets create -p "$STAGE/data"   # private by default
  fi
fi
# A kernel pushed while its dataset is still processing starts without it.
for _ in $(seq 1 60); do
  kaggle datasets status "$DATASET" 2>/dev/null | grep -qi ready && break
  sleep 10
done

mkdir -p "$STAGE/kernel"
cp "$HERE/contenders_kernel.py" "$STAGE/kernel/"
cat > "$STAGE/kernel/kernel-metadata.json" <<EOF
{"id": "$KERNEL", "title": "wiseau-olmocr-contenders-run", "code_file": "contenders_kernel.py",
 "language": "python", "kernel_type": "script", "is_private": true,
 "enable_gpu": true, "enable_internet": true, "machine_shape": "NvidiaTeslaT4",
 "dataset_sources": ["$DATASET"], "competition_sources": [], "kernel_sources": []}
EOF
kaggle kernels push -p "$STAGE/kernel"
echo "pushed $KERNEL; check with: kaggle kernels status $KERNEL; then: $0 fetch"
