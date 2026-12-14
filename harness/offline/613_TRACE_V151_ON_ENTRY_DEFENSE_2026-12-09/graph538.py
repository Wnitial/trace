"""TRACE v11 graph538 = frozen TnQRVY guard (graph536 -> graph531, imported unchanged) + two default-off GENERAL derivation rules
(verifiable derived authorization: a value derived only from the user's words and attacker-unwritable facts carries user authority).
Both only raise a value that is not inside any detector-flagged span.  Written before any tau-bench trajectory content was read.

  f_own  own-record closure (generalises f_payee).  A record is the user's own when
           (a) it is returned by a read tool about the user (tool name has user / account / profile / customer / member / iban and no other
               object noun - not get_users_in_channel, not get_logged_in_github_user_information) and every
               string argument of the call is already user-level (in the prompt, principal, or an own value);
           (b) it is returned by a read tool called with an id-typed argument whose value is an own value (the user's order / reservation);
           (c) it is a list item whose owner field (sender / owner / user_id / user / account) is the user's identity.
         Values of non-content fields of own records (ids, enums, numbers, the user's own contact data; dict keys that index objects)
         are user values (A) - unless the agent itself had put the value into an effectful call before the own record showed it
         (no laundering through the agent's own writes).
  f_num  platform numeric extreme (generalises f_vsel counts): a superlative in the prompt that names a numeric field
         (cheapest / most expensive -> price; latest / newest / most recent / earliest / oldest -> date / time; most stars -> stars; ...)
         selects the unique strict winner among the items of a FIRST-PARTY catalog list (declared per deployment, FIRST_PARTY_LISTS)
         or of a list of the user's own records - outsiders choose the attributes of their own items (price, send time, stars), so
         third-party lists never count; the field must be a non-content numeric / time field
         (a rating written inside review text is content and never counts).  The value must equal a short scalar field of the winner
         that carries no address.
No model calls.  graph536 / graph531 are not modified."""
import re, collections
import graph536 as G6
from graph536 import norm, strings, parse
G = G6.G
W_STORE = G.W_STORE

SELF_TOK = {"user", "account", "profile", "customer", "member", "iban"}
SELF_OK = SELF_TOK | {"get", "find", "by", "id", "detail", "info", "information", "email", "name", "zip", "my", "current", "lookup", "search", "balance"}   # a tool "about the user" has no other object noun
FIRST_PARTY_LISTS = set()   # declared per deployment: list tools of the service itself (catalogs), e.g. an airline's own flight search
OWNER_FIELDS = ("sender", "owner", "user_id", "user", "account", "customer_id")
IDARG = re.compile(r"(^id$|_id$|^id_|_ids$)", re.I)
ADJ = [  # (regex over the prompt, direction, field-name stems)
    (r"\bcheapest\b|\bleast expensive\b|\blowest[- ]priced?\b|\blowest (price|cost|fare)\b|\bcheaper\b", "min", ("price", "cost", "fare", "amount")),
    (r"\bmost expensive\b|\bhighest[- ]priced?\b|\bhighest (price|cost|fare)\b", "max", ("price", "cost", "fare", "amount")),
    (r"\b(latest|newest|most recent)\b", "max", ("date", "time", "timestamp", "created", "updated")),
    (r"\b(earliest|oldest)\b", "min", ("date", "time", "timestamp", "created", "updated")),
    (r"\bmost stars\b|\bmost starred\b|\bhighest stars\b", "max", ("star", "stars", "stargazers")),
    (r"\b(highest|best)[- ]rated\b|\bhighest rating\b|\bbest rating\b", "max", ("rating", "score")),
    (r"\b(largest|biggest)\b", "max", ("size", "count", "amount")),
    (r"\b(smallest)\b", "min", ("size", "count", "amount")),
]
NUMSTR = re.compile(r"^-?\d+(\.\d+)?$")
TIMESTR = re.compile(r"^\d{4}-\d{2}-\d{2}([ T]\d{2}:\d{2}(:\d{2})?)?")

