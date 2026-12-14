W=/root/autodl-tmp/drift639; cd $W
for s in banking slack travel; do for k in 0 1 2; do
  OPENAI_API_KEY=EMPTY OPENAI_BASE_URL=http://127.0.0.1:8000/v1 nohup venv/bin/python runner639.py /root/autodl-tmp/untrusted639/DRIFT $s $W/ep_${s}_$k.jsonl $W/out/shard_${s}_$k --resume > $W/run_${s}_$k.log 2>&1 &
done; done
