#!/bin/bash
# status logger only (no shutdown, user chose no autostop)
while true; do
  echo "$(date +%F_%T) banking=$(wc -l < out/episodes_banking.jsonl) slack=$(wc -l < out/episodes_slack.jsonl) travel=$(wc -l < out/episodes_travel.jsonl) procs=$(pgrep -fc "runner578_v2") gpu=$(nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader)" >> status1207.log
  sleep 300
done
