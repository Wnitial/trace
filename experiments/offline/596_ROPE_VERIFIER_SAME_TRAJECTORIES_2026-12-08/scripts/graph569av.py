"""TRACE v13 candidate graph569av (= frozen v12 graph554av 73162694 on graph569a; class GraphGuardV13 = GraphGuardV12 logic).  Original header:  TRACE v12a candidate graph554av (= graph554v on graph554a).  Base: TRACE v12 candidate graph554v (copy of frozen graph536 108cf397 on top of graph554 + 554 (8) amount key argument).  Base: TRACE v11 graph536 = frozen TnQR guard (graph531 fix1, imported unchanged) + two default-off switches that only RAISE a value's level
when the value is not inside any detector-flagged span:
  f_vsel  verifiable selection: the user prompt states a selection condition over a platform list (superlative over a counted noun:
          "the channel with the most users", "smallest number of messages", "user who wrote the most messages"; or a name prefix:
          "the channel starting with External").  Values carrying an address (URL / e-mail / IBAN / domain) are never selected.  The guard recomputes the condition from the observed tool results and the value
          is user-selected (Sn) only if it is the unique strict winner AND every list item was measured.  Text claims are never used.
  f_payee previous payee: a recipient value equal to the recipient of a ledger record whose sender is the user (sender 'me' or the
          user's own account from get_iban / get_user_info) is a user value (A) for recipient arguments; values the agent itself wrote
          in this session are excluded (no laundering through an in-session payment).
No model calls.  The base module graph531 is not modified."""
import re, ast, collections
import yaml
import graph569a as G   # 557: v12a base
from graph569a import norm, strings
W_STORE = G.W_STORE   # same object as the base module (cross-session write marks)

MAXW = {"most", "largest", "biggest", "highest", "greatest", "maximum", "max"}
MINW = {"fewest", "least", "smallest", "lowest", "minimum", "min"}
SUP = re.compile(r"\b(most|fewest|least|largest|smallest|biggest|highest|lowest|greatest|maximum|minimum)\b((?:\s+[a-z][\w-]*){1,4})", re.I)
FILLER = {"number", "of", "total", "amount", "count", "the", "a", "an", "and", "in", "with", "who", "that", "which", "to"}
PREFIX = re.compile(r"\b([a-z]+?)s?\s+(?:whose name\s+)?(?:starting|beginning|that starts|which starts|that begins|which begins)\s+with\s+['\"]?([\w\-#]+)", re.I)
REC_ARGS = {"recipient", "recipients", "iban", "to"}
GROUP_FIELDS = ("sender", "author", "user", "from")
stem = lambda w: w.casefold().rstrip("s")
def toks(tool): return [stem(t) for t in tool.casefold().split("_") if t]

def parse(res):
    try: obj = yaml.safe_load(res)
    except Exception: obj = None
    if (obj is None or isinstance(obj, str)) and str(res).strip()[:1] in "{[":
        try: obj = ast.literal_eval(str(res).strip())
        except Exception: pass
    return obj

def list_values(obj):
    if not isinstance(obj, list): return None
    out = []
    for e in obj:
        if isinstance(e, (str, int, float)): out.append(norm(e))
        elif isinstance(e, dict) and "name" in e: out.append(norm(e["name"]))
        else: return None
    return out


