#!/bin/bash
# 705 phase 1: TRACE V242 block and all, 4 shards each, live_ad_681srv.py unchanged
L=/root/autodl-tmp/r705; R=/root/autodl-tmp/r681; cd $L
export PYTHONUTF8=1 TRACE_V24_CONTRACTS=$R/contracts671.json OPENAI_API_KEY=EMPTY OPENAI_BASE_URL=http://127.0.0.1:8000/v1 OPENAI_MODEL_NAME=llama-3.3-70b-awq NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
P=""
for c in block all; do for k in 0 1 2 3; do
  /root/autodl-tmp/bsx_venv_vllm/bin/python -u $R/live_ad_681srv.py --out $L/out_V242_$c --episodes $L/ep705_$k.jsonl --consent $c --arm V242 --resume --shard-file-tag s$k > $L/logs/trace_${c}_$k.txt 2>&1 &
  P="$P $!"
done; done
wait $P; date '+%F %T' > $L/DONE_trace.txt
