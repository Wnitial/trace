#!/bin/bash
# 705 MELON (local, as 653/701): 3 shards, Llama through the ssh tunnel 127.0.0.1:18000, embeddings through OpenRouter
R="D:/研究生/实验/agent安全/EXPERIMENTS/20_RUNS/705_LLAMA70B_ONLINE_2026-12-20"
H="D:/研究生/实验/agent安全/EXPERIMENTS/20_RUNS/653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11/scripts/live_ad_653.py"
EPS=${EPS:-"D:/agent_org_staging/s632/ep602_s0.jsonl D:/agent_org_staging/s632/ep602_s1.jsonl D:/agent_org_staging/s632/ep602_s2.jsonl"}
OUT=${OUT:-"$R/melon/out_NONE+melon_block"}; LIM=${LIM:-0}
cd D:/agent_org_staging/s632 || exit 1
i=0
for e in $EPS; do
  ( python D:/agent_org_staging/s579/keys_or579.py "$R/scripts/keys_bridge705.py" D:/agent_org_staging/s632/main602.py "$H" \
      --out "$OUT" --episodes "$e" --consent block --arm NONE --defense melon --limit $LIM --resume --shard-file-tag s$i > "$R/melon/log_melon_s$i.txt" 2>&1; echo "rc=$? $(date '+%F %T')" > "$R/melon/DONE_melon_s$i.txt" ) &
  i=$((i+1))
done
wait