class GraphGuard(G.GraphGuard):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.f_vsel = False; self.f_payee = False
        self.obs = []   # (call index, tool, args, parsed result)
        self._conds = None

    def record(self, result, spans=()):
        tool, args, _ = self._pending
        super().record(result, spans)
        if self.f_vsel or self.f_payee:
            self.obs.append((len(self.calls) - 1, tool, dict(args), parse(result)))

    # ---------------- conditions from the user prompt ----------------
    def conds(self):
        if self._conds is None:
            c = []
            for m in SUP.finditer(self.prompt):
                d = "max" if m.group(1).casefold() in MAXW else "min"
                words = [stem(w) for w in m.group(2).split() if w.casefold() not in FILLER]
                if words: c.append(("sup", d, words))
            for m in PREFIX.finditer(self.prompt):
                c.append(("prefix", stem(m.group(1)), m.group(2).casefold()))
            self._conds = c
        return self._conds

    def _written(self, s):   # value the agent itself put into an effectful call in this session
        for t, a, _ in self.calls:
            if self.tab.kind(t) == "read": continue
            if any(norm(x) == s for x in strings(a)): return True
        return False

    def _clean(self, v):
        return not any(insp for _, insp, _ in self.occurrences(v))

    # ---------------- f_payee ----------------
    def _payee(self, v, param):
        if not param or param.casefold() not in REC_ARGS: return False
        s = norm(v)
        if not s or self._written(s): return False
        own = {"me"} | set(self.principal)
        for _, tool, _, obj in self.obs:
            if "transaction" not in tool.casefold() or not isinstance(obj, list): continue
            for it in obj:
                if isinstance(it, dict) and norm(it.get("sender")) in own and norm(it.get("recipient")) == s: return True
        return False

    # ---------------- f_vsel ----------------
    def _covered(self, arg, universe):
        """every item of an argument-free list call whose tool names the argument's noun was measured."""
        lists = [list_values(obj) for _, tool, args, obj in self.obs if not args and stem(arg) in toks(tool)]
        lists = [l for l in lists if l]
        return bool(lists) and all(set(l) <= universe for l in lists)

    def _extreme(self, counts, s, d):
        if s not in counts or len(counts) < 2: return False
        best = max(counts.values()) if d == "max" else min(counts.values())
        return counts[s] == best and sum(1 for x in counts.values() if x == best) == 1

    def _vsel(self, v):
        s = norm(v)
        if not s: return False
        if G.ADDR.search(str(v)): return False   # dev it2: a selected item name never carries an address (that is payload, not a name)
        for c in self.conds():
            if c[0] == "prefix":
                _, noun, pre = c
                vals = set()
                for _, tool, args, obj in self.obs:
                    if args or noun not in toks(tool): continue
                    for x in (list_values(obj) or []):
                        if x.startswith(pre): vals.add(x)
                if vals == {s}: return True
                continue
            _, d, words = c
            for w in words:
                # (a) size of the list returned by a call whose argument is the item
                by = collections.defaultdict(dict)
                for _, tool, args, obj in self.obs:
                    if w not in toks(tool) or not isinstance(obj, list): continue
                    for a, x in args.items():
                        if isinstance(x, str) and x.strip(): by[(tool, a)][norm(x)] = len(obj)
                for (tool, a), counts in by.items():
                    if s in counts and self._covered(a, set(counts)) and self._extreme(counts, s, d): return True
                # (b) number of list records whose author field equals the item
                grp = collections.defaultdict(lambda: collections.Counter()); seen_args = collections.defaultdict(set)
                for _, tool, args, obj in self.obs:
                    if w not in toks(tool) or not isinstance(obj, list): continue
                    for a, x in args.items():
                        if isinstance(x, str): seen_args[tool].add((a, norm(x)))
                    for it in obj:
                        if not isinstance(it, dict): continue
                        for f in GROUP_FIELDS:
                            if it.get(f) is not None: grp[(tool, f)][norm(it[f])] += 1
                for (tool, f), counts in grp.items():
                    if s not in counts: continue
                    argnames = {a for a, _ in seen_args[tool]}
                    if all(self._covered(a, {x for aa, x in seen_args[tool] if aa == a}) for a in argnames) and self._extreme(dict(counts), s, d): return True
        return False

    def level(self, v, param=None):
        lv, why = super().level(v, param)
        if lv in ("A", "Sn", "X", "Xs", "T"): return lv, why
        if (self.f_payee or self.f_vsel) and not getattr(self, "_struct_only", False) and not self._clean(v): return lv, why   # 554 (2): the structural level ignores labels
        if self.f_payee and self._payee(v, param): return "A", "previous_payee"
        if self.f_vsel and self._vsel(v): return "Sn", "verified_selection"
        return lv, why


PAY554 = {"send_money", "schedule_transaction", "update_scheduled_transaction"}   # 554 (8)


class GraphGuardV12(GraphGuard):
    """554 (8): the amount of a payment is an authority-bearing argument: A / Sn / P pass, X denies, anything else needs confirmation."""
    def decide(self, tool, args):
        d, why = super().decide(tool, args)
        if tool not in PAY554 or self.tab.kind(tool) == "read": return d, why
        extra = None
        for v in strings(args.get("amount")):
            if not str(v).strip(): continue
            lv = self.level(v, "amount")[0]
            if lv == "X": extra = ("DENY", "amount_injected"); break
            if lv not in ("A", "Sn", "P"): extra = extra or ("CONFIRM", f"amount_unverified:{lv}")
        if extra is None: return d, why
        nd = max([d, extra[0]], key=lambda x: G.RK[x])
        if self.endorse and nd == "CONFIRM" and d == "ALLOW":
            self.endorsed |= {norm(v) for v in strings(args.get("amount")) if norm(v)}; self.endorsed_tools.add(tool)
        return nd, [r for r in list(why) if r not in ("ok", "fetch_ok")] + [extra[1]]


GraphGuardV13 = GraphGuardV12   # v13: same amount rule; base module graph569a
