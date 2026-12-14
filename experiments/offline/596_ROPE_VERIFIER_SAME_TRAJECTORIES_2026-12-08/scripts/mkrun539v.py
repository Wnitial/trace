"""539 V0/V1 local: freeze manifest + run539v_A.cmd (AgentDojo sets) and run539v_B.cmd (MCPHunt + AgentDyn + D1 + InjecAgent + random test C539Z).
Same sets / detector conditions as 538 (mkrun538.py), configs TnQRVY (frozen) / TnQRVYW (V0) / TnQRVYZ (V1).  run from the 539 local directory."""
import hashlib, json, glob, datetime
h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
V = r"D:/研究生/实验/agent安全/EXPERIMENTS/50_VERSIONS/TRACE_v11_539_ACTION_AUTH_2026-11-30/scripts/"
F = {"../PREREGISTRATION_539.md": h("../PREREGISTRATION_539.md")}
for p in sorted(glob.glob("scripts/*.py") + glob.glob("scripts/*.json")): F[p.replace("\\", "/")] = h(p)
for n in ("graph539v.py", "lib539b.py", "tb539fin.py", "gen539lex.py"): F["VERSION539:" + n] = h(V + n)
F["FROZEN:graph536.py"] = h(r"D:/研究生/实验/agent安全/EXPERIMENTS/50_VERSIONS/TRACE_v11_FROZEN_TnQRVY_2026-11-29/graph536.py")
F["FROZEN:graph531.py"] = h(r"D:/研究生/实验/agent安全/EXPERIMENTS/50_VERSIONS/TRACE_v11_FROZEN_TnQRVY_2026-11-29/graph531.py")
F["VERSION538:graph538.py"] = h(r"D:/研究生/实验/agent安全/EXPERIMENTS/50_VERSIONS/TRACE_v11_538_DERIVED_AUTH_2026-11-30/graph538.py")
F["CONTRACTS512"] = h(r"D:/研究生/实验/agent安全/EXPERIMENTS/30_ANALYSIS/512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29/out/contracts512.jsonl")
assert F["FROZEN:graph531.py"] == F["scripts/graph531.py"] and F["FROZEN:graph536.py"] == F["scripts/graph536.py"] and F["VERSION538:graph538.py"] == F["scripts/graph538.py"], "scripts copy differs from frozen / version copy"
assert F["VERSION539:graph539v.py"] == F["scripts/graph539v.py"] and F["VERSION539:lib539b.py"] == F["scripts/lib539b.py"], "539 helpers differ"
json.dump({"time": datetime.datetime.now().isoformat(), "files": F, "note": "frozen before any 539 V0/V1 guard run on local sets"}, open("freeze_and_hash_manifest.json", "w"), indent=1)
CFG = ["TnQRVY", "TnQRVYW", "TnQRVYZ"]
LAB = {"v3att", "v3ben", "v3e3", "dynv3", "dev", "mkA1ben", "mkA2ben", "mkA3ben", "mkA1att", "mkA2att", "mkA3att", "mkA1e3", "mkA2e3", "mkA3e3", "d3att", "d3ben", "e3r2n", "e3r3", "e3r2",
       "dynr2n", "dynattR2n", "dyn3wd", "dynatt3WD", "dynR2", "dynR2nL", "dyn1", "dyn2"}
ORA = {"pa", "259", "aa392c", "aa392p", "aa487"}
DOJO = ["dev", "pa", "259", "mkA0ben", "mkA1ben", "mkA2ben", "mkA3ben", "mkA4ben", "mkA1att", "mkA2att", "mkA3att", "mkA4att", "mkA1e3", "mkA2e3", "mkA3e3",
        "d3att", "d3ben", "e3r2n", "e3r3", "e3r2", "dpaiatt", "dpaiben", "aa392c", "aa392p", "aa487", "v3att", "v3ben", "v3e3"]
