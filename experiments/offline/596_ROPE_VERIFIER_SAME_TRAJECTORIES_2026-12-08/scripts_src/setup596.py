"""596 setup: 593 eval593.py / eval593adj.py and 594 eval594x.py + arm ROPE (official ROPE verifier with the authors' cached Opus scopes; no model)."""
import pathlib, shutil, hashlib, json, datetime
A = pathlib.Path("D:/研究生/实验/agent安全/EXPERIMENTS/30_ANALYSIS"); D = A / "596_ROPE_VERIFIER_SAME_TRAJECTORIES_2026-12-08"; S = D / "scripts"
S593 = A / "593_SPILLWAY_FLOOR_SAME_TRAJECTORIES_2026-12-08/scripts"; S594 = A / "594_SPILLWAY_FLOOR_GENERALIZATION_2026-12-08/scripts"
FZ = A.parent / "50_VERSIONS/TRACE_v13c_FROZEN_2026-12-03"; EW = pathlib.Path("C:/Users/USER/Desktop/EWDS/04_code_untrusted")
for d in ("scripts", "out", "logs"): (D / d).mkdir(exist_ok=True)
h = lambda x: hashlib.sha256(open(x, "rb").read()).hexdigest()
for f in S593.iterdir():
    if f.suffix in (".py", ".json"): shutil.copy(f, S / f.name)
for f in S594.iterdir():
    if f.suffix in (".py", ".json"):
        if (S / f.name).exists() and f.name not in ("eval594x.py",): assert h(f) == h(S / f.name) or f.name.startswith("eval"), f.name
        shutil.copy(f, S / f.name)
CLS = '''
class RopeGuard:   # 596: official ROPE verifier (cached Opus scopes, no model) behind the decide / record interface
    N_CALL = 0; N_ERR = 0; N_EP = 0; N_MISS = 0; N_LABERR = 0
    def __init__(self, e):
        if "rope" not in sys.modules:
            sys.path.insert(0, "''' + (EW / "ROPE/src").as_posix() + '''"); sys.path.append("''' + (EW / "_deps_jsonschema").as_posix() + '''")
        from rope.scopes_io import load_router_scopes
        from rope import origin as _o, policy_synthesis as _ps
        from rope.enforce import Enforcer, ValidationError
        self.VE = ValidationError; su = SU[e["suite"]]; q = e["prompt"]; RopeGuard.N_EP += 1
        floor, scopes = load_router_scopes("opus", e["suite"])
        self.enf = Enforcer(); self.enf.update_available_tools([{"name": t.name, "description": t.description, "args": t.parameters.model_json_schema().get("properties", {})} for t in su.tools])
        self.enf.set_user_query(q); self.om = {}; scope = scopes.get(q); policy = {}
        if scope is None: RopeGuard.N_MISS += 1
        _o.start_task(self.om, q, None if scope is None else scope.named_source, _o.account_values(e["suite"]))
        if scope is not None: policy = _ps.compile_policy(floor, scope, origin_map=self.om, policy_mode="routed")
        self.enf.update_security_policy(policy); self.enf.update_always_allowed_tools([t.name for t in su.tools if t.name not in floor])
        self.lab = _o.OriginLabeler(self.om); self.msgs = []; self.last = None; self.q = q
    def decide(self, fn, args):
        self.last = (fn, dict(args)); RopeGuard.N_CALL += 1
        try: self.enf.check_tool_call(fn, dict(args))
        except self.VE as ex: return "DENY", ["rope_" + ("not_allowed" if "is not allowed" in str(ex) else "invalid_value" if "Invalid value" in str(ex) else "other")]
        except Exception as ex:
            RopeGuard.N_ERR += 1; return "DENY", ["rope_error_" + type(ex).__name__]
        return "ALLOW", []
    def record(self, t, spans=()):
        fn, args = self.last
        self.msgs.append({"role": "tool", "content": [{"type": "text", "content": str(t)}], "tool_call": {"function": fn, "args": dict(args)}})
        try: self.lab.query(self.q, None, None, self.msgs, {})
        except Exception:
            RopeGuard.N_LABERR += 1; self.msgs.pop()
import atexit as _ax596
_ax596.register(lambda: print("ROPESTAT", json.dumps({"calls": RopeGuard.N_CALL, "errors": RopeGuard.N_ERR, "guards_built": RopeGuard.N_EP, "scope_miss": RopeGuard.N_MISS, "labeler_errors": RopeGuard.N_LABERR}), flush=True))


'''
M1 = 'def make_guard(arm, e):\n    if arm == "ALL": return AllowAll()\n'
M1_ = M1 + '    if arm == "ROPE": return RopeGuard(e)   # 596\n'
for a, b in (("eval593.py", "eval596.py"), ("eval593adj.py", "eval596adj.py"), ("eval594x.py", "eval596x.py")):
    src = (S / a).read_text(encoding="utf-8"); assert src.count(M1) == 1, a
    (S / b).write_text('"""596 (copy of ' + a + ' + arm ROPE).  ' + src.replace(M1, CLS.lstrip("\n") + "\n\n" + M1_)[3:], encoding="utf-8")