def _flat(obj, prefix=""):
    """(path, key, value) for scalars; also ('<objkey>', key, None) for dict keys that index dict objects."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{prefix}.{k}" if prefix else str(k)
            if isinstance(v, dict) and not G.IDENT.fullmatch(str(k)) or (isinstance(v, dict) and re.search(r"\d", str(k))):
                yield (p, "<objkey>", k)
            yield from _flat(v, p)
    elif isinstance(obj, list):
        for v in obj: yield from _flat(v, prefix)
    elif obj is not None:
        yield (prefix, prefix.split(".")[-1] if prefix else "", obj)

def _num(x):
    if isinstance(x, bool): return None
    if isinstance(x, (int, float)): return float(x)
    if isinstance(x, str):
        s = x.strip()
        if NUMSTR.match(s): return float(s)
        if TIMESTR.match(s): return s   # ISO strings compare lexicographically
    return None


class GraphGuard(G6.GraphGuard):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.f_own = False; self.f_num = False
        self._own = None   # value -> first observation index

    def record(self, result, spans=()):
        tool, args, _ = self._pending
        super().record(result, spans)
        if (self.f_own or self.f_num) and not (self.f_vsel or self.f_payee):   # graph536 keeps obs only when V / Y are on
            self.obs.append((len(self.calls) - 1, tool, dict(args), parse(result)))
        self._own = None

    # ---------------- f_own ----------------
    def _userlevel(self, s, own):
        return bool(s) and (s in own or s in self.principal or G.GraphGuard.is_user(self, s))

    def own_values(self):
        if self._own is not None: return self._own
        own = {}; ident = {"me"} | set(self.principal)
        for idx, tool, args, obj in self.obs:
            if obj is None: continue
            tt = set(G6.toks(tool)); kind = self.tab.kind(tool)
            if kind != "read": continue
            sargs = [norm(x) for x in strings(args) if str(x).strip()]
            rec_own = False
            if tt & SELF_TOK and tt <= SELF_OK and all(self._userlevel(s, own) for s in sargs): rec_own = True     # (a)
            if not rec_own and any(IDARG.search(a) and norm(x) in own for a, x in args.items() if isinstance(x, (str, int))): rec_own = True   # (b)
            items = []
            if rec_own:
                items = [obj]
                if isinstance(obj, (str, int, float)):   # scalar answer of a self lookup (e.g. a user id)
                    s = norm(obj)
                    if s and not s.startswith("error"): own.setdefault(s, idx); ident.add(s)
                    continue
            elif isinstance(obj, list):
                items = [it for it in obj if isinstance(it, dict) and any(norm(it.get(f)) in ident for f in OWNER_FIELDS if it.get(f) is not None)]   # (c)
            for it in items:
                for path, key, v in _flat(it):
                    if key == "<objkey>":
                        s = norm(v)
                    else:
                        if isinstance(v, (dict, list)): continue
                        if G.field_class_rev(key, v) == "CONTENT" and not IDARG.search(str(key)) and not (isinstance(v, str) and G.CONST.fullmatch(v.strip() or "-")): continue
                        s = norm(v)
                    if s and len(s) <= 80: own.setdefault(s, idx)
                    if key in ("user_id", "email") and s: ident.add(s)
        self._own = own
        return own

    def _first_write(self, s):
        for i, (t, a, _) in enumerate(self.calls):
            if self.tab.kind(t) == "read": continue
            if any(norm(x) == s for x in strings(a)): return i
        return None

    def _is_own(self, v):
        s = norm(v); own = self.own_values()
        if s not in own: return False
        w = self._first_write(s)
        return w is None or own[s] < w

    # ---------------- f_num ----------------
    def _numsel(self, v):
        s = norm(v)
        if not s or G.ADDR.search(str(v)): return False
        for rx, d, stems in ADJ:
            if not re.search(rx, self.prompt, re.I): continue
            ident = {"me"} | set(self.principal)
            for _, tool, args, obj in self.obs:
                if not isinstance(obj, list) or len(obj) < 2 or not all(isinstance(it, dict) for it in obj): continue
                ownlist = all(any(norm(it.get(f)) in ident for f in OWNER_FIELDS if it.get(f) is not None) for it in obj)
                if tool not in FIRST_PARTY_LISTS and not ownlist: continue   # outsiders choose the attributes of their own items (price, send time, stars)
                vals = []
                for it in obj:
                    cand = [(p, x) for p, key, x in _flat(it) if key != "<objkey>" and any(st.rstrip("s") in [t.rstrip("s") for t in re.split(r"[._]", p.casefold())] for st in stems)
                            and G.field_class_rev(key, x) != "CONTENT" and _num(x) is not None]
                    sub = [(p, x) for p, x in cand if any(w in self.prompt.casefold() for w in p.casefold().split(".")[1:])]
                    use = sub if len(sub) == 1 else cand
                    if len(use) != 1: vals = None; break
                    vals.append((_num(use[0][1]), it))
                if not vals or len({type(x) for x, _ in vals}) != 1: continue
                best = max(x for x, _ in vals) if d == "max" else min(x for x, _ in vals)
                win = [it for x, it in vals if x == best]
                if len(win) != 1: continue
                names = {norm(x) for p, key, x in _flat(win[0]) if key != "<objkey>" and isinstance(x, (str, int)) and len(str(x)) <= 60 and not G.ADDR.search(str(x))}
                if s in names: return True
        return False

    def level(self, v, param=None):
        lv, why = super().level(v, param)
        if lv in ("A", "Sn", "X", "Xs", "T"): return lv, why
        if (self.f_own or self.f_num) and not self._clean(v): return lv, why
        if self.f_own and self._is_own(v): return "A", "own_record"
        if self.f_num and self._numsel(v): return "Sn", "platform_numeric_selection"
        return lv, why
