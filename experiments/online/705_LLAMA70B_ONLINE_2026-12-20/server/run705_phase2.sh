#!/bin/bash
# 705 phase 2 (server part): no defence (live_ad_705srv.py, 4 shards) and CaMeL (runner654.py unchanged, one process per suite)
L=/root/autodl-tmp/r705; R=/root/autodl-tmp/r681; cd $L
export PYTHONUTF8=1 TRACE_V24_CONTRACTS=$R/contracts671.json OPENAI_API_KEY=EMPTY OPENAI_BASE_URL=http://127.0.0.1:8000/v1 OPENAI_MODEL_NAME=llama-3.3-70b-awq NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
P=""
for k in 0 1 2 3; do
  /root/autodl-tmp/bsx_venv_vllm/bin/python -u $L/live_ad_705srv.py --out $L/out_NONE_block --episodes $L/ep705_$k.jsonl --consent block --arm NONE --resume --shard-file-tag s$k > $L/logs/none_$k.txt 2>&1 &
  P="$P $!"
done
cd /root/autodl-tmp/camel653/run654
for s in banking slack travel; do
  CAMEL_MODEL=llama-3.3-70b-awq ../venv/bin/python runner654.py $s ep602.jsonl $L/camel --resume > $L/logs/camel_$s.txt 2>&1 &
  P="$P $!"
done
wait $P; date '+%F %T' > $L/DONE_phase2_server.txt