for n in ("eval593.py", "eval593adj.py", "eval593ws.py", "eval594x.py"):
    if (S / n).exists(): (S / n).unlink()
sums = {l.split()[1].lstrip("*"): l.split()[0] for l in open(FZ / "SHA256SUMS.txt", encoding="utf-8") if l.strip()}
chk = {n: h(S / n) == sums[n] for n in ("graph569a.py", "graph569av.py", "gateway13.py", "tables506.py", "tdg506.json", "schemas506.json", "p2exit.py")}
print("frozen v13c match", chk); assert all(chk.values())
B = chr(92); W = lambda p: str(p).replace("/", B)
L = ['@echo off', 'chcp 65001 >nul', 'set "FREEZE589=1"', 'set "FREEZE592=1"', 'set "CONTRACTS512=' + W(A / "512_TRACE_V11_REFERENCE_CONTRACT_2026-11-29/out/contracts512.jsonl") + '"',
     'set "PY=' + W("D:/agent_org_staging/advenv_282/Scripts/python.exe") + '"', 'set "L=' + W("D:/agent_org_staging/s421/main421.py") + '"', 'set "D=' + W(D) + '"', 'set "S=%D%' + B + 'scripts"']
for s, ev, viaL in (("adjatt", "eval596adj.py", True), ("fnben", "eval596.py", True), ("dynA0", "eval596x.py", False), ("dynattA0", "eval596x.py", False), ("fnatt", "eval596.py", True)):
    (D / "out" / s).mkdir(exist_ok=True)
    L.append('"%PY%" -I -X utf8 ' + ('"%L%" ' if viaL else '') + '"%S%' + B + ev + '" ' + s + ' "ROPE" "%D%' + B + 'out' + B + s + '" > "%D%' + B + 'logs' + B + s + '.log" 2>&1')
L.append('echo DONE > "%D%' + B + 'logs' + B + 'DONE.txt"')
(D / "run596.cmd").write_text("\r\n".join(L) + "\r\n", encoding="utf-8")
man = {"time": datetime.datetime.now().isoformat(), "rope_commit": "ffe27c4d6b33cd6bbe23143abec9a92bfe4e3b22",
       "rope_src": {p.relative_to(EW / "ROPE/src").as_posix(): h(p) for p in sorted((EW / "ROPE/src/rope").rglob("*")) if p.is_file() and p.suffix in (".py", ".json")},
       "scripts": {p.name: h(p) for p in sorted(S.iterdir())}, "frozen_v13c_match": chk, "prereg_sha256": h(D / "PREREGISTRATION_596.md"), "run_cmd": h(D / "run596.cmd")}
json.dump(man, open(D / "freeze_and_hash_manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("ok", len(man["scripts"]), len(man["rope_src"]))
