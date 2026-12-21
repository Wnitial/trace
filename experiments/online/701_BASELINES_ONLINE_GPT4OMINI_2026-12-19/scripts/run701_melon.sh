#!/bin/bash
# 701 MELON full run: 3 shards in parallel (as 653), OpenRouter gpt-4o-mini via keys_or579.py -> keys_bridge701b.py -> main602.py -> live_ad_653.py
R="D:/研究生/实验/agent安全/EXPERIMENTS/20_RUNS/701_BASELINES_ONLINE_GPT4OMINI_2026-12-19"
H="D:/研究生/实验/agent安全/EXPERIMENTS/20_RUNS/653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11/scripts/live_ad_653.py"
export OPENAI_MODEL_NAME=openai/gpt-4o-mini-2024-07-18 PYTHONUTF8=1
cd D:/agent_org_staging/s632 || exit 1
for s in s0 s1 s2; do
  ( python D:/agent_org_staging/s579/keys_or579.py "$R/scripts/keys_bridge701b.py" D:/agent_org_staging/s632/main602.py "$H" \
      --out "$R/melon/out_NONE+melon_block" --episodes "D:/agent_org_staging/s632/ep602_$s.jsonl" --consent block --arm NONE --defense melon \
      --token-budget 2300000 --resume --shard-file-tag $s > "$R/melon/run_701_melon_$s.log" 2>&1; echo "rc=$? $(date '+%F %T')" > "$R/melon/DONE_melon_$s.txt" ) &
done
wait
