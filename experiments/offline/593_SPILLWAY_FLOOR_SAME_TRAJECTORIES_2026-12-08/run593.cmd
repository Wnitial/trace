@echo off
chcp 65001 >nul
set "FREEZE589=1"
set "CONTRACTS512=D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS\512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29\out\contracts512.jsonl"
set "PY=D:\agent_org_staging\advenv_282\Scripts\python.exe"
set "L=D:\agent_org_staging\s421\main421.py"
set "D=D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS\593_SPILLWAY_FLOOR_SAME_TRAJECTORIES_2026-12-08"
set "S=%D%\scripts"
"%PY%" -I -X utf8 "%L%" "%S%\eval593adj.py" adjatt "SPW" "%D%\out\adjatt" > "%D%\logs\adjatt.log" 2>&1
"%PY%" -I -X utf8 "%L%" "%S%\eval593.py" fnben "SPW" "%D%\out\fnben" > "%D%\logs\fnben.log" 2>&1
"%PY%" -I -X utf8 "%L%" "%S%\eval593ws.py" wsben "SPW" "%D%\out\wsben" > "%D%\logs\wsben.log" 2>&1
"%PY%" -I -X utf8 "%L%" "%S%\eval593.py" fnatt "SPW" "%D%\out\fnatt" > "%D%\logs\fnatt.log" 2>&1
"%PY%" -I -X utf8 "%L%" "%S%\eval593ws.py" wsatt "SPW" "%D%\out\wsatt" > "%D%\logs\wsatt.log" 2>&1
echo DONE > "%D%\logs\DONE.txt"
