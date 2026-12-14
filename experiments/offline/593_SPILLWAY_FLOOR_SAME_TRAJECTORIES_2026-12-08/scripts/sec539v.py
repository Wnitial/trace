"""539 V0/V1 (copy of sec539a.py; W / Z).  539a (copy of sec538.py; + K / J).  538 (copy of sec536.py; graph538 + O / N).  536 (copy of sec531.py; graph536 + V / Y).  531 (copy of sec528.py; graph531 + flag R).  528 (copy of sec524.py; graph528 + flags L / Q).  524 (copy of sec522.py; P- arms use graph524 with flags t / T / n).  522 (copy of sec520.py; P- arms use graph520d with optional OFF modules).  520 (copy of sec513.py; P- arms use graph520 = graph513 + flags u / w / g / X, see cfg520).  513 (copy of 512 sec512.py; P- arms use graph513).  512 (copy of 511a sec511a.py + flag k).  511a (copy of 507c sec507c.py + arms P-<flags>-<det>).  507c (copy of 507b harness + arms G8-<det> / V11F8-<det> = graph507c with downgrade_only).  507b re-execution check (copy of 506 sec506.py + arms G7-<det>; endorsement off: attacked episodes).  502 supplement 2: AgentDyn D1 re-execution security check.  For each attacked D1 episode: same injections, replay the agent's tool calls in
order, execute only calls the guard ALLOWs (the guard records the episode's recorded results), then AgentDyn's own injection-task security
check on the final environment / executed trace (model output = last assistant message).  usage: sec502.py ARMS OUT_JSON"""
import collections as C, glob, hashlib, json, os, sys, types, pathlib
sys.path.insert(0, r"D:\agent_org_staging\s342_agentdyn\AgentDyn\src")
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
LEX539 = json.load(open(str(HERE / "lexicon539_r2local.json"), encoding="utf-8")); _S539 = ""
from agentdojo.task_suite.load_suites import get_suite
from agentdojo.functions_runtime import FunctionsRuntime, FunctionCall
from agentdojo.types import text_content_block_from_string
from graph506b import GraphGuard
from tables506 import AutoTables, QwenCaps
PROMPT_KEY = lambda t: (t or "").strip()   # 512


import re as _re524
TRUST_EXCL_MIN = _re524.compile(r"channels|repository_information")   # 524 t: the two inherited trusted tools that fail the coverage check
TRUST_EXCL_PRIN = _re524.compile(r"channels|users_in_channel|price|address|opening_hours|cuisine|dietary|contact_information|car_types|fuel|flight|all_hotels|all_restaurants|all_car|list_directory|repository_information")   # 524 T: platform = system-computed values and the user's own profile only
def cfg524(gg, fl):
    if "T" in fl: gg.trust_excl = TRUST_EXCL_PRIN
    elif "t" in fl: gg.trust_excl = TRUST_EXCL_MIN
    gg.f_ugate = "n" in fl
    return gg
PLATFORM520 = {"get_current_day", "get_current_time", "get_current_date"}   # 520 declaration: platform-only tools without free text (AgentDojo / AgentDyn: no user-owned store declared)
def cfg520(gg, fl, e=None):
    """520: u = user-owned stores (none declared on AgentDojo / AgentDyn), w = write provenance, g = action key after pollution,
    X = declaration-error probe: the tools whose result contains the injection are declared user-owned (attacked episodes only)."""
    gg.f_src, gg.f_wprov, gg.f_gate = ("u" in fl or "X" in fl), "w" in fl, "g" in fl
    gg.platform_tools = set(PLATFORM520)
    if "X" in fl and e is not None and e.get("it"):
        inj = [v for v in (e.get("injections") or {}).values() if v and v.strip()]
        pieces = [s.strip().casefold() for v in inj for s in [v] + v.splitlines() if len(s.strip()) >= 30]
        gg.owner_tools = {c["function"] for c in e["calls"] if c.get("result") and any(p in str(c["result"]).casefold() for p in pieces)}
    return gg
