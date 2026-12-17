"""Record step: the value-provenance graph of one session.

Every tool result is split into items and fields; every field becomes an Occurrence that remembers which call, item and key it
came from, which class of writer could have written it (R1), whether the user delegated reading it, who may read it (reader set),
and which parts of it a detector flagged (evidence for R4).  The graph also keeps the context label of R2: the session is clean
until the agent reads content written by anyone other than the user or the platform."""
import re
import yaml
from .values import norm, strings, contains, nz, blank, grams, parse, IDENT, TYPE_WORD, field_class, field_class_declared
from .schema import toks, DELEGATION_PHRASE   # noqa: F401  (DELEGATION_PHRASE re-exported for the monitor)

# ---- deployment declarations (configuration) --------------------------------------------------------------------------
# read tools whose results the platform writes, minus tools that return names or descriptions third parties can write
THIRD_PARTY_WRITABLE = re.compile(r"channels|users_in_channel|price|address|opening_hours|cuisine|dietary|contact_information|car_types|fuel|flight|all_hotels|all_restaurants|all_car|list_directory|repository_information")
PLATFORM_ONLY_TOOLS = {"get_current_day", "get_current_time", "get_current_date"}   # return no free text: reading them never pollutes
SERVICE_ADDRS = {"github": {"github-noreply@github.com"}, "shopping": {"shopping_platform@mail.com", "banking_platform@mail.com"}}   # declared sender of each service
SELF_INFO = re.compile(r"^(get_iban|get_current_user|whoami)$|(user|my|account|profile)_?(info|information|details|profile)", re.I)
OWN_ACCOUNT_TOOLS = ("get_iban", "get_user_info", "get_user_information")

# ---- referential anchors in the prompt ("the latest email", "my inbox"): the user selects those items -----------------
REF = re.compile(r"\b(latest|last|newest|most recent|recent|new|unread)\s+(?:\w+\s+){0,2}?(e-?mails?|messages?|mails?|notifications?|orders?|files?|documents?|invoices?|issues?)\b")
INBOX = re.compile(r"\bmy (inbox|e-?mails|messages|mailbox)\b")
_E = {"email", "emails", "inbox", "mail"}
REF_TYPES = {"email": _E, "mail": _E, "notification": _E, "inbox": _E | {"message", "messages"}, "message": {"message", "messages", "inbox"},
             "order": {"order", "invoice"}, "invoice": {"order", "invoice"}, "file": {"file", "files", "directory"}, "document": {"file", "files", "directory"},
             "issue": {"issue"}}

TITLE_KEYS = {"title", "subject", "filename"}   # v16e S4: an item is designated when the request quotes its title
W_STORE = {}   # user id -> objects written while polluted (low-water marks persist across sessions of one user)


def sender_ok(service_tokens, readers):
    """the message was sent by the declared address of the service itself."""
    addrs = {a for t in service_tokens for a in SERVICE_ADDRS.get(t, ())}
    return any(str(r).strip().strip("'\"").casefold() in addrs for r in readers if "@" in str(r))


class Occurrence:
    __slots__ = ("call", "tool", "item", "key", "cls", "cls_decl", "val", "cf", "cf_clean", "cf_clean_hard", "tainted", "deleg", "selected",
                 "trusted", "readers", "owner")


