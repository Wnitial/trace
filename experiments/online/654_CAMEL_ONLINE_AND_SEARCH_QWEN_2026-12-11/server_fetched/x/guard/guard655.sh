#!/bin/bash
# 12-11 idle guard: after a 25-min boot grace, shut down when vLLM has had no running/waiting request for 15 consecutive minutes.
L=/root/autodl-tmp/guard/guard655.log; idle=0; start=$(date +%s)
while true; do
  r=$(curl -s -m 5 http://127.0.0.1:8000/metrics | grep -E "^vllm:num_requests_(running|waiting)\{" | awk "{s+=\$2} END {print s+0}")
  el=$(( $(date +%s) - start ))
  if [ "${r:-0}" = "0" ] && [ $el -gt 1500 ]; then idle=$((idle+1)); else idle=0; fi
  echo "$(date "+%F %T") reqs=${r:-NA} idle_min=$idle" >> $L
  if [ $idle -ge 15 ]; then echo "$(date "+%F %T") SHUTDOWN idle 15 min" >> $L; sync; /usr/bin/shutdown -h now; fi
  sleep 60
done