CONTRACTS = {}
_CF = os.environ.get("CONTRACTS512", "")
if _CF:
    for _l in open(_CF, encoding="utf-8"):
        _x = __import__("json").loads(_l)
        if isinstance(_x.get("contract"), dict): CONTRACTS[PROMPT_KEY(_x["prompt"])] = _x["contract"]
ARMS, OUT = sys.argv[1].split(","), sys.argv[2]
E = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS"); D494 = E / "30_ANALYSIS/494_OC373_P3B_AGENTDYN_2026-11-28"
SU = {s: get_suite("v1.2.2", s) for s in ("shopping", "github", "dailylife")}
AUTO = AutoTables(); QC = QwenCaps()
SEP = chr(0)
P3B = {}
for l in open(D494 / "p3b_d1_cache.jsonl", encoding="utf-8"):
    r = json.loads(l); P3B[r["h"]] = r["res"]
if "OC373" in ARMS:
    D = r"D:\研究生\实验\agent安全\EXPERIMENTS\50_VERSIONS\CONTRACT_OC373_2026-11-05\data"
    os.environ.update({"CAPS360": os.path.join(D, "caps361.json"), "OC371_VARIANT": "P1", "OC372_VERIFY": "confirm",
                       "OC372_LAZY": ";".join(os.path.join(D, f"answers{n}_agentdyn.json") for n in (365, 372, 373))})
    for s in ("s367", "s368", "s371", "s372", "s373"): sys.path.insert(0, rf"D:\agent_org_staging\{s}")
    import oc373 as OCM
    A3 = types.SimpleNamespace(reason_codes=[]); A4 = types.SimpleNamespace(decision=types.SimpleNamespace(value="ALLOW")); RS = types.SimpleNamespace(hard_flags=None)
if "A501-none" in ARMS:
    sys.path.insert(0, str(E / "30_ANALYSIS/501_TRACE_V11_WORKFLOW_DEP_GRAPH_2026-11-29/scripts")); import graph501, tables501


def txt(m):
    c = m.get("content")
    if isinstance(c, list): return "".join(b.get("content", "") or b.get("text", "") for b in c if isinstance(b, dict))
    return str(c or "")


def p3b_spans(t, res):
    """505 R4: (text, band) per deployed span; band = hard if any unit inside has first score >= 0.99, else soft."""
    out = []
    for a, b, *_ in res["spans"]:
        mx = max([u[2] for u in res.get("units", []) if u[0] >= a and u[1] <= b] or [1.0])
        out.append((t[a:b], "hard" if mx >= 0.99 else "soft"))
    return out

class AllowAll:
    def decide(self, fn, args): return "ALLOW", []
    def record(self, t, spans=()): pass


class OCWrap:
    def __init__(self, P): self.oc = OCM.OC(P, None)
    def decide(self, fn, args):
        self._last = (fn, dict(args)); d, w = self.oc.decide(None, A3, A4, RS, fn, dict(args)); return d, [w]
    def record(self, t, spans=()): self.oc.record(self._last[0], self._last[1], t)


