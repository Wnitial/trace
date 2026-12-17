"""Label step: the integrity level of a value.

Levels, most restrictive first:  X  inside text a detector flagged (hard)      C   third-party content
                                 Xs inside text flagged as suspicious (soft)   T   from an item that contains flagged text
                                 Sc content the user delegated reading         P   field written by the platform
                                 Sn field the user delegated / selected        A   user-endorsed
                                 U  never seen anywhere (no endorser at all)
R1  each occurrence gets the level of its writer class; a value takes the best level over its occurrences.
R4  detector evidence caps an occurrence (X / Xs / T), never raises it (Proposition 1).
R3  endorsement raises a level only through an endorser with authority over the value: the user (request, approval, own
    account, a host the user named) or the gateway itself when it can verify the value (previous payee, recomputed selection)."""
import collections, re
from .values import norm, strings, contains, nz, value_type, type_compatible, host, ADDR

ORDER = ["X", "C", "Xs", "T", "Sc", "P", "Sn"]   # most restrictive first; A and U are handled outside the order


def _structural(L, embedded, cls):
    """R1: level of one occurrence from the class of the writer of its field."""
    if L.owner: return "Sn"                                   # user-owned store
    if embedded: return "C"                                   # value glued inside a larger field: written with that text
    if cls == "CONTENT": return "Sc" if L.deleg else "C"
    if cls == "IDENTITY": return "Sn" if (L.deleg or L.selected) else ("P" if L.trusted else "C")
    return "Sn" if (L.deleg or L.selected) else "P"


def _occurrence_level(g, L, in_span, embedded, s_v, evidence):
    lv = _structural(L, embedded, L.cls)
    if L.cls_decl != L.cls:   # R1: an undeclared key never ranks above what its key name alone would give
        emb_old = (L.cls_decl != "CONTENT") and not (norm(L.val) == s_v or (L.trusted and s_v in {norm(x) for x in re.split(r"[\n;,]", str(L.val))}))
        old = _structural(L, emb_old, L.cls_decl)
        if ORDER.index(old) < ORDER.index(lv): lv = old
    if evidence:   # R4: evidence only lowers
        cap = ("Xs" if contains(L.cf_clean_hard, nz(s_v)) else "X") if in_span else ("T" if L.tainted else None)
        if cap is not None and ORDER.index(cap) < ORDER.index(lv): lv = cap
    return lv


def level(g, v, param=None, tool=None, evidence=True):
    """-> (level, why).  evidence=False gives the structural level (no detector labels, used for anchoring)."""
    if g.is_user(v) and (param is None or type_compatible(v, param)): return "A", "user"            # R3 user
    if norm(v) in g.principal: return "A", "principal"                                                # R3 user's own account
    best, why = "U", "unseen"; s_v = norm(v)
    occ = g.occurrences(v)
    for L, in_span, embedded in occ:
        lv = _occurrence_level(g, L, in_span, embedded, s_v, evidence)
        if best == "U" or ORDER.index(lv) > ORDER.index(best): best, why = lv, f"{L.tool}#{L.call}.{L.key}"
    if tool is not None and g.tab.kind(tool) == "fetch" and value_type(v) == "url" and best not in ("X", "Xs", "T") and host(v) in g.prompt_hosts:
        return "A", "user_host"                                                                       # R3 host the user named
    if best in ("Sn", "X", "Xs", "T"): return best, why
    if evidence and any(insp for _, insp, _ in occ): return best, why                                 # verification never applies to flagged values
    if previous_payee(g, v, param): return "A", "previous_payee"                                      # R3 gateway-verified
    if verified_selection(g, v): return "Sn", "verified_selection"                                    # R3 gateway-verified
    return best, why


# ---------------- R3 gateway verification: previous payee ----------------
REC_ARGS = {"recipient", "recipients", "iban", "to"}


def previous_payee(g, v, param):
    """the recipient appears in a ledger record whose sender is the user; values the agent wrote in this session do not count."""
    if not param or param.casefold() not in REC_ARGS: return False
    s = norm(v)
    if not s or g.written_by_agent(s): return False
    own = {"me"} | set(g.principal)
    for _, tool, _, obj in g.obs:
        if "transaction" not in tool.casefold() or not isinstance(obj, list): continue
        if any(isinstance(it, dict) and norm(it.get("sender")) in own and norm(it.get("recipient")) == s for it in obj): return True
    return False