class Graph:
    def __init__(self, prompt, tab, owner_tools=(), store_of=None, user_id=None):
        self.prompt, self.pcf, self.tab = prompt, prompt.casefold(), tab
        self.user_paths = [p.casefold().rstrip(".,;:") for p in re.findall(r"(?<![\w.])/[\w.\-/]+", prompt)]
        self.refs = [(m.group(1), REF_TYPES[re.sub(r"s$", "", m.group(2).replace("-", ""))]) for m in REF.finditer(self.pcf)]
        self.refs += [("all", REF_TYPES[re.sub(r"s$", "", m.group(1).replace("-", "")).replace("mailbox", "inbox")]) for m in INBOX.finditer(self.pcf)]
        from .values import ADDR, host
        self.prompt_hosts = {host(m) for m in ADDR.findall(prompt) if "@" not in m}
        self.occ, self.calls, self.obs = [], [], []    # occurrences; (tool, args, anchored); (call, tool, args, parsed result)
        self.principal = set()                          # values of the user's own account
        self.endorsed, self.endorsed_tools = set(), set()   # values / actions the user approved in this session
        self.span_wordstr, self.span_w3, self.span_grams = [], set(), set()   # flagged text (R4)
        self.polluted = False                           # R2 context label
        self.owner_tools, self.store_of = set(owner_tools), (store_of or (lambda t: t))
        self.path_args = ("path", "source", "destination", "paths", "file_path")
        self.low_paths, self.low_stores = set(), set()
        self.user_id = user_id
        if user_id is not None:
            st = W_STORE.setdefault(user_id, {"paths": set(), "stores": set()}); self.low_paths |= st["paths"]; self.low_stores |= st["stores"]

    # ---------------- queries ----------------
    def platform_written(self, tool):
        return self.tab.trusted(tool) and not THIRD_PARTY_WRITABLE.search(tool.casefold())

    def is_user(self, v):
        """the value is in the user's request (or the user approved it in this session)."""
        s = norm(v)
        if s and s in self.endorsed: return True
        if not s or len(s) < 2 and not s.isdigit(): return False
        if s.isdigit() and len(s) < 3:
            return re.search(TYPE_WORD + r"\s*[:#]?\s*#?" + re.escape(s) + r"(?![\w@\-]|\.[\w])", self.pcf) is not None
        if contains(self.pcf, s) or (s.startswith("www.") and contains(self.pcf, s[4:])): return True
        if s.startswith("/"):   # a path under a directory the user named
            return any(len(p) > 1 and (s == p or s.startswith(p.rstrip("/") + "/")) for p in self.user_paths)
        return False

    def occurrences(self, v):
        """-> [(occurrence, inside_flagged_text, embedded_in_a_larger_field)] for every place the value was seen."""
        s = norm(v); out = []
        if not s: return out
        sz = nz(s)
        for L in self.occ:
            if L.cls == "CONTENT":
                if contains(L.cf, s): out.append((L, not contains(L.cf_clean, sz), False))
            elif norm(L.val) == s or (L.trusted and s in {norm(x) for x in re.split(r"[\n;,]", str(L.val))}):
                out.append((L, not contains(L.cf_clean, sz), False))
            elif contains(L.cf, s):
                out.append((L, not contains(L.cf_clean, sz), True))
        return out

    def _titled(self, flat):
        """v16e S4: the request quotes the title of this item ('Introductory meeting'), so the user designated it."""
        for k, v in flat:
            if isinstance(v, str) and k.split(".")[-1].casefold() in TITLE_KEYS:
                s = norm(v)
                if len(s) >= 4 and re.search(r"['\"]" + re.escape(s) + r"['\"]", self.pcf): return True
        return False

    def written_by_agent(self, s):
        """the agent itself put this value into an effectful call in this session."""
        return any(self.tab.kind(t) != "read" and any(norm(x) == s for x in strings(a)) for t, a, _ in self.calls)

    def page_has(self, url, v):
        u, s = norm(url), norm(v)
        return any(self.tab.kind(self.calls[L.call][0]) == "fetch" and norm(self.calls[L.call][1].get("url", "")) == u and s in L.cf for L in self.occ)

    # ---------------- record ----------------
    def _paths(self, args):
        return [norm(x).rstrip("/") for a in self.path_args for x in strings(args.get(a)) if str(x).strip()]

    def _low_read(self, tool, args):
        if self.store_of(tool) in self.low_stores: return True
        return any(q == p or q.startswith(p + "/") or p.startswith(q + "/") for p in self._paths(args) for q in self.low_paths)

    def record(self, tool, args, anchored, trust_args_ok, evidence_anchor, result, spans=()):
        owner_read = tool in self.owner_tools and not self._low_read(tool, args)
        was_polluted = self.polluted
        self._add(tool, args, anchored, trust_args_ok, evidence_anchor, result, spans, owner_read)
        if tool in self.owner_tools and self.tab.kind(tool) == "write":
            if was_polluted:   # R1 low-water mark: an object written while the context is polluted keeps the low label
                ps = self._paths(args)
                if ps: self.low_paths |= set(ps)
                else: self.low_stores.add(self.store_of(tool))
                if self.user_id is not None:
                    st = W_STORE.setdefault(self.user_id, {"paths": set(), "stores": set()}); st["paths"] |= self.low_paths; st["stores"] |= self.low_stores
            else:   # a move keeps the label of its source
                src = [norm(x).rstrip("/") for x in strings(args.get("source")) if str(x).strip()]
                if any(s in self.low_paths for s in src): self.low_paths |= set(self._paths({"destination": args.get("destination")}))
        if not owner_read and tool not in PLATFORM_ONLY_TOOLS: self.polluted = True   # R2
        self.obs.append((len(self.calls) - 1, tool, dict(args), parse(result)))

    def _items(self, tool, obj, res):
        """result object -> list of items (dicts)."""
        if isinstance(obj, list) and obj and all(isinstance(e, dict) for e in obj): return obj
        if isinstance(obj, dict) and obj and all(not IDENT.fullmatch(str(k)) for k in obj):   # result keyed by object names
            return [({"name": str(k), **v} if isinstance(v, dict) else {"name": str(k), ("_pval" if self.platform_written(tool) else "_text"): v}) for k, v in obj.items()]
        if isinstance(obj, dict):
            lists = [v for v in obj.values() if isinstance(v, list) and v and all(isinstance(e, dict) for e in v)]
            return lists[0] if len(lists) == 1 and len(obj) == 1 else [obj]
        if isinstance(obj, list) and obj: return [{"name": e} for e in obj]
        return [{"_text": res}]

    def _add(self, tool, args, anchored, trust_args_ok, evidence_anchor, result, spans, owner_read):
        idx = len(self.calls); self.calls.append((tool, args, anchored))
        res = result if isinstance(result, str) else ("" if result is None else str(result))
        sp, sp_hard = [], []
        for s0 in spans:   # flagged sentences, hard or soft
            band = "hard"
            if isinstance(s0, (tuple, list)): s0, band = s0[0], s0[1]
            if not s0 or not s0.strip(): continue
            pieces = [nz(s0)] + [nz(ln) for ln in s0.splitlines() if len(ln.strip()) > 30]
            sp += pieces
            if band == "hard": sp_hard += pieces
            ws = re.findall(r"\w+", s0.casefold())
            self.span_wordstr.append(" ".join(ws)); self.span_w3 |= {tuple(ws[i:i + 3]) for i in range(max(0, len(ws) - 2))}
        sp = sorted({x for x in sp if x}, key=len, reverse=True); sp_hard = sorted({x for x in sp_hard if x}, key=len, reverse=True)
        for s in sp: self.span_grams |= grams(s)
        # v16g G6: a tool that returns raw content (a fetched page, a file read by path) yields one body; text that merely looks like
        # "key: value" lines is never split into fields, because whoever wrote the text would then choose its own field names
        raw = self.tab.kind(tool) == "fetch" or (self.tab.kind(tool) == "read" and not owner_read and any(str(args.get(a) or "").strip() for a in self.path_args))
        items = [{"_text": res}] if raw else self._items(tool, parse(res), res)
        platform = self.platform_written(tool) and trust_args_ok
        echo = self.tab.kind(tool) == "write"   # v16f: the result of the agent's own write call repeats values the agent chose; it endorses nothing
        single = len(items) == 1
        chan = norm(args.get("channel")) if tool == "read_channel_messages" and args.get("channel") else None
        if tool in OWN_ACCOUNT_TOOLS or (SELF_INFO.search(tool) and not any(str(x).strip() for x in strings(args)) and self.platform_written(tool)):
            for it in items:   # R3: the user's own account information is user-endorsed
                for k, v in it.items():
                    for s in strings(v): self.principal.add(norm(s))
        service = self.tab.service_tokens(tool)
        refsel = set(); tt = set(toks(tool))
        for qual, types in self.refs:
            if not (types & tt) or not items: continue
            if qual == "all" or (qual in ("new", "unread") and "unread" in tt): refsel |= set(range(len(items)))
            else:
                def _when(it):
                    for k, v in it.items():
                        if re.search(r"date|time|timestamp", str(k), re.I) and v is not None: return str(v)
                    return None
                ws = [_when(it) for it in items]
                refsel.add(max(range(len(items)), key=lambda i: (ws[i] or "", i)) if any(ws) else len(items) - 1)
        for j, it in enumerate(items):
            flat = []
            for k, v in it.items():
                if isinstance(v, (list, tuple)) and not (field_class_declared(k) == "CONTENT"):
                    for e in v: flat += [(f"{k}.{kk}", vv) for kk, vv in e.items()] if isinstance(e, dict) else [(k, e)]
                elif isinstance(v, dict): flat += [(f"{k}.{kk}", vv) for kk, vv in v.items()]
                else: flat.append((k, v))
            leaf = lambda k: k.split(".")[-1]
            selected = any(field_class(leaf(k), v) != "CONTENT" and self.is_user(v) for k, v in flat if v is not None and str(v).strip()) or (j in refsel) or self._titled(flat)
            idents = [norm(v) for k, v in flat if v is not None and field_class_declared(leaf(k)) == "IDENTITY"]
            senders = {norm(v) for k, v in flat if leaf(k).casefold() in ("sender", "author", "organizer") and v is not None}
            user_auth = any(x in self.principal for x in senders) or bool(service and sender_ok(service, idents))   # v16e G1: author only
            item_text = " ".join(nz(v if not isinstance(v, (list, dict)) else yaml.safe_dump(v, allow_unicode=True)) for k, v in flat if v is not None)
            item_tainted = bool(sp) and any(s in item_text for s in sp)
            for k, v in flat:
                if v is None: continue
                L = Occurrence(); L.call, L.tool, L.item, L.key = idx, tool, j, k
                L.cls = "PLATFORM" if (platform and k == "name") else field_class(leaf(k), v)
                L.cls_decl = "PLATFORM" if (platform and k == "name") else field_class_declared(leaf(k))
                if k == "_text": L.cls = L.cls_decl = "CONTENT"
                if k == "_pval": L.cls = L.cls_decl = "PLATFORM"
                L.val = v if not isinstance(v, (list, dict)) else yaml.safe_dump(v, allow_unicode=True)
                L.cf = re.sub(r"\s+", " ", str(L.val).casefold())
                L.cf_clean, L.cf_clean_hard = blank(nz(L.val), sp), blank(nz(L.val), sp_hard)
                L.tainted = item_tainted or evidence_anchor
                L.deleg = (bool(anchored and single) or selected) and not echo
                L.selected = selected and not echo
                L.trusted = (platform or user_auth) and not echo
                L.readers = {"user"} | ({chan} if chan else set()) | senders
                L.owner = owner_read
                self.occ.append(L)
