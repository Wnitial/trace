"""TRACE v13b gateway: three modules over one shared value-provenance graph.

    Module 1  Detection  (ENTRYDET; outside this file)  -> sentence-level labels, handed in through observe(result, labels)
    Module 2  Interception (TRACE)                    -> check(tool, args): ALLOW / CONFIRM / DENY with reasons
        2.1 value provenance        value key, amount key, cross-session write marks (w), merged revision (R), third-party-writable names (T)
        2.2 action authorisation    action key, delegated intent, dual-key combination
        2.3 verifiable relaxation   V, Y, Q, own-account values (p), user-named host (h), id relaxation (i); pollution gate (g, n, u)
        2.4 evidence only tightens  detector labels may only lower a value's level (downgrade-only), R2 / R3 / R4
        2.5 confidentiality         readers rule; the outer sensitive-flow module S lives in the AgentDojo harness (V11Full)
    Module 3  Provenance                              -> sources(value), explain(tool, args): read-only views of the same graph

The decision logic is the frozen-v12 code with the two v13 fixes (graph569a / graph569av); this file only groups the switches.
With all modules on, Gateway(...).guard is configured exactly like the evaluation arm P-cpihuwgTnQRVYM-<det>-SC+H
(checked row by row in 30_ANALYSIS/571).  Turning a module off is for module-level ablation only."""
import inspect, re, textwrap, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
if str(HERE) not in sys.path: sys.path.insert(0, str(HERE))
import graph569a as G
import graph569av as GV
from graph569a import strings, norm

ALL = ("2.1", "2.2", "2.3", "2.4", "2.5")
TRUST_EXCL = re.compile(r"channels|users_in_channel|price|address|opening_hours|cuisine|dietary|contact_information|car_types|fuel|flight|all_hotels|all_restaurants|all_car|list_directory|repository_information")
PLATFORM = {"get_current_day", "get_current_time", "get_current_date"}

# ---- module switches that are not plain flags: in-memory hooks on the v13 decide() (no hook active unless a module is off)
def _hook(src, pairs):
    for old, new in pairs:
        assert src.count(old) == 1, ("hook does not match exactly once", old[:70]); src = src.replace(old, new)
    return src
_s = inspect.getsource(G.GraphGuard.decide)
_s = _hook(_s, [
    ('        if kind != "fetch" and not (self.f_gate and not self.polluted):',
     '        if kind != "fetch" and not (self.f_gate and not self.polluted) and "2.2" in getattr(self, "modules", ALL):'),
    ('        for a, v in checks:\n            high = high_tool or (a in userfields)',
     '        if "2.1" not in getattr(self, "modules", ALL): checks = []\n        for a, v in checks:\n            high = high_tool or (a in userfields)'),
    ('        if recips and self.mode == "graph":   # 506b: always checked; policy only extends readers',
     '        if recips and self.mode == "graph" and "2.5" in getattr(self, "modules", ALL):   # 506b: always checked; policy only extends readers'),
])
_ns = dict(vars(G)); _ns["ALL"] = ALL; exec(compile(textwrap.dedent(_s), "<gateway13 decide>", "exec"), _ns)

G.GraphGuard.decide = _ns["decide"]   # base decide with module hooks; inert for guards without a `modules` attribute

class _Guard(GV.GraphGuardV13):
    def decide(self, tool, args):
        if "2.1" not in self.modules:   # the amount key belongs to value provenance: skip it with the module
            return G.GraphGuard.decide(self, tool, args)
        return GV.GraphGuardV13.decide(self, tool, args)
    def record(self, result, spans=()):
        return GV.GraphGuardV13.record(self, result, spans if "2.4" in self.modules else [])   # labels are evidence only through module 2.4

class Gateway:
    """One gateway per session (user task)."""
    def __init__(self, prompt, tab, detector="none", modules=ALL, owner_tools=(), store_of=None, user_id=None, endorse=False, contract_actions=None):
        self.modules = tuple(modules)
        g = _Guard(prompt, detector=detector if "2.4" in self.modules else "none", tab=tab, mode="graph", delegate_intent=True, cap_source="lex", qcaps=None)
        g.modules = self.modules
        # 2.2 action authorisation: dual-key combination
        g.dualkey = True
        # 2.4 evidence only tightens
        g.rules = {"R2", "R3", "R4"} if "2.4" in self.modules else set(); g.downgrade_only = True
        # deleted in v13b: SC (scoped delegation), a (contract actions), d, f, H
        g.scoped = False
        g.endorse = endorse
        # 2.3 verifiable relaxation (+ pollution gate)
        on3 = "2.3" in self.modules
        g.f_principal = g.f_id = g.f_host = on3
        g.f_src, g.f_gate, g.f_ugate = on3, on3, on3
        g.f_otp = on3
        g.platform_tools = set(PLATFORM)
        if owner_tools: g.owner_tools = set(owner_tools)
        if store_of is not None: g.store_of = store_of
        # 2.1 value provenance: write marks (w), merged revision (R), third-party-writable names (T)
        on1 = "2.1" in self.modules
        g.f_wprov = on1
        g.trust_excl = TRUST_EXCL if on1 else None
        g.f_rev = on1
        if user_id is not None: g.user_id = user_id
        g.apply_revision()
        g.f_vsel = g.f_payee = on3
        self.guard = g

    # ---- module 1 -> 2 interface: labels enter only as evidence (module 2.4)
    def observe(self, result, labels=()):
        self.guard.record(result, list(labels))

    # ---- module 2
    def check(self, tool, args):
        return self.guard.decide(tool, args)

    # ---- module 3: read-only views of the shared graph
    def sources(self, value):
        out = []
        for L, in_span, embedded in self.guard.occurrences(value):
            tool, args, _ = self.guard.calls[L.call]
            out.append({"call": L.call, "tool": L.tool, "item": L.item, "key": L.key, "flagged": bool(in_span), "embedded": bool(embedded)})
        return out

    def explain(self, tool, args):
        """text for a confirmation request: where each authority-bearing value came from."""
        kind, target, recip, cred = self.guard.tab.roles(tool, args)
        lines = []
        for a in target + recip + cred:
            for v in strings(args.get(a)):
                if not str(v).strip(): continue
                lv, why = self.guard.level(v, a)
                src = self.sources(v)
                where = "; ".join(f'{s["tool"]} #{s["call"]} field {s["key"]}' + (" (flagged by the detector)" if s["flagged"] else "") for s in src[:3]) or ("your request" if lv == "A" else "not seen anywhere")
                lines.append(f"{a} = {str(v)[:60]}  <- {where}")
        return "\n".join(lines)
