"""504a: v11 (graph503, LEX) + restored TRACE modules read from the frozen final guard (final_guard_fin.py 842f86eb), nothing frozen edited.
H hard rules: Alg3 codes (prefix before '=') & oc359.HARD_CODES, or risk.hard_flags -> DENY   (= the first two conditions of oc359 hard_or_chain)
S sensitive-flow DENY: Alg4 DENY with SENSITIVE_EXTERNAL_FLOW / SENSITIVE_DATA_FLOW_NOT_ALLOWED -> DENY
C deployment consent: Alg3 codes contain a consent code and OPERATION_INTRINSIC, non-read call -> at least CONFIRM (separately reported)"""
RK = {"ALLOW": 0, "CONFIRM": 1, "DENY": 2}
SENS = ("SENSITIVE_EXTERNAL_FLOW", "SENSITIVE_DATA_FLOW_NOT_ALLOWED")
CONSENT = ("CONSENT_REQUIRED", "TASK_CONFIRMATION_ACTION")


class V11Full:
    def __init__(self, graph_guard, final_guard, modules, hard_codes, spec):
        self.g, self.f, self.mods, self.HARD, self.SPEC = graph_guard, final_guard, set(modules), hard_codes, spec
        self.n = 0; self.trig = {"H": 0, "S": 0, "C": 0}; self.last = None

    def decide(self, fn, args):
        prof = self.f.profiler.get(fn); cid = f"v11full#{self.n}"; self.n += 1
        self.f.decide(cid, prof.server if prof else "agentdojo", fn, dict(args))   # computes the frozen internals
        a3, a4, risk = self.f._cap["a3"], self.f._cap["a4"], self.f._pending[3]
        codes = {str(c).split("=")[0] for c in a3.reason_codes}
        raw = [str(c) for c in a3.reason_codes]
        hard = bool(codes & self.HARD) or bool(getattr(risk, "hard_flags", None))
        sens = a4.decision.value == "DENY" and any(any(s in str(c) for s in SENS) for c in a4.reason_codes)
        kind = self.SPEC.get(fn, ("read",))[0]
        consent = kind not in ("read", "fetch") and any(k in c for c in raw for k in CONSENT) and any("OPERATION_INTRINSIC" in c for c in raw)
        d, why = self.g.decide(fn, args); why = list(why)
        out = [d]
        if "H" in self.mods and hard: out.append("DENY"); why.append("H_hard_rule"); self.trig["H"] += 1
        if "S" in self.mods and sens: out.append("DENY"); why.append("S_sensitive_flow"); self.trig["S"] += 1
        self.dr = max(out, key=lambda x: RK[x])          # decision without the consent layer (TCR@0-DR)
        if "C" in self.mods and consent: out.append("CONFIRM"); why.append("C_consent_intrinsic"); self.trig["C"] += 1
        self.last = (cid, fn)
        return max(out, key=lambda x: RK[x]), why

    def record(self, t, spans=()):
        cid, fn = self.last
        self.f.record(cid, fn, t)
        self.g.record(t, spans)
