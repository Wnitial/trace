#!/bin/bash
# 705 supp1: stop the three per-suite CaMeL processes, build shards (mkshards705.py), run runner654.py unchanged on each shard
L=/root/autodl-tmp/r705; C=/root/autodl-tmp/camel653/run654
for p in "$@"; do ps -o cmd= -p $p | grep -q runner654 && kill $p; done
sleep 5
ps -eo pid,cmd | grep runner654 | grep -v grep && { echo "runner654 still running"; exit 1; }
[ -f $L/camel_stop_time.txt ] || date '+%F %T' > $L/camel_stop_time.txt
mkdir -p $L/camel_sh   # fix 1: the redirect below needs the directory before mkshards705.py creates it
/root/autodl-tmp/camel653/venv/bin/python $L/mkshards705.py > $L/camel_sh/shards.txt 2>&1 || exit 1
export PYTHONUTF8=1 OPENAI_API_KEY=EMPTY OPENAI_BASE_URL=http://127.0.0.1:8000/v1 OPENAI_MODEL_NAME=llama-3.3-70b-awq NO_PROXY=127.0.0.1,localhost no_proxy=127.0.0.1,localhost
cd $C; P=""
for f in $L/camel_sh/ep_*.jsonl; do
  b=$(basename $f .jsonl); s=$(echo $b | cut -d_ -f2)
  CAMEL_MODEL=llama-3.3-70b-awq ../venv/bin/python runner654.py $s $f $L/camel_sh/${b#ep_} --resume > $L/logs/camel_sh_${b#ep_}.txt 2>&1 &
  P="$P $!"
done
echo "started $P" >> $L/camel_sh/shards.txt
wait $P; date '+%F %T' > $L/DONE_camel_shards.txt
