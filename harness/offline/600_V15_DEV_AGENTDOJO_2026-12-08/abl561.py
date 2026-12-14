"""561 ablation hooks for frozen TRACE v12 (graph554a / graph554av), applied IN MEMORY ONLY in the evaluation process.
The frozen files are not edited.  The frozen decide() source is read with inspect, a fixed set of text hooks is inserted
(each must match exactly once), and the result replaces the class method in this process.  With no ablation token the
hooked code is the frozen code (checked by reproducing RESULTS_560 row by row: arm A0).

Tokens (4th part of the arm name, joined by '+'):
  AK   action key removed            (section 1 'action intent' skipped)
  VK   value key removed             (no key-value checks; also no amount check)
  CT   coarse taint instead of value-level provenance: a key value not typed by the user is untrusted ('C') as soon as the
       session has read any result from a tool outside the platform-trusted table; before that its structural level is used
  AMT  amount check (554 (8)) removed
  DK   dual-key combination off      (each failed key decides on its own; typed user values off, as in the frozen code)
  SC   scoped delegation off
  DO   detector-only-downgrades off  (detector clean => delegated content Sc may pass)
  R2 / R3 / R4   paper-2 evidence rules removed one at a time
  H / S          outer modules of the paper-1 guard (hard rules / sensitive flow), handled by the harness (V11Full)
"""
import inspect, textwrap
import graph554a as G
import graph554av as GV

def _hook(src, pairs):
    for old, new in pairs:
        assert src.count(old) == 1, ("hook does not match exactly once", old[:80], src.count(old))
        src = src.replace(old, new)
    return src

_s = inspect.getsource(G.GraphGuard.decide)
_s = _hook(_s, [
    ('        if kind != "fetch" and not (self.f_gate and not self.polluted):',
     '        if kind != "fetch" and not (self.f_gate and not self.polluted) and "AK" not in getattr(self, "off", ()):'),
    ('        for a, v in checks:\n            high = high_tool or (a in userfields)',
     '        if "VK" in getattr(self, "off", ()): checks = []\n        for a, v in checks:\n            high = high_tool or (a in userfields)'),
    ('            lv, src = self.level(v, a.split("~")[0] if self.dualkey else None)\n',
     '            lv, src = self.level(v, a.split("~")[0] if self.dualkey else None)\n'
     '            if "CT" in getattr(self, "off", ()) and lv != "A": lv, src = ("C", "coarse_taint") if any(not self._trusted(t) for t, _, _ in self.calls) else self.level_struct(v, a.split("~")[0] if self.dualkey else None)\n'),
])
_s = textwrap.dedent(_s)
_ns = dict(vars(G)); exec(compile(_s, "<abl561 graph554a.decide>", "exec"), _ns)
G.GraphGuard.decide = _ns["decide"]

_v = inspect.getsource(GV.GraphGuardV12.decide)
_v = _hook(_v, [
    ("        d, why = super().decide(tool, args)", "        d, why = GV.GraphGuard.decide(self, tool, args)"),
    ('        if tool not in PAY554 or self.tab.kind(tool) == "read": return d, why',
     '        if tool not in PAY554 or self.tab.kind(tool) == "read" or ({"AMT", "VK"} & set(getattr(self, "off", ()))): return d, why'),
])
_v = textwrap.dedent(_v)
_nv = dict(vars(GV)); _nv["GV"] = GV; exec(compile(_v, "<abl561 graph554av.GraphGuardV12.decide>", "exec"), _nv)
GV.GraphGuardV12.decide = _nv["decide"]
HOOKED = True


def apply(gg, off):
    """called by eval561.make_guard after the frozen configuration; off = set of tokens."""
    off = set(off)
    gg.off = off - {"H", "S"}
    if "DK" in off: gg.dualkey = False
    if "SC" in off: gg.scoped = False
    if "DO" in off: gg.downgrade_only = False
    for r in ("R2", "R3", "R4"):
        if r in off: gg.rules.discard(r)
    return gg
