#!/bin/bash
# 578 completion guard (user 12-07: shut down after the runs finish). Only schedules pack + shutdown; touches no experiment code or outputs.
D=/root/autodl-tmp/progent578; L=$D/guard578.log; P=/root/autodl-tmp/progent578_results_1207.tgz
ev(){ echo "$(date +%F_%T) $*" >> $L; }
ev "guard start"
reason=""
while true; do
  n=$(ps -eo args | grep -c "[r]unner578_v")
  newest=$(find $D/out $D/out_o4mpol -type f -newermt "-45 minutes" | head -1)
  if [ "$n" -eq 0 ]; then reason="ALL_DONE"; break; fi
  if [ -z "$newest" ]; then reason="STALL_45MIN procs=$n"; break; fi
  sleep 60
done
ev "trigger: $reason"
cd $D && tar czf $P out out_o4mpol out_o4mpol_smoke *.log status*.log episodes578.jsonl shards_o4mpol runner578_v2.py runner578_v3.py start_o4mpol_v2.sh 2>>$L
sha256sum $P > $P.sha256; ev "packed $(cat $P.sha256)"
for i in $(seq 1 30); do [ -f $D/FETCHED ] && { ev "fetched flag seen"; break; }; sleep 60; done
[ -f $D/FETCHED ] || ev "no fetched flag after 30 min; shutting down anyway (data stays on disk)"
ev "SHUTDOWN"; sync; /usr/bin/shutdown
