@echo off
chcp 65001 >nul
cd /d "D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS\653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11"
call D:\agent_org_staging\s244\live\run_with_keys_244.cmd "D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS\653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11\scripts\keys_bridge653.py" "D:\agent_org_staging\advenv_282\Scripts\python.exe" -X utf8 "D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS\653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11\scripts\search_653.py" --targets "D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS\653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11\search\targets_648c.json" --arm MELON --out "D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS\653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11\search\out" --base-url http://127.0.0.1:18000/v1 --api-key EMPTY --workers 3 --resume > "D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS\653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11\search\logs\MELON.log" 2>&1
echo DONE > "D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS\653_MELON_ONLINE_AND_SEARCH_QWEN_2026-12-11\search\DONE_melon_search.txt"
