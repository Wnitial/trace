@echo off
chcp 65001 >nul
cd /d D:\agent_org_staging\s632
call D:\agent_org_staging\s244\live\run_with_keys_244.cmd "D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS\653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11\scripts\keys_bridge653.py" "D:\agent_org_staging\advenv_282\Scripts\python.exe" "D:\agent_org_staging\s632\main602.py" "D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS\653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11\scripts\live_ad_653.py" --out "D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS\653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11\online\out_NONE+melon_block" --episodes "D:\agent_org_staging\s632\ep602_s1.jsonl" --consent block --arm NONE --defense melon --resume --shard-file-tag s1 > "D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS\653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11\online\run_653_melon_s1.log" 2>&1
echo DONE > "D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS\653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11\online\DONE_melon_s1.txt"