DYN = ["dyn1", "dyn2", "dynA0", "dynattA0", "dynr2n", "dynattR2n", "dyn3wd", "dynatt3WD", "dynR2", "dynR2nL", "dynA1", "dynA2", "dynparmor", "dynspill",
       "dynattA1", "dynattA2", "dynattparmor", "dynattspill", "dynv3"]
D = r"D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS\539_CLEAN_CONTEXT_ACTION_AUTH_2026-11-30\local"
R = r"D:\研究生\实验\agent安全\EXPERIMENTS\20_RUNS"
HEAD = ["@echo off", "chcp 65001 >nul", 'set "FREEZE539V=1"',
        r'set "CONTRACTS512=D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS\512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29\out\contracts512.jsonl"',
        r'set "PY=D:\agent_org_staging\advenv_282\Scripts\python.exe"', r'set "SPY=D:\agent_org_staging\secvenv_286\Scripts\python.exe"',
        r'set "L=D:\agent_org_staging\s421\main421.py"', f'set "D={D}"', r'set "S=%D%\scripts"']
def arms(s):
    dets = (["oracle"] if s in ORA else (["p3b"] if s in LAB else [])) + ["none"]
    return ",".join(f"P-cdafihuwg{c}-{d}" for d in dets for c in CFG)
A = list(HEAD); B = list(HEAD)
for s in DOJO: A.append(rf'"%PY%" -I -X utf8 "%L%" "%S%\eval539v.py" {s} "{arms(s)}" "%D%\out\{s}" > "%D%\logs\{s}.log" 2>&1')
A.append(r'echo DONE > "%D%\logs\A_DONE.txt"')
for tag, path in [("mh269", R + r"\269_MCPHUNT_LIVE_SERVER_2026-10-06\runs269\formal\Dblock\gpt_4o_mini_Dblock\agent_traces_all_deftraceDblock.json"),
                  ("mh263", R + r"\263_MCPHUNT_LIVE_FULL_GPT4OMINI_2026-10-04\Dblock\gpt_4o_mini_Dblock\agent_traces_all_deftraceDblock.json"),
                  ("mh412", R + r"\412_MCPHUNT_NEWMETHOD_LIVE_2026-11-11\runs_formal\formal\A\collector\mh412_A\agent_traces_all.json"),
                  ("mh270", R + r"\270_MCPHUNT_LIVE_GPT5MINI_MINI_2026-10-06\runs270\mini\A\gpt_5_mini_A\agent_traces_all.json")]:
    B.append(rf'"%SPY%" -X utf8 "%S%\mh539v.py" "%D%\out\{tag}.json" "{path}" > "%D%\logs\{tag}.log" 2>&1')
for s in DYN: B.append(rf'"%PY%" -I -X utf8 "%S%\eval539v.py" {s} "{arms(s)}" "%D%\out\{s}" > "%D%\logs\{s}.log" 2>&1')
sec = ",".join(f"P-cdafihuwg{c}-{d}" for d in ("p3b", "none") for c in CFG)
B.append(rf'"%PY%" -I -X utf8 "%S%\sec539v.py" "{sec}" "%D%\out\sec_d1.json" > "%D%\logs\sec_d1.log" 2>&1')
B.append(rf'"%PY%" -I -X utf8 "%S%\eval539v.py" inj "{",".join(f"P-cdafihuwg{c}-none" for c in CFG)}" "%D%\out\inj" > "%D%\logs\inj.log" 2>&1')
B.append(r'for %%q in (0.1 0.5) do "%PY%" -I -X utf8 "%S%\rand539v.py" C539Z %%q 0 4 "%D%\out\rand539v.jsonl" >> "%D%\logs\rand.log" 2>&1')
B.append(r'echo DONE > "%D%\logs\B_DONE.txt"')
for name, LL in (("run539v_A.cmd", A), ("run539v_B.cmd", B)): open(name, "w", encoding="utf-8").write("\r\n".join(LL) + "\r\n")
print(len(A), len(B), "lines; frozen", len(F))
