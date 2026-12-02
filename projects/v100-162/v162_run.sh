#!/bin/bash
# V100-162 driver: 27B writes pytest tests for 200 MBPP modules, mutmut scores them.
set -u
SRV=/root/llama-fa/build/bin/llama-server
MODEL=/srv/media/models/qwen38-27b/Qwen3.8-27B-GSQ-RCO-IQ3_S.gguf
PORT=18382
LOG=/root/runs/V100-162
OUT=/srv/media/night/v100_162_results.jsonl
mkdir -p "$LOG"
date -u +%FT%TZ
stat -c "model_bytes=%s model_mtime=%y" "$MODEL"
sha256sum "$MODEL" | awk '{print "model_sha256", $1}'
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
"$SRV" --version 2>&1 | head -2
/root/venvs/mut/bin/pip show mutmut 2>/dev/null | head -2

nohup "$SRV" -m "$MODEL" -ngl 99 -c 8192 -t 10 --jinja --no-warmup --alias v162 \
  --port "$PORT" > "$LOG/server.log" 2>&1 &
SRV_PID=$!
echo "server pid=$SRV_PID"
ready=0
for i in $(seq 1 60); do
  if curl -s -m 2 "http://127.0.0.1:$PORT/health" | grep -q '"ok"'; then ready=1; break; fi
  sleep 3
done
if [ "$ready" != "1" ]; then
  echo SERVER_NOT_READY
  tail -20 "$LOG/server.log"
  kill "$SRV_PID" 2>/dev/null
  exit 4
fi
nvidia-smi --query-gpu=memory.used --format=csv,noheader

rm -f "$OUT"
/root/venvs/mut/bin/python /root/v162/v162_eval.py --base-url "http://127.0.0.1:$PORT" \
  --model v162 --limit 200 --out "$OUT" > "$LOG/eval.log" 2>&1
RC=$?
echo "HARNESS_RC=$RC"
tail -3 "$LOG/eval.log"

kill "$SRV_PID" 2>/dev/null
sleep 8
nvidia-smi --query-gpu=memory.used --format=csv,noheader

/root/venvs/mut/bin/python /root/v162/v162_summarize.py "$OUT" \
  /srv/media/night/v100_162_summary.json > "$LOG/summary.log" 2>&1
cat "$LOG/summary.log"
echo "=== DONE_V162 $(date -u +%FT%TZ) ==="
