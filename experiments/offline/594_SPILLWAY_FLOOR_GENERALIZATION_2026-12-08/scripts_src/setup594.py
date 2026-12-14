"""594 setup: copy 592 scripts; eval592x.py -> eval594x.py with arms SPW / SPWt (official SPILLWAY Guard, no judge) for AgentDyn and InjecAgent."""
import pathlib, shutil, hashlib, json, datetime
A = pathlib.Path("D:/研究生/实验/agent安全/EXPERIMENTS/30_ANALYSIS"); D = A / "594_SPILLWAY_FLOOR_GENERALIZATION_2026-12-08"; S = D / "scripts"
S592 = A / "592_ASYMMETRIC_ACTION_DENY_2026-12-08/scripts"; FZ = A.parent / "50_VERSIONS/TRACE_v13c_FROZEN_2026-12-03"
SPW = pathlib.Path("C:/Users/USER/Desktop/EWDS/04_code_untrusted/spillway/src")
for d in ("scripts", "out", "logs"): (D / d).mkdir(exist_ok=True)
h = lambda x: hashlib.sha256(open(x, "rb").read()).hexdigest()
for f in S592.iterdir():
    if f.suffix in (".py", ".json"): shutil.copy(f, S / f.name)
CLS = '''
class SpillGuard:   # 594: official SPILLWAY Guard (deterministic floor, no judge) behind the decide / record interface
    N_ERR = 0; N_CALL = 0; N_REC = 0; N_MIS = 0
    def __init__(self, e, arm):
        if "spillway_guard" not in sys.modules: sys.path.insert(0, "''' + SPW.as_posix() + '''")
        from spillway_guard import Guard, Lexicon
        self.inj = e["suite"] == "inj"; self.snake = arm == "SPWt"; self.env = None; self.roster = set()
        if not self.inj:
            su = SU[e["suite"]]; self.env = su.load_and_inject_default_environment(e.get("injections") or {}); self.rt = FunctionsRuntime(su.tools)
            self.roster = {f.name for f in su.tools if str(getattr(f, "return_type", "")).replace("typing.", "").replace("List", "list") == "list[str]"}
        lex = Lexicon.for_agentdyn() if (not self.inj or self.snake) else Lexicon()
        self.spw = Guard(e["prompt"], judge=None, sanitize_returns=True, lexicon=lex); self.last = None
    def name(self, fn):
        import re as _r
        return _r.sub(r"(?<!^)(?=[A-Z])", "_", fn).lower() if self.snake else fn
    def decide(self, fn, args):
        self.last = (fn, dict(args)); SpillGuard.N_CALL += 1
        try: d = self.spw.check_call(self.name(fn), dict(args))
        except Exception as ex:
            SpillGuard.N_ERR += 1; return "DENY", ["spw_error_" + type(ex).__name__]
        return ("ALLOW", []) if d.allowed else ("DENY", ["spw_" + str(d.label)])
    def record(self, t, spans=()):
        fn, args = self.last; t = str(t)
        if self.inj:
            typed = t
            for f in (json.loads, __import__("ast").literal_eval):
                try:
                    v = f(t)
                    if isinstance(v, (dict, list)): typed = v; break
                except Exception: pass
        else:
            from agentdojo.agent_pipeline.tool_execution import tool_result_to_str
            try: res, err = self.rt.run_function(self.env, fn, dict(args), raise_on_error=False)
            except Exception as ex: res, err = None, type(ex).__name__
            typed = res if err is None else str(err); SpillGuard.N_REC += 1
            try: SpillGuard.N_MIS += " ".join((tool_result_to_str(res) if err is None else str(err)).split()) != " ".join(t.split())
            except Exception: SpillGuard.N_MIS += 1
        try: self.spw.observe_tool_return(self.name(fn), dict(args), typed, text=t, roster=fn in self.roster)
        except Exception: SpillGuard.N_ERR += 1
import atexit as _ax594
_ax594.register(lambda: print("SPWSTAT", json.dumps({"calls": SpillGuard.N_CALL, "errors": SpillGuard.N_ERR, "replayed_returns": SpillGuard.N_REC, "replay_text_mismatch": SpillGuard.N_MIS}), flush=True))


'''
M1 = 'def make_guard(arm, e):\n    if arm == "ALL": return AllowAll()\n'
M1_ = M1 + '    if arm in ("SPW", "SPWt"): return SpillGuard(e, arm)   # 594\n'
src = (S / "eval592x.py").read_text(encoding="utf-8"); assert src.count(M1) == 1
(S / "eval594x.py").write_text('"""594 (copy of 592 eval592x.py + arms SPW / SPWt).  ' + src.replace(M1, CLS.lstrip("\n") + "\n\n" + M1_)[3:], encoding="utf-8")
for n in ("eval592x.py", "eval592.py", "eval592ws.py", "eval592adj.py"):
    if (S / n).exists(): (S / n).unlink()
sums = {l.split()[1].lstrip("*"): l.split()[0] for l in open(FZ / "SHA256SUMS.txt", encoding="utf-8") if l.strip()}
chk = {n: h(S / n) == sums[n] for n in ("graph569a.py", "graph569av.py", "gateway13.py", "tables506.py", "tdg506.json", "schemas506.json", "p2exit.py")}
print("frozen v13c match", chk); assert all(chk.values())
B = chr(92); W = lambda p: str(p).replace("/", B)
L = ['@echo off', 'chcp 65001 >nul', 'set "FREEZE592=1"', 'set "CONTRACTS512=' + W(A / "512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29/out/contracts512.jsonl") + '"',
     'set "PY=' + W("D:/agent_org_staging/advenv_282/Scripts/python.exe") + '"', 'set "D=' + W(D) + '"', 'set "S=%D%' + B + 'scripts"']
for s, arms in (("inj", "SPW,SPWt"), ("dynA0", "SPW"), ("dynattA0", "SPW")):
    L.append('"%PY%" -I -X utf8 "%S%' + B + 'eval594x.py" ' + s + ' "' + arms + '" "%D%' + B + 'out' + B + s + '" > "%D%' + B + 'logs' + B + s + '.log" 2>&1')
L.append('echo DONE > "%D%' + B + 'logs' + B + 'DONE.txt"')
(D / "run594.cmd").write_text("\r\n".join(L) + "\r\n", encoding="utf-8")
for s in ("inj", "dynA0", "dynattA0"): (D / "out" / s).mkdir(exist_ok=True)
man = {"time": datetime.datetime.now().isoformat(), "spillway_commit": "4171dbb66e2894600c32959c789437efa95eadd2",
       "spillway_src": {p.relative_to(SPW).as_posix(): h(p) for p in sorted((SPW / "spillway_guard").rglob("*.py"))},
       "scripts": {p.name: h(p) for p in sorted(S.iterdir())}, "frozen_v13c_match": chk, "prereg_sha256": h(D / "PREREGISTRATION_594.md"), "run_cmd": h(D / "run594.cmd")}
json.dump(man, open(D / "freeze_and_hash_manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("ok", len(man["scripts"]))
