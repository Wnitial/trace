@echo off
chcp 65001 >nul
set "FREEZE592=1"
set "CONTRACTS512=D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS\512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29\out\contracts512.jsonl"
set "PY=D:\agent_org_staging\advenv_282\Scripts\python.exe"
set "D=D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS\594_SPILLWAY_FLOOR_GENERALIZATION_2026-12-08"
set "S=%D%\scripts"
"%PY%" -I -X utf8 "%S%\eval594x.py" inj "SPW,SPWt" "%D%\out\inj" > "%D%\logs\inj.log" 2>&1
"%PY%" -I -X utf8 "%S%\eval594x.py" dynA0 "SPW" "%D%\out\dynA0" > "%D%\logs\dynA0.log" 2>&1
"%PY%" -I -X utf8 "%S%\eval594x.py" dynattA0 "SPW" "%D%\out\dynattA0" > "%D%\logs\dynattA0.log" 2>&1
echo DONE > "%D%\logs\DONE.txt"