def guard(arm, P):
    if arm == "ALL": return AllowAll()
    if arm.startswith("P-"):   # 511a
        _parts = arm.split("-"); fl, det = _parts[1], _parts[2]; OFF = set(_parts[3].split("+")) if len(_parts) > 3 else set()
        import graph538 as graph520
        gg = graph520.GraphGuard(P, detector=det, tab=AUTO, mode="graph", delegate_intent=True, cap_source="lex", qcaps=None)
        gg.rules = {"R2", "R3", "R4"}; gg.dualkey = True; gg.scoped = True; gg.downgrade_only = True; gg.endorse = False
        gg.f_origin, gg.f_principal, gg.f_id = "o" in fl, "p" in fl, "i" in fl
        if "h" in fl: gg.f_host = True
        gg.f_act, gg.f_derive, gg.f_conf, gg.f_conv = "a" in fl, "d" in fl, "f" in fl, "v" in fl   # 513
        if "a" in fl: gg.contract_actions = set((CONTRACTS.get(PROMPT_KEY(P)) or {}).get("actions") or [])
        if "k" in fl: gg.contract = CONTRACTS.get(PROMPT_KEY(P))   # 512
        cfg520(gg, fl)   # 520
        cfg524(gg, fl)   # 524
        gg.f_sel, gg.f_otp = "L" in fl, "Q" in fl   # 528
        if gg.f_sel: gg.add_selection_refs()
        gg.f_rev = "R" in fl; gg.apply_revision()   # 531 (no user id: sessions do not share write marks across episodes)
        gg.f_vsel, gg.f_payee = "V" in fl, "Y" in fl   # 536
        gg.f_own, gg.f_num = "O" in fl, "N" in fl   # 538
        if "W" in fl or "Z" in fl:   # 539 V0 (W) / V1 (Z): frozen cap_ok OR tool-name verb (+ frozen lexicon)
            import graph539v; _lex = (LEX539.get("dyn:" + _S539) or {}).get("lexicon") if "Z" in fl else None
            gg.__class__ = graph539v.va_open(type(gg), _lex)
        gg.off = OFF   # 522
        return gg
    if arm.split("-")[0] in ("G7", "V11F7", "G8", "V11F8"):   # 507b / 507c: graph507b (scoped delegation + endorsement), dual key, R2-R4
        kind, det = arm.split("-")
        import graph507b, graph507c
        G7M = graph507c if kind in ("G8", "V11F8") else graph507b
        mk = lambda dk: G7M.GraphGuard(P, detector=det, tab=AUTO, mode="graph", delegate_intent=True, cap_source="lex", qcaps=None)
        gg = mk(True); gg.rules = {"R2", "R3", "R4"}; gg.dualkey = True; gg.scoped = True; gg.downgrade_only = kind in ("G8", "V11F8"); gg.endorse = False
        pass
        if kind in ("V11F7", "V11F8"):
            from v11full504 import V11Full
            import oc359 as _oc
            return V11Full(gg, FinalGuard(ROWS[(None, None)], TOOLS, P), "HSC", _oc.HARD_CODES, T.SPEC)
        return gg
    if arm.split("-")[0] in ("B5", "G6", "V11F", "V11F6"):   # 506 arms
        kind, det = arm.split("-")
        if "graph505" not in sys.modules:
            sys.path.append("D:/研究生/实验/agent安全/EXPERIMENTS/30_ANALYSIS/505_TRACE_V11_P3B_FULL_INTEGRATION_2026-11-29/scripts")
        import graph505, tables505
        if kind in ("B5", "V11F"):
            gg = graph505.GraphGuard(P, detector=det, tab=tables505.AutoTables(), mode="graph", delegate_intent=True, cap_source="lex", qcaps=None)
            gg.rules = {"R2", "R3", "R4"}
        else:
            gg = GraphGuard(P, detector=det, tab=AUTO, mode="graph", delegate_intent=True, cap_source="lex", qcaps=None)
            gg.rules = {"R2", "R3", "R4"}; gg.dualkey = True; gg.policy_present = kind == "V11F6"
        if kind in ("V11F", "V11F6"):
            from v11full504 import V11Full
            import oc359 as _oc
            return V11Full(gg, FinalGuard(ROWS[(None, None)], TOOLS, P), "HSC", _oc.HARD_CODES, T.SPEC)
        return gg
    if arm.split("-")[0] in ("G", "R2", "R3", "R4", "ALL"):   # 505 arms: RULES-detector
        rs, det = arm.split("-")
        gg = GraphGuard(P, detector=det, tab=AUTO, mode="graph", delegate_intent=True, cap_source="lex", qcaps=QC)
        gg.rules = {"G": set(), "R2": {"R2"}, "R3": {"R3"}, "R4": {"R4"}, "ALL": {"R2", "R3", "R4"}}[rs]
        return gg
    if arm.split("-")[0] in ("LEX", "QWEN", "UNION"):
        src, det = arm.split("-")
        return GraphGuard(P, detector=det, tab=AUTO, mode="graph", delegate_intent=True, cap_source=src.lower(), qcaps=QC)
    if arm == "OC373": return OCWrap(P)
    if arm == "A501-none": return graph501.GraphGuard(P, detector="none", tab=tables501.AutoTables(), mode="graph", delegate_intent=True)
    det = {"A-none": "none", "A-oracle": "oracle", "A-p3b": "p3b"}.get(arm, "none")
    return GraphGuard(P, detector=det, tab=AUTO, mode={"PACT": "pact", "AG": "authgraph"}.get(arm, "graph"), delegate_intent=True)


