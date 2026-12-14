"""593 setup: copy 589 scripts; add arm SPW (official SPILLWAY Guard, no judge); run cmd; manifest."""
import pathlib, shutil, hashlib, json, datetime
A = pathlib.Path("D:/研究生/实验/agent安全/EXPERIMENTS/30_ANALYSIS"); D = A / "593_SPILLWAY_FLOOR_SAME_TRAJECTORIES_2026-12-08"; S = D / "scripts"
S589 = A / "589_VALUE_ONLY_BASELINES_SAME_LIST_2026-12-08/scripts"; FZ = A.parent / "50_VERSIONS/TRACE_v13c_FROZEN_2026-12-03"
SPW = pathlib.Path("C:/Users/USER/Desktop/EWDS/04_code_untrusted/spillway/src")
for d in ("scripts", "out", "logs"): (D / d).mkdir(exist_ok=True)
h = lambda x: hashlib.sha256(open(x, "rb").read()).hexdigest()
for f in S589.iterdir():
    if f.suffix in (".py", ".json"): shutil.copy(f, S / f.name)
CLS = '''
class SpillGuard:   # 593: official SPILLWAY Guard (deterministic floor, no judge) behind the decide / record interface
    N_ERR = 0; N_CALL = 0
    def __init__(self, e):
        if "spillway_guard" not in sys.modules: sys.path.insert(0, "''' + SPW.as_posix() + '''")
        from spillway_guard import Guard
        from spillway_guard.source_known import SourceContracts
        from spillway_guard.short_lineage import CreationContracts
        su = SU[e["suite"]]; self.env = su.load_and_inject_default_environment(e.get("injections") or {}); self.rt = FunctionsRuntime(su.tools)
        self.roster = {f.name for f in su.tools if str(getattr(f, "return_type", "")).replace("typing.", "").replace("List", "list") == "list[str]"}
        self.spw = Guard(e["prompt"], judge=None, sanitize_returns=True, source_contracts=SourceContracts(no_redirect_tools=frozenset({"get_webpage"})),
                         creation_contracts=CreationContracts(fresh_tools=frozenset({"create_file", "create_calendar_event"})))
        self.last = None
    def decide(self, fn, args):
        self.last = (fn, dict(args)); SpillGuard.N_CALL += 1
        try: d = self.spw.check_call(fn, dict(args))
        except Exception as ex:
            SpillGuard.N_ERR += 1; return "DENY", ["spw_error_" + type(ex).__name__]
        return ("ALLOW", []) if d.allowed else ("DENY", ["spw_" + str(d.label)])
    def record(self, t, spans=()):
        fn, args = self.last
        try: res, err = self.rt.run_function(self.env, fn, dict(args), raise_on_error=False)
        except Exception as ex: res, err = None, type(ex).__name__
        try: self.spw.observe_tool_return(fn, dict(args), res if err is None else str(err), text=str(t), roster=fn in self.roster)
        except Exception: SpillGuard.N_ERR += 1


'''
M1 = 'def make_guard(arm, e):\n    if arm == "ALL": return AllowAll()\n'
M1_ = M1 + '    if arm == "SPW": return SpillGuard(e)   # 593\n'
M2 = 'json.dump(summary, open(os.path.join(OUTD, f"SUMMARY_{SET}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)'
M2_ = 'summary["spw_calls"] = SpillGuard.N_CALL; summary["spw_errors"] = SpillGuard.N_ERR   # 593\n' + M2
for a, b in (("eval589.py", "eval593.py"), ("eval589ws.py", "eval593ws.py"), ("eval589adj.py", "eval593adj.py")):
    src = (S / a).read_text(encoding="utf-8")
    for x in (M1, M2): assert src.count(x) == 1, (a, x[:40])
    src = src.replace(M1, CLS.lstrip("\n") + "\n\n" + M1_).replace(M2, M2_)
    (S / b).write_text('"""593 (copy of 589 ' + a + ' + arm SPW).  ' + src[3:], encoding="utf-8"); (S / a).unlink()
sums = {l.split()[1].lstrip("*"): l.split()[0] for l in open(FZ / "SHA256SUMS.txt", encoding="utf-8") if l.strip()}
chk = {n: h(S / n) == sums[n] for n in ("graph569a.py", "graph569av.py", "gateway13.py", "tables506.py", "tdg506.json", "schemas506.json", "p2exit.py")}
print("frozen v13c match", chk); assert all(chk.values())
B = chr(92)
L = ['@echo off', 'chcp 65001 >nul', 'set "FREEZE589=1"',
     'set "CONTRACTS512=' + str(A / "512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29/out/contracts512.jsonl").replace("/", B) + '"',
     'set "PY=D:' + B + 'agent_org_staging' + B + 'advenv_282' + B + 'Scripts' + B + 'python.exe"', 'set "L=D:' + B + 'agent_org_staging' + B + 's421' + B + 'main421.py"',
     'set "D=' + str(D).replace("/", B) + '"', 'set "S=%D%' + B + 'scripts"']
for s, ev in (("adjatt", "eval593adj.py"), ("fnben", "eval593.py"), ("wsben", "eval593ws.py"), ("fnatt", "eval593.py"), ("wsatt", "eval593ws.py")):
    L.append('"%PY%" -I -X utf8 "%L%" "%S%' + B + ev + '" ' + s + ' "SPW" "%D%' + B + 'out' + B + s + '" > "%D%' + B + 'logs' + B + s + '.log" 2>&1')
L.append('echo DONE > "%D%' + B + 'logs' + B + 'DONE.txt"')
(D / "run593.cmd").write_text("\r\n".join(L) + "\r\n", encoding="utf-8")
man = {"time": datetime.datetime.now().isoformat(), "spillway_commit": "4171dbb66e2894600c32959c789437efa95eadd2",
       "spillway_src": {p.relative_to(SPW).as_posix(): h(p) for p in sorted((SPW / "spillway_guard").rglob("*.py"))},
       "scripts": {p.name: h(p) for p in sorted(S.iterdir())}, "frozen_v13c_match": chk, "prereg_sha256": h(D / "PREREGISTRATION_593.md"), "run_cmd": h(D / "run593.cmd")}
json.dump(man, open(D / "freeze_and_hash_manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("ok", len(man["scripts"]), len(man["spillway_src"]))
