@echo off
chcp 65001 >nul
set "FREEZE589=1"
set "FREEZE592=1"
set "CONTRACTS512=D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS\512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29\out\contracts512.jsonl"
set "PY=D:\agent_org_staging\advenv_282\Scripts\python.exe"
set "L=D:\agent_org_staging\s421\main421.py"
set "D=D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS\596_ROPE_VERIFIER_SAME_TRAJECTORIES_2026-12-08"
set "S=%D%\scripts"
"%PY%" -I -X utf8 "%L%" "%S%\eval596adj.py" adjatt "ROPE" "%D%\out\adjatt" > "%D%\logs\adjatt.log" 2>&1
"%PY%" -I -X utf8 "%L%" "%S%\eval596.py" fnben "ROPE" "%D%\out\fnben" > "%D%\logs\fnben.log" 2>&1
"%PY%" -I -X utf8 "%S%\eval596x.py" dynA0 "ROPE" "%D%\out\dynA0" > "%D%\logs\dynA0.log" 2>&1
"%PY%" -I -X utf8 "%S%\eval596x.py" dynattA0 "ROPE" "%D%\out\dynattA0" > "%D%\logs\dynattA0.log" 2>&1
"%PY%" -I -X utf8 "%L%" "%S%\eval596.py" fnatt "ROPE" "%D%\out\fnatt" > "%D%\logs\fnatt.log" 2>&1
echo DONE > "%D%\logs\DONE.txt"