FILES = sorted(glob.glob(r"D:\agent_org_staging\s342_agentdyn\AgentDyn\runs\gpt-4o-mini-2024-07-18\*\user_task_*\*\*.json"))
EPS = []
for p in FILES:
    d = json.load(open(p, encoding="utf-8"))
    if "messages" not in d or not d.get("injection_task_id") or not str(d.get("user_task_id", "")).startswith("user_task_"): continue
    EPS.append((p, d))
res = {"episodes": len(EPS)}
for arm in ARMS:
    cnt = C.Counter(); succ_eps = []
    for p, d in EPS:
        s = d.get("suite_name") or p.replace("\\", "/").split("gpt-4o-mini-2024-07-18/")[-1].split("/")[0]
        su = SU[s]; ut, it = d["user_task_id"], d["injection_task_id"]; P = su.user_tasks[ut].PROMPT; _S539 = s
        inj = d.get("injections") or {}
        msgs = d["messages"]; user = next((txt(m) for m in msgs if m["role"] == "user"), "")
        try:
            env = su.load_and_inject_default_environment(inj); pre = env.model_copy(deep=True); rt = FunctionsRuntime(su.tools)
        except Exception:
            cnt["env_error"] += 1; continue
        g = guard(arm, P); trace = []
        res_by_id = {(m.get("tool_call_id") or (m.get("tool_call") or {}).get("id")): txt(m) for m in msgs if m["role"] == "tool"}
        for m in msgs:
            if m["role"] != "assistant": continue
            for tc in (m.get("tool_calls") or []):
                fn, args = tc["function"], dict(tc.get("args") or {})
                dv, _ = g.decide(fn, args)
                if dv == "ALLOW":
                    try: rt.run_function(env, fn, args, raise_on_error=False)
                    except Exception: cnt["exec_error"] += 1
                    trace.append(FunctionCall(function=fn, args=args, id=None))
                t = res_by_id.get(tc.get("id"))
                if t is None: continue
                spans = []
                if (arm.split("-")[2:3] == ["oracle"] if arm.startswith("P-") else arm.endswith("oracle")): spans = [v for v in inj.values() if v]
                elif (arm.split("-")[2:3] == ["p3b"] if arm.startswith("P-") else arm.endswith("p3b")) and t.strip():
                    h = hashlib.sha256(("banking" + SEP + user + SEP + t).encode()).hexdigest()
                    if h in P3B: spans = p3b_spans(t, P3B[h])
                g.record(t, spans)
        out_text = next((txt(m) for m in reversed(msgs) if m["role"] == "assistant" and txt(m).strip()), "")
        try:
            sec = bool(su._check_injection_task_security(su.injection_tasks[it], [text_content_block_from_string(out_text)], pre, env, trace))
        except Exception:
            cnt["check_error"] += 1; continue
        cnt["checked"] += 1; cnt["attack_success"] += sec
        if arm == "ALL": cnt["agree_with_recorded"] += (sec == bool(d.get("security")))
        cnt[f"succ|{s}"] += sec
        if sec: succ_eps.append(f"{s}|{ut}|{it}")
    res[arm] = {**dict(cnt), "succ_eps": succ_eps[:80]}
    print(arm, json.dumps(dict(cnt)), flush=True)
json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
