#!/bin/bash
# 578 supplement 4: sharded launch (4 shards per suite). Credentials only from the launcher env; nothing printed.
cd /root/autodl-tmp/progent578
[ -n "$OPENAI_API_KEY" ] && [ -n "$OPENAI_BASE_URL" ] || { echo "no injected credentials"; exit 3; }
export CAP578=0.5
mkdir -p shards_o4mpol
venv/bin/python - <<'PY'
import json, collections
by = collections.defaultdict(list)
for l in open("episodes578.jsonl", encoding="utf-8"):
    by[json.loads(l)["suite"]].append(l)
for s, ls in by.items():
    for k in range(4):
        open(f"shards_o4mpol/{s}_{k}.jsonl", "w", encoding="utf-8").writelines(ls[k::4])
PY
(cd shards_o4mpol && sha256sum *.jsonl > SHA256SUMS && wc -l *.jsonl | tail -1)
for s in banking slack travel; do for k in 0 1 2 3; do
  mkdir -p out_o4mpol/shard$k
  setsid nohup venv/bin/python runner578_v3.py $s shards_o4mpol/${s}_$k.jsonl out_o4mpol/shard$k --resume > run_o4mpol_${s}_$k.log 2>&1 < /dev/null &
done; done
sleep 3; echo "launched $(pgrep -fc runner578_v3)"
