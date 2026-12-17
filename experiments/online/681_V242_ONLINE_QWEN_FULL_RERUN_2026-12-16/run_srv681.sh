#!/bin/bash
cd /root/autodl-tmp/r681; export PYTHONUTF8=1 TRACE_V24_CONTRACTS=/root/autodl-tmp/r681/contracts671.json OPENAI_API_KEY=EMPTY OPENAI_BASE_URL=http://127.0.0.1:8000/v1 OPENAI_MODEL_NAME=qwen3-30b-a3b-2507 NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
for c in all oracle; do for k in 0 1 2 3; do /root/autodl-tmp/bsx_venv_vllm/bin/python -u live_ad_681srv.py --out run/out_V242_$c --episodes srv_${c}_$k.jsonl --consent $c --arm V242 --resume --shard-file-tag srv$k > log_${c}_$k.txt 2>&1 & done; done
wait; echo "SRV681 DONE $(date)" > srv_done.txt