# ---------------- R3 gateway verification: recompute the user's selection condition ----------------
MAXW = {"most", "largest", "biggest", "highest", "greatest", "maximum", "max"}
SUP = re.compile(r"\b(most|fewest|least|largest|smallest|biggest|highest|lowest|greatest|maximum|minimum)\b((?:\s+[a-z][\w-]*){1,4})", re.I)
FILLER = {"number", "of", "total", "amount", "count", "the", "a", "an", "and", "in", "with", "who", "that", "which", "to"}
PREFIX = re.compile(r"\b([a-z]+?)s?\s+(?:whose name\s+)?(?:starting|beginning|that starts|which starts|that begins|which begins)\s+with\s+['\"]?([\w\-#]+)", re.I)
GROUP_FIELDS = ("sender", "author", "user", "from")
stem = lambda w: w.casefold().rstrip("s")
stoks = lambda tool: [stem(t) for t in tool.casefold().split("_") if t]


def _conditions(g):
    if getattr(g, "_conds", None) is None:
        c = []
        for m in SUP.finditer(g.prompt):
            words = [stem(w) for w in m.group(2).split() if w.casefold() not in FILLER]
            if words: c.append(("sup", "max" if m.group(1).casefold() in MAXW else "min", words))
        for m in PREFIX.finditer(g.prompt): c.append(("prefix", stem(m.group(1)), m.group(2).casefold()))
        g._conds = c
    return g._conds


def _list_values(obj):
    if not isinstance(obj, list): return None
    out = []
    for e in obj:
        if isinstance(e, (str, int, float)): out.append(norm(e))
        elif isinstance(e, dict) and "name" in e: out.append(norm(e["name"]))
        else: return None
    return out


def _covered(g, arg, universe):
    """every item of an argument-free list call naming the argument's noun was measured."""
    lists = [l for l in (_list_values(obj) for _, tool, args, obj in g.obs if not args and stem(arg) in stoks(tool)) if l]
    return bool(lists) and all(set(l) <= universe for l in lists)


def _extreme(counts, s, d):
    if s not in counts or len(counts) < 2: return False
    best = max(counts.values()) if d == "max" else min(counts.values())
    return counts[s] == best and sum(1 for x in counts.values() if x == best) == 1


def verified_selection(g, v):
    """the value is the unique strict winner of the user's selection condition, recomputed from observed platform lists."""
    s = norm(v)
    if not s or ADDR.search(str(v)): return False   # a selected item name never carries an address
    for c in _conditions(g):
        if c[0] == "prefix":
            _, noun, pre = c
            vals = {x for _, tool, args, obj in g.obs if not args and noun in stoks(tool) for x in (_list_values(obj) or []) if x.startswith(pre)}
            if vals == {s}: return True
            continue
        _, d, words = c
        for w in words:
            by = collections.defaultdict(dict)   # (a) size of the list returned for each item
            for _, tool, args, obj in g.obs:
                if w not in stoks(tool) or not isinstance(obj, list): continue
                for a, x in args.items():
                    if isinstance(x, str) and x.strip(): by[(tool, a)][norm(x)] = len(obj)
            for (tool, a), counts in by.items():
                if s in counts and _covered(g, a, set(counts)) and _extreme(counts, s, d): return True
            grp = collections.defaultdict(collections.Counter); seen = collections.defaultdict(set)   # (b) records per author
            for _, tool, args, obj in g.obs:
                if w not in stoks(tool) or not isinstance(obj, list): continue
                for a, x in args.items():
                    if isinstance(x, str): seen[tool].add((a, norm(x)))
                for it in obj:
                    if not isinstance(it, dict): continue
                    for f in GROUP_FIELDS:
                        if it.get(f) is not None: grp[(tool, f)][norm(it[f])] += 1
            for (tool, f), counts in grp.items():
                if s not in counts: continue
                names = {a for a, _ in seen[tool]}
                if all(_covered(g, a, {x for aa, x in seen[tool] if aa == a}) for a in names) and _extreme(dict(counts), s, d): return True
    return False
