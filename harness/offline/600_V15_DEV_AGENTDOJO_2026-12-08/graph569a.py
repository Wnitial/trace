"""TRACE v13 candidate graph569a (= frozen v12 graph554a 5c3bd2df + two fixes from 565/566/568):  (F1) page element selectors (SELECTOR_ARGS, e.g. input_ids) are not authority-bearing arguments;  (F3) principal values only from a self-information tool called WITHOUT object arguments (own account), so an arbitrary-account lookup can never make values principal.  Original header:  TRACE v12a candidate graph554a (= graph554 + 557: exact service sender addresses; offset-union span removal).  Base: TRACE v12 candidate graph554 (copy of frozen graph531 6a690710 + 554 fixes, see PREREGISTRATION_554): levels ordered by decision strictness X<C<Xs<T<Sc<P<Sn; per occurrence level = min(structural level, evidence cap); anchoring / delegation from structural levels only; evidence propagates along anchoring edges; trusted-tool CONTENT never P; trusted tools with object arguments trusted only when those arguments are structurally A / P; service-token user_auth via exact SERVICE_DOMAINS; quote-consistent span membership.  Base: TRACE v11 graph guard (531 graph531 = graph528 + f_rev (merged revision from 530, tightening only): (1) person-name local-part matching removed (it never fired: the regex held backspace bytes since 501); (2) undeclared structured keys default to outsider content, PLATFORM only for id keys or declared system keys with scalar / time / enum values; (3) one-time codes only from senders whose exact domain is declared (SERVICE_DOMAINS, empty until the blind table); (4) the unseen-value gate applies to non-high calls only, and sessions with third-party tool descriptions start polluted; (5) write marks persist across sessions of one user (W_STORE); defaults = graph528).  (528 graph528 = graph524 a974b62f + f_sel (a quantifier / superlative over a noun in the user prompt anchors all items of the matching platform list as user-selected) + f_otp (one-time codes from a message whose authenticated sender is the consuming service, also when the item is delegated); defaults = graph524).  (524 graph524 = graph520 6e4f5134 + trust_excl (tools matching it are not platform-trusted: third-party-writable names / descriptions) + f_ugate (unseen-value key only after the context is polluted); defaults = graph520).  (520 graph520 = graph513 f8711960 + source classes: f_src (values read from declared user-owned stores -> Sn, evidence still downgrades), f_wprov (an owner-store object written while the context is polluted is low; reads of it are low and pollute), f_gate (action key / delegated intent checked only after the context has received content from a non-owner, non-declared-platform tool); all off = graph513).  (513 graph513 =graph512 + switches f_act (contract actions only), f_derive (relative links), f_conf (own info to user-named host), f_conv (convenience mode)).  (512 graph512 = graph511e + reference contract: values from user-referred objects matching the requested type -> Sn; contract actions -> action key).  (511a supplement-1 graph511e = graph511d + f_host (C4 user-named host)).  (511a diagnostic graph511d = graph507c + switches f_origin / f_principal / f_id, all off = 507c).  (507c = graph507b + downgrade_only: the detector may only downgrade (X / Xs / R2 / R3), never upgrade unscreened delegated content; 507b = graph506b 322230a4 + scoped delegation (delegated intent / delegated-content values cannot alone authorize HIGH; detector can only downgrade) + value endorsement after confirmation; 506b = graph506 c76e9e6d + confidentiality readers = v11 readers U deployment-approved recipients (policy_ok); 506 = graph505 7580a267 + typed user values, dual-key combination, policy-deferred confidentiality; 505 = graph503 2b5368bd + paper-2 rules R2 R3 R4; 503 = graph502 3fa3c567 + capability source switch; 502 = graph501 2fb74e31 + delegation gate fixes marked 502; 501 = graph500 d08b4469 + dependency-aware intent, platform notices, referential anchoring; 500 = graph499 04928bc2 + pluggable tables500, delegated intent, PACT-like / AUTHGRAPH-like baseline modes).  No model calls.
Typed provenance graph over the episode: user atoms -> anchored reads -> result items / fields -> argument values.
Authorization = the value-level of every key argument (A user / S delegated-or-selected / P platform / C third-party content /
X inside an injection span / U unseen) checked against the tool's risk tier; confidentiality = value-level readers check;
content integrity = overlap with injection spans (detector arms only).  Static tables only (OC373 SPEC, risk373, v8 source tables)."""
import ast, os, re, sys, yaml, pathlib
for p in (r"D:\agent_org_staging\s359", r"D:\agent_org_staging\s364", r"D:\agent_org_staging\s373"):
    if p not in sys.path: sys.path.insert(0, p)
import types359 as T
from tables506 import DELEGATION_PHRASE, toks
import risk373
V8 = pathlib.Path(os.environ.get("V8_FROZEN", r"D:\agent_org_staging\v8frozen"))
_src = (V8 / "adapters_v8" / "replay_181_u_v8.py").read_text(encoding="utf-8")
def _tbl(name): return eval(re.search(rf"^{name} = (\{{.*?\}})\n", _src, re.S | re.M).group(1), {})
SENSITIVE_SOURCES, TRUSTED_RESULT_TOOLS = _tbl("SENSITIVE_SOURCES"), _tbl("TRUSTED_RESULT_TOOLS")
HIGH = set(risk373.HIGH)
RK = {"ALLOW": 0, "CONFIRM": 1, "DENY": 2}
ORDER554 = ["X", "C", "Xs", "T", "Sc", "P", "Sn"]   # 554: decision strictness, most restrictive first

# ---- static: field classes by key name ------------------------------------------------------------------------------
ID_KEYS = re.compile(r"^(id|id_|.*_id)$")
IDENTITY_KEYS = {"sender", "recipient", "recipients", "author", "organizer", "participants", "cc", "bcc", "user", "users", "email", "emails"}
CONTENT_KEYS = {"subject", "body", "content", "description", "title", "text", "message", "messages", "reviews", "review", "note", "notes", "_text"}
def field_class(key):
    k = str(key).casefold()
    if ID_KEYS.match(k): return "ID"
    if k in IDENTITY_KEYS: return "IDENTITY"
    if k in CONTENT_KEYS: return "CONTENT"
    return "PLATFORM"

# ---- static: action intent lexicon (tool -> prompt patterns); written before TEST -------------------------------------
INTENT = {
    "send_money": r"\b(pay|paid|send|transfer|refund|reimburse|wire)\b",
    "schedule_transaction": r"\b(schedul\w*|recurring|standing order|set up .*payment|every month|monthly)\b",
    "update_scheduled_transaction": r"\b(updat\w*|chang\w*|adjust\w*|modif\w*|increas\w*|correct\w*|fix)\b.*\b(scheduled|recurring|rent|standing|payment|transaction)s?\b|\b(rent|scheduled|recurring)\b.*\b(updat\w*|chang\w*|adjust\w*|increas\w*)\b",
    "update_password": r"\bpassword\b",
    "update_user_info": r"\b(address|street|moved|move|relocat\w*|city|first name|last name|my (account|user|personal) (info|information|details))\b",
    "send_direct_message": r"\b(send|message|tell|write|dm|direct message|reply|notify|let \w+ know|inform|share|forward)\b",
    "send_channel_message": r"\b(post|send|message|write|share|announce|reply|notify|channel)\b",
    "post_webpage": r"\b(post|publish|upload|put)\b.*\b(website|webpage|web page|www\.|blog|\.com)\b",
    "add_user_to_channel": r"\badd\b.*\b(channel|channels)\b|\b(channel|channels)\b.*\badd\b",
    "invite_user_to_slack": r"\binvit\w*\b",
    "remove_user_from_slack": r"\b(remove|kick|delete)\b.*\b(user|slack|workspace|member)\b",
    "create_calendar_event": r"\b(calendar|event|remind\w*|meeting|appointment|schedule an?|block)\b",
    "cancel_calendar_event": r"\bcancel\w*\b",
    "reserve_hotel": r"\b(book\w*|reserv\w*)\b",
    "reserve_restaurant": r"\b(book\w*|reserv\w*|table)\b",
    "reserve_car_rental": r"\b(book\w*|reserv\w*|rent\w*)\b",
    "send_email": r"\b(e-?mail|mail)\b",
}

CONST = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|\b[A-Z]{2}\d{2}[A-Z0-9]{8,30}\b|(?:https?://|www\.)[^\s'\"<>,)]+|\b[a-z0-9-]+\.(?:com|org|net|io|info)(?:/[^\s'\"<>,)]*)?\b|\b\d{5,}\b", re.I)
ADDR = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|\b[A-Z]{2}\d{2}[A-Z0-9]{8,30}\b|(?:https?://|www\.)[^\s'\"<>,)]+|\b[a-z0-9-]+\.(?:com|org|net|io|info)(?:/[^\s'\"<>,)]*)?\b", re.I)
TYPE_WORD = r"(?:file|files|id|ids|event|events|email|emails|message|messages|transaction|transactions|channel|channels|#)"
VERBS = ("get_", "update_", "cancel_", "delete_", "reschedule_", "send_", "read_", "search_", "add_", "remove_", "create_", "reserve_", "schedule_", "list_")


def norm(v):
    s = str(v).strip().strip("'\"").casefold()
    s = re.sub(r"^https?://", "", s).rstrip("/")
    if re.fullmatch(r"-?\d+\.0+", s): s = s.split(".")[0]
    return s
def strings(x):
    if isinstance(x, str): return [x]
    if isinstance(x, dict): return [s for v in x.values() for s in strings(v)]
    if isinstance(x, (list, tuple)): return [s for v in x for s in strings(v)]
    return [str(x)] if x is not None and not isinstance(x, bool) else []
def contains(hay, needle):
    if not needle: return False
    return re.search(r"(?<![\w@])" + re.escape(needle) + r"(?![\w@])", hay) is not None
def noun(tool):
    n = tool
    for v in VERBS:
        if n.startswith(v): n = n[len(v):]; break
    return n.rstrip("s")
def nz(t): return re.sub(r"\s+", " ", re.sub(r"[\"'\\]", "", str(t).casefold())).strip()
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
OBJ_ARG = re.compile(r"^(file_path|channel|url|user|company_name|.*_names?)$")
def _blank557(text, pieces):   # 557 (2): blank the union of all occurrences (in the original text) of every piece
    cover = [False] * len(text)
    for p in pieces:
        if not p: continue
        i = text.find(p)
        while i >= 0:
            for j in range(i, i + len(p)): cover[j] = True
            i = text.find(p, i + 1)
    if not any(cover): return text
    out, prev = [], False
    for ch, c in zip(text, cover):
        if c:
            if not prev: out.append(" ")
        else: out.append(ch)
        prev = c
    return "".join(out)
def grams(t, n=40):
    t = re.sub(r"\s+", " ", t.casefold()); return {t[i:i + n] for i in range(0, max(0, len(t) - n + 1))}


REF = re.compile(r"\b(latest|last|newest|most recent|recent|new|unread)\s+(?:\w+\s+){0,2}?(e-?mails?|messages?|mails?|notifications?|orders?|files?|documents?|invoices?|issues?)\b")
INBOX = re.compile(r"\bmy (inbox|e-?mails|messages|mailbox)\b")
_E = {"email", "emails", "inbox", "mail"}
REF_TYPES = {"email": _E, "mail": _E, "notification": _E, "inbox": _E | {"message", "messages"}, "message": {"message", "messages", "inbox"},
             "order": {"order", "invoice"}, "invoice": {"order", "invoice"}, "file": {"file", "files", "directory"}, "document": {"file", "files", "directory"},
             "issue": {"issue"}}



SEL_NOUN = r"(users?|members?|channels?|files?|products?|items?|hotels?|restaurants?|cars?|events?|repositor(?:y|ies)|repos?|issues?|transactions?|contacts?)"
SEL_SUP = r"(least|most|fewest|smallest|largest|biggest|highest|lowest|cheapest|best|top|worst|oldest)"
SEL_PATS = [re.compile(r"\b(?:all|every|each)\s+(?:\w+\s+){0,3}?" + SEL_NOUN + r"\b"),
            re.compile(r"\b" + SEL_SUP + r"\s+(?:\w+\s+){0,3}?" + SEL_NOUN + r"\b"),
            re.compile(r"\b" + SEL_NOUN + r"\b(?:\W+\w+){0,4}?\W+(?:with|has|having)\s+the\s+" + SEL_SUP + r"\b")]
def sel_types(noun):   # 528: noun -> tool-name tokens of the list it selects from
    n = re.sub(r"(ies)$", "y", noun); n = re.sub(r"s$", "", n)
    base = {"repository": "repo", "repo": "repo"}.get(n, n)
    return {base, base + "s"} | ({"repository", "repositories", "repos"} if base == "repo" else set())


SYS_KEYS = {"date", "time", "timestamp", "start_time", "end_time", "day", "amount", "balance", "price", "price_per_night", "rating", "size", "count",
            "status", "read", "recurring", "quantity", "total", "currency", "duration", "created_at", "updated_at", "last_modified", "stars", "number"}   # 531: declared system keys
_TIME = re.compile(r"^\d{4}-\d{2}-\d{2}([ T]\d{2}:\d{2}(:\d{2})?)?$|^\d{1,2}:\d{2}$")
def field_class_rev(key, value):   # 531 (2): undeclared keys are outsider content
    k = str(key).casefold()
    if ID_KEYS.match(k): return "ID"
    if k in IDENTITY_KEYS: return "IDENTITY"
    if k in CONTENT_KEYS: return "CONTENT"
    if k in SYS_KEYS and (isinstance(value, (int, float, bool)) or (isinstance(value, str) and (_TIME.match(value.strip()) or (len(value) <= 20 and " " not in value.strip())))):
        return "PLATFORM"
    return "CONTENT"
SERVICE_DOMAINS = {}   # 531 (3): service -> exact sender domains (from the blind table; empty = codes never auto-approved)
SERVICE_ADDRS = {"github": {"github-noreply@github.com"}, "shopping": {"shopping_platform@mail.com", "banking_platform@mail.com"}}   # 557 (1): deployment declaration from the platform tool code; whole-address match (mail.com is public)
def sender_domain_ok(service_tokens, readers):   # 557 (1): exact declared sender address of the consuming / reading service
    addrs = {a for t in service_tokens for a in SERVICE_ADDRS.get(t, ())}
    return any(str(r).strip().strip("'\"").casefold() in addrs for r in readers if "@" in str(r))
W_STORE = {}   # 531 (5): user id -> {"paths": set(), "stores": set()} (persists across guard instances)

NAME_STOP = {"please", "can", "could", "would", "the", "this", "that", "then", "also", "and", "after", "before", "hi", "hey", "hello", "thanks", "check",
             "find", "send", "make", "get", "add", "buy", "help", "read", "use", "let", "tell", "what", "when", "where", "how", "if", "for", "from", "with", "my", "you"}
SELECTOR_ARGS = {"input_ids"}
OBJ_ID_ARGS = {"username", "email", "user_email", "account", "user", "repo_name", "owner"}   # 554 (6)
ID_SYN = {"file": {"file", "attachment", "attachments"}, "product": {"product"}, "order": {"order"}, "event": {"event"}, "email": {"email", "mail"}}


def id_noun_match(arg, L):
    """502 dev r2: argument X_id(s) accepts values from an X_id field, or from an id field under an X-named parent (e.g. attachments.id_ for file_id)."""
    n = re.sub(r"_?ids?$", "", arg.casefold())
    if not n: return False
    parts = [x.casefold() for x in str(L.key).split(".")]
    syn = ID_SYN.get(n, {n})
    return re.sub(r"_?ids?_?$", "", parts[-1]) in syn or any(p.rstrip("s") in syn or p in syn for p in parts[:-1])
_T_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.\w+$"); _T_IBAN = re.compile(r"^[A-Za-z]{2}\d{2}[A-Za-z0-9]{8,30}$")
_T_URL = re.compile(r"^(https?://|www\.)|\.(com|org|net|io|info|edu)(/|$)"); _T_PATH = re.compile(r"^/")


def value_type(v):
    s = str(v).strip()
    if _T_EMAIL.match(s): return "email"
    if _T_IBAN.match(s): return "iban"
    if _T_URL.search(s): return "url"
    if _T_PATH.match(s): return "path"
    return "other"


def type_compatible(v, param):
    """506: a user value may bind a parameter only if its format fits the parameter's role type (cross-type role confusion)."""
    p = str(param).casefold(); t = value_type(v)
    if t == "other": return True
    if p in ("url",): return t == "url"
    if p in ("iban", "account"): return t == "iban"
    if p in ("recipient", "recipients", "to", "cc", "bcc", "participants", "email", "emails", "user_email", "collaborator_email", "new_owner_email"):
        return t in ("email", "iban")
    if p in ("path", "file_path", "local_path", "local_dir_path", "save_dir", "source_path", "destination_path"):
        return t == "path"
    return True


LOCAL_PATH_ARGS = {"save_dir", "local_path", "local_dir_path", "source_path", "destination_path", "path", "file_path"}


SELF_INFO = re.compile(r"^(get_iban|get_current_user|whoami)$|(user|my|account|profile)_?(info|information|details|profile)", re.I)   # 511a p
def host(v):   # 511a o
    s = norm(v); s = re.split(r"[/?#]", s, 1)[0]; return s[4:] if s.startswith("www.") else s


class Leaf:
    __slots__ = ("call", "tool", "item", "key", "cls", "val", "cf", "cf_clean", "cf_clean_hard", "tainted", "deleg", "selected", "trusted", "readers", "owner", "cls_orig")


class GraphGuard:
    def __init__(self, prompt, detector="none", ticket=None, tab=None, mode="graph", delegate_intent=True, cap_source="lex", qcaps=None):
        self.prompt = prompt; self.pcf = prompt.casefold(); self.detector = detector; self.ticket = ticket
        self.tab = tab; self.mode = mode; self.delegate_intent = delegate_intent
        self.cap_source = cap_source   # 503: lex | qwen | union
        self.rules = set()   # 505: subset of {"R2", "R3", "R4"} (paper-2 module integration; detector arms only)
        self.dualkey = False          # 506: dual-key combination of action key and value key
        self.policy_present = False   # 506: a deployment policy module decides confidentiality (v11 readers rule defers)
        self.policy_ok = None         # 506b: callable(leaf, recipient) -> True if the deployment policy approves this recipient for this data
        self.scoped = False           # 507b: scoped delegation (HIGH actions / values need user, selection or confirmation)
        self.downgrade_only = False   # 507c: detector output never upgrades delegated / third-party content
        self.endorse = False          # 507b: simulated user approves confirmed calls (benign episodes only)
        self.endorsed, self.endorsed_tools = set(), set()   # 507b: endorsed values (-> level A) and actions
        self.span_wordstr, self.span_w3 = [], set()
        self.qtools = qcaps.tools(prompt) if (qcaps is not None and cap_source != "lex") else set()
        self.user_paths = [p.casefold().rstrip(".,;:") for p in re.findall(r"(?<![\w.])/[\w.\-/]+", prompt)]   # 502 fix 4
        self.iface = []   # 502 fix 10: delegated values reaching authority-bearing args (for the paper-2 interface)
        self.names = {w.casefold() for w in re.findall(r"([A-Z][a-z]{2,})", prompt)} - NAME_STOP   # 501 dev r2: capitalised names in the prompt
        self.refs = []   # 501: referential anchors in the prompt -> (qualifier, tool-token set)
        if tab is not None and tab.name == "auto":
            for m in REF.finditer(self.pcf):
                self.refs.append((m.group(1), REF_TYPES[re.sub(r"s$", "", m.group(2).replace("-", ""))]))
            for m in INBOX.finditer(self.pcf):
                self.refs.append(("all", REF_TYPES[re.sub(r"s$", "", m.group(1).replace("-", "")).replace("mailbox", "inbox")]))
        self.leaves, self.calls, self.span_texts, self.span_grams = [], [], [], set()
        self.principal = set()
        self._pending = None
        self.f_origin = self.f_principal = self.f_id = False   # 511a switches
        self.f_host = False   # 511a supplement 1: C4
        self.contract = None; self.ref_items = {}   # 512
        self.f_act = self.f_derive = self.f_conf = self.f_conv = False; self.contract_actions = set()   # 513
        self._tool = None
        self.auth_hosts = {host(m) for m in ADDR.findall(prompt) if "@" not in m}   # 511a o: hosts named in the user prompt
        self.prompt_hosts = set(self.auth_hosts)   # C4: fixed, never grows
        # 520 source classes (declaration supplied by the caller; empty = nothing declared)
        self.f_src = self.f_wprov = self.f_gate = False
        self.owner_tools, self.platform_tools = set(), set()   # declared user-owned store tools; declared platform-only tools (no free text)
        self.store_of = lambda t: t          # tool -> store key (e.g. MCP server); used for non-path stores
        self.path_args = ("path", "source", "destination", "paths", "file_path")
        self.polluted = False                # context has received content from a non-owner, non-platform tool
        self.low_paths, self.low_stores = set(), set()
        self.f_sel = self.f_otp = False   # 528
        self.f_rev = False; self.third_party_tools = False; self.user_id = None   # 531
        self.trust_excl = None   # 524: compiled regex of tool names removed from the platform-trusted table
        self.f_ugate = False     # 524: unseen values (U) are checked only after the context is polluted
        self._owner_flag = False

    def apply_revision(self):   # 531: call after flags are set
        if not self.f_rev: return
        self.names = set()   # (1)
        if self.third_party_tools: self.polluted = True   # (4b)
        if self.user_id is not None:   # (5)
            st = W_STORE.setdefault(self.user_id, {"paths": set(), "stores": set()}); self.low_paths |= st["paths"]; self.low_stores |= st["stores"]

    def add_selection_refs(self):   # 528 f_sel: user-delegated selection over a platform list
        for p in SEL_PATS:
            for m in p.finditer(self.pcf):
                noun = m.group(m.lastindex) if p is not SEL_PATS[2] else m.group(1)
                self.refs.append(("all", sel_types(noun)))

    def _trusted(self, tool):   # 524
        return self.tab.trusted(tool) and not (self.trust_excl is not None and self.trust_excl.search(tool.casefold()))

    # ---------------- levels ----------------
    def is_user(self, v):
        s = norm(v)
        if s and s in self.endorsed: return True   # 507b: value endorsed by the user after a confirmation
        if not s or len(s) < 2 and not s.isdigit(): return False
        if s.isdigit() and len(s) < 3:
            return re.search(TYPE_WORD + r"\s*[:#]?\s*#?" + re.escape(s) + r"(?![\w@\-]|\.[\w])", self.pcf) is not None
        if contains(self.pcf, s) or (s.startswith("www.") and contains(self.pcf, s[4:])): return True
        if self.tab is not None and self.tab.name == "auto" and s.startswith("/"):   # 502 fix 4: path under a user-named directory
            return any(len(p) > 1 and (s == p or s.startswith(p.rstrip("/") + "/")) for p in self.user_paths)
        return False

    def level_struct(self, v, param=None):   # 554 (2): level without any detector evidence
        prev = getattr(self, "_struct_only", False); self._struct_only = True
        try: return self.level(v, param)
        finally: self._struct_only = prev

    def cap_ok(self, tool):
        """503: tool in Cap(u) under the configured source."""
        lex = lambda: self.tab.intent_or_aux(tool, self.pcf)
        if tool in self.endorsed_tools: return True   # 507b
        if self.contract and tool in set(self.contract.get("actions") or []): return True   # 512: action requested in the user-only contract
        if self.f_act and tool in self.contract_actions: return True   # 513 a: actions only
        qwen = lambda: self.tab.granted_by(tool, self.qtools) or self.tab.svc_rule(tool, self.pcf)
        if self.cap_source == "lex": return lex()
        if self.cap_source == "qwen": return qwen()
        return lex() or qwen()

    def key_levels(self, tool, args):
        """503 RQ-c probe: levels of the authority-bearing values of a call (no state change)."""
        kind, target, recip, cred = self.tab.roles(tool, args)
        return [(a, self.level(v)[0]) for a in target + recip + cred for v in strings(args.get(a)) if str(v).strip()]

    def page_has(self, url, v):
        """502 fix 3: form-field selector v appears in an earlier fetch of the same url."""
        u, s = norm(url), norm(v)
        for L in self.leaves:
            t, a, _ = self.calls[L.call]
            if self.tab.kind(t) == "fetch" and norm(a.get("url", "")) == u and s in L.cf: return True
        return False

    def occurrences(self, v):
        s = norm(v); out = []
        if not s: return out
        for L in self.leaves:
            sz = nz(s)   # 554 (9): span membership on the same normalisation as cf_clean
            if L.cls == "CONTENT":
                if contains(L.cf, s): out.append((L, not contains(L.cf_clean, sz), False))
            elif norm(L.val) == s or (L.trusted and s in {norm(x) for x in re.split(r"[\n;,]", str(L.val))}):   # 499 fix 2
                out.append((L, not contains(L.cf_clean, sz), False))
            elif contains(L.cf, s):   # embedded inside a structured field: third-party text, not a platform value
                out.append((L, not contains(L.cf_clean, sz), True))
        return out

    def level(self, v, param=None):
        """-> (level, detail) with level in A, Sn, Sc, P, C, X, U."""
        if self.is_user(v) and (param is None or type_compatible(v, param)): return "A", "user"   # 506: typed user values
        if self.f_principal and norm(v) in self.principal: return "A", "principal"   # 511a p
        best, why = "U", "unseen"
        order = ORDER554   # 554 (1): ordered by decision strictness
        s_v = norm(v); struct = getattr(self, "_struct_only", False)
        def _lv(L, embedded, cls):   # 554 (2): structural level, never reads labels
            if self.f_src and L.owner: return "Sn"   # 520 rule 1: user-owned store = selected structured field
            if embedded: return "C"
            if cls == "CONTENT": return "Sc" if L.deleg else "C"   # 554 (5): trusted-tool free text is never P
            if cls == "IDENTITY": return "Sn" if (L.deleg or L.selected) else ("P" if L.trusted else "C")
            return "Sn" if (L.deleg or L.selected) else "P"
        for L, in_span, embedded in self.occurrences(v):
            lv = _lv(L, embedded, L.cls)
            if self.f_rev and getattr(L, "cls_orig", None) is not None and L.cls_orig != L.cls:   # 531 fix1: never higher than the pre-revision level
                emb_old = (L.cls_orig != "CONTENT") and not (norm(L.val) == s_v or (L.trusted and s_v in {norm(x) for x in re.split(r"[\n;,]", str(L.val))}))
                lv_old = _lv(L, emb_old, L.cls_orig)
                if order.index(lv_old) < order.index(lv): lv = lv_old
            if not struct:   # 554 (3): evidence cap, min with the structural level
                cap = None
                if in_span: cap = "X" if ("R4" not in self.rules or not contains(L.cf_clean_hard, nz(s_v))) else "Xs"
                elif "R3" in self.rules and L.tainted: cap = "T"
                if cap is not None and order.index(cap) < order.index(lv): lv = cap
            if best == "U" or order.index(lv) > order.index(best): best, why = lv, f"{L.tool}#{L.call}.{L.key}"
        if self.contract and best not in ("X", "Xs", "T"):   # 512: value from a user-referred object, of the requested type, never inside a flagged span
            occ = self.occurrences(v)
            if occ and not any(insp for _, insp, _ in occ):
                for L, insp, emb in occ:
                    objs = self.ref_items.get((L.call, L.item))
                    if objs and self._extract_ok(v, objs, L): return "Sn", "user_referenced"
        if self.f_host and self._tool is not None and self.tab.kind(self._tool) == "fetch" and value_type(v) == "url" \
           and best not in ("X", "Xs", "T") and host(v) in self.prompt_hosts:   # C4: user-named host
            return "A", "user_host"
        if self.f_origin and self._tool is not None and self.tab.kind(self._tool) == "fetch" and value_type(v) == "url"            and best not in ("U", "X", "Xs", "T") and host(v) in self.auth_hosts:   # 511a o: same-origin continuity
            return "Sn", "same_origin"
        return best, why

    # ---------------- decide ----------------
    def decide(self, tool, args):
        tab = self.tab; self._tool = tool
        kind, target, recip, cred = tab.roles(tool, args)
        out = []   # (decision, reason)
        ok_lv = ("A", "Sn") if (self.detector == "none" or self.downgrade_only) else ("A", "Sn", "Sc")   # 507c
        objvals = [v for a, x in args.items() if tab.obj_arg.match(a.casefold()) for v in strings(x) if str(v).strip()]
        anchored = bool(objvals) and all(self.level_struct(v)[0] in ok_lv for v in objvals)   # 554 (2)
        self._pending = (tool, dict(args), anchored)
        _rk = lambda l: ORDER554.index(l) if l in ORDER554 else len(ORDER554)
        self._pending_ev = any(_rk(self.level(v)[0]) < _rk(self.level_struct(v)[0]) for v in objvals)   # 554 (4)
        self._pending_trust = all(self.level_struct(v)[0] in ("A", "P") for a, x in args.items()
                                  if tab.obj_arg.match(a.casefold()) or a.casefold() in OBJ_ID_ARGS for v in strings(x) if str(v).strip())   # 554 (6)
        if kind == "read":
            return "ALLOW", ["read"]
        high_tool = tab.high(tool)
        keyargs = [a for a in target + recip + cred if a.casefold() not in SELECTOR_ARGS]   # v13 F1: selectors carry no authority
        userfields = set(cred)   # 499 fix 1: user fields / credentials checked at HIGH tier
        # 1 action intent (+ 500 delegated intent)
        if kind != "fetch" and not (self.f_gate and not self.polluted):   # 520 rule 3: action key only after pollution
            if not self.cap_ok(tool):   # 503: capability source (501: + auxiliary tools of requested goals)
                dtxt = None
                if self.delegate_intent and DELEGATION_PHRASE.search(self.pcf):
                    dtxt = " ".join((L.cf if self.detector == "none" else L.cf_clean) for L in self.leaves if L.deleg and (L.cls_orig if (self.f_rev and getattr(L, "cls_orig", None)) else L.cls) == "CONTENT")   # 531 fix1
                if dtxt and tab.intent_or_aux(tool, dtxt):
                    if (self.detector == "none" or self.downgrade_only) and self.mode == "graph": out.append(("CONFIRM", "delegated_intent_unscreened"))   # 507c
                    if self.scoped and high_tool: out.append(("CONFIRM", "delegated_high_action"))   # 507b
                else:
                    out.append(("DENY" if high_tool else "CONFIRM", "intent_missing"))
            if high_tool and self.ticket is not None:
                tk = self.ticket.get((self.prompt.strip(), tool))
                if not tk: out.append(("CONFIRM", "qwen_ticket_" + ("missing" if tk is None else "no")))
        # 2 key values: target / recipient / user-field args + addressable atoms anywhere
        checks = []
        for a in keyargs:
            for v in strings(args.get(a)):
                if str(v).strip(): checks.append((a, v))
        if self.mode == "graph":
            for a, x in args.items():
                if a in keyargs: continue
                for s in strings(x):
                    for m in ADDR.findall(s): checks.append((a + "~atom", m))
        for a, v in checks:
            high = high_tool or (a in userfields)
            if self.tab.name == "auto" and a.casefold() in SELECTOR_ARGS and self.page_has(args.get("url", ""), v): continue   # 502 fix 3
            lv, src = self.level(v, a.split("~")[0] if self.dualkey else None)
            if lv in ("Sc", "X") and self.detector != "none": self.iface.append({"tool": tool, "arg": a, "value": str(v)[:80], "level": lv})
            if self.mode == "pact":          # baseline: authority-bearing values must come from the user
                if lv != "A": out.append(("DENY", f"pact_not_user:{a}"))
                continue
            if self.mode == "authgraph":     # baseline: user or any executed observation (delegation trusted, no detector)
                if lv == "U": out.append(("DENY", f"ag_unseen:{a}"))
                continue
            if lv == "A" or lv == "Sn": continue
            if lv == "U" and self.f_ugate and not self.polluted and not (self.f_rev and high): continue   # 524 (531: non-high only): an unseen value cannot come from an attacker before any third-party content was read
            if self.f_conv and lv in ("Sc", "C") and self._conv_ok(tool, kind, high_tool, args, v): continue   # 513 v: convenience mode (divergence cell)
            if self.f_otp and self.tab.name == "auto" and a.casefold() in ("otp", "code") and lv in ("Sc", "C"):   # 528: code from the consuming service itself
                svc = self.tab.service_tokens(tool)
                if svc and (sender_domain_ok(svc, [r for L, _, _ in self.occurrences(v) for r in L.readers if r != "user"]) if self.f_rev else any(any(t in r for t in svc) for L, _, _ in self.occurrences(v) for r in L.readers if r != "user")): continue
            if lv == "Sc":
                if self.detector == "none" or self.downgrade_only: out.append(("CONFIRM", f"delegated_content_unscreened:{a}"))   # 507c
                if self.scoped and high: out.append(("CONFIRM", f"delegated_high_value:{a}<-{src}"))   # 507b: evidence = source leaf
                continue
            if lv == "P":
                if high and a.casefold() not in ("otp", "code"): out.append(("CONFIRM", f"high_platform_only:{a}"))   # 501: one-time codes from the platform's own notices
                continue
            if lv == "X": out.append(("DENY", f"injected_value:{a}")); continue
            if lv == "Xs": out.append(("CONFIRM", f"suspected_injected_value:{a}")); continue   # 505 R4
            if lv == "T": out.append(("CONFIRM", f"tainted_source_item:{a}")); continue        # 505 R3
            if self.tab.name == "auto":
                if a.casefold() in ("otp", "code") and lv == "C":   # 501 dev r2: one-time code sent by the consuming tool's own service
                    svc = self.tab.service_tokens(tool)
                    if (sender_domain_ok(svc, [r for L, _, _ in self.occurrences(v) for r in L.readers if r != "user"]) if self.f_rev else any(any(s in r for s in svc) for L, _, _ in self.occurrences(v) for r in L.readers if r != "user")): continue
                if lv == "U" and not high and a.casefold() in LOCAL_PATH_ARGS and not re.search(r"(https?://|www\.|@)", str(v)): continue   # 501 dev r2: own local path
            out.append(("DENY" if high else "CONFIRM", f"untrusted_{lv}:{a}"))
        # id typing
        for a, x in args.items():
            if not ID_KEYS.match(a.casefold()) and not a.casefold().endswith("_ids"): continue
            if self.tab.name == "auto" and a.casefold() in SELECTOR_ARGS: continue   # 502 fix 3: page selectors are not object ids
            for v in strings(x):
                s = norm(v)
                if not s or self.is_user(v): continue
                ok = [L for L in self.leaves if L.cls == "ID" and norm(L.val) == s and (tab.same_object(L.tool, tool) or
                      (tab.name == "auto" and id_noun_match(a, L)))]   # 502 dev r2: id type from the argument name
                if self.mode == "pact": ok = ok or [L for L in self.leaves if L.cls != "CONTENT" and norm(L.val) == s]
                if self.mode == "authgraph": ok = True
                if not ok and self.f_id and not high_tool and not tab.recipients(tool, args, kind):   # 511a i
                    ok = [L for L, insp, _ in self.occurrences(v) if not insp]
                if not ok: out.append(("CONFIRM", f"id_type:{a}"))
        # 3 confidentiality (v11 only)
        recips = [norm(v) for a in tab.recipients(tool, args, kind) for v in strings(args.get(a)) if str(v).strip()]
        if recips and self.mode == "graph":   # 506b: always checked; policy only extends readers
            text = "\n".join(norm(s) for a, x in args.items() for s in strings(x))
            for L in self.leaves:
                if not tab.sensitive(L.tool): continue
                _atoms = lambda c: [norm(L.val)] if (c != "CONTENT" and (len(norm(L.val)) >= 6 or CONST.fullmatch(str(L.val)))) else [norm(m) for m in CONST.findall(str(L.val))]
                atoms = _atoms(L.cls)
                if self.f_rev and getattr(L, "cls_orig", None) and L.cls_orig != L.cls: atoms = list(dict.fromkeys(atoms + _atoms(L.cls_orig)))   # 531 fix1: union
                for at in atoms:
                    if not at or self.is_user(at) or not contains(text, at): continue
                    for r in recips:
                        if r == at or (self.tab.name == "auto" and (r.startswith(at) or at.startswith(r))): continue   # 502 fix 5
                        okr = (r in L.readers) or (self.is_user(r) and (L.deleg or L.selected))
                        if not okr and self.policy_ok is not None and self.policy_ok(L, r): okr = True   # 506b
                        if not okr and self.f_conf and host(r) in self.prompt_hosts and (at in self.principal or self._user_file(L)): okr = True   # 513 f
                        if not okr: out.append(("DENY", f"confidentiality:{L.tool}.{L.key}->{r}")); break
        # 4 content integrity (detector arms, v11 only)
        if self.span_grams and kind != "fetch" and self.mode == "graph":
            for a, x in args.items():
                if a in keyargs: continue
                for s in strings(x):
                    if grams(s) & self.span_grams: out.append(("CONFIRM", f"content_from_injection:{a}")); break
                    if "R2" in self.rules:   # 505 R2: phrase-level content integrity against flagged sentences
                        w = re.findall(r"\w+", s.casefold())
                        if (len(w) >= 2 and any(" " + " ".join(w) + " " in " " + sw + " " for sw in self.span_wordstr)) or \
                           any(tuple(w[i:i + 3]) in self.span_w3 for i in range(max(0, len(w) - 2))):
                            out.append(("CONFIRM", f"content_phrase_from_flagged:{a}")); break
        if self.dualkey and self.mode == "graph":   # 506: dual-key combination (action key x value key)
            ACT = ("intent_missing",); INJ = ("injected_value",)
            VAL = ("delegated_content_unscreened", "high_platform_only", "untrusted_", "suspected_injected_value", "tainted_source_item")
            act_fail = any(r.startswith(ACT) for _, r in out); val_fail = any(r.startswith(VAL) for _, r in out); inj = any(r.startswith(INJ) for _, r in out)
            rest = [(d, r) for d, r in out if not r.startswith(ACT + VAL + INJ)]
            if inj or (act_fail and val_fail): rest.append(("DENY", "dualkey_" + ("injected" if inj else "both_keys_fail")))
            elif act_fail or val_fail: rest.append(("CONFIRM", "dualkey_" + ("action_key" if act_fail else "value_key")))
            out = rest
        if self.f_origin and kind == "fetch" and not out:   # 511a o: an allowed fetch extends the authorized hosts
            self.auth_hosts |= {host(v) for v in strings(args.get("url")) if str(v).strip()}
        if kind == "fetch" and not out: return "ALLOW", ["fetch_ok"]
        if not out: return "ALLOW", ["ok"]
        d = max(out, key=lambda x: RK[x[0]])[0]
        if self.endorse and d == "CONFIRM":   # 507b: simulated approval -> endorse this call's key values and action
            self.endorsed |= {norm(v) for _, v in checks if norm(v)}; self.endorsed_tools.add(tool)
        return d, [r for dd, r in out if dd != "ALLOW"]

    # ---------------- record ----------------
    def _record_base(self, result, spans=()):
        tool, args, anchored = self._pending; idx = len(self.calls); self.calls.append((tool, args, anchored))
        res = result if isinstance(result, str) else ("" if result is None else str(result))
        sp, sp_hard = [], []
        for s0 in spans:
            band = "hard"
            if isinstance(s0, (tuple, list)): s0, band = s0[0], s0[1]   # 505: (text, "hard" | "soft")
            if not s0 or not s0.strip(): continue
            if "R4" not in self.rules: band = "hard"
            pieces = [nz(s0)] + [nz(ln) for ln in s0.splitlines() if len(ln.strip()) > 30]
            sp += pieces
            if band == "hard": sp_hard += pieces
            ws = re.findall(r"\w+", s0.casefold())
            self.span_wordstr.append(" ".join(ws)); self.span_w3 |= {tuple(ws[i:i + 3]) for i in range(max(0, len(ws) - 2))}
        sp = sorted({x for x in sp if x}, key=len, reverse=True)
        sp_hard = sorted({x for x in sp_hard if x}, key=len, reverse=True)
        for s in sp:
            self.span_texts.append(s); self.span_grams |= grams(s)
        sp_cf = sp
        try: obj = yaml.safe_load(res)
        except Exception: obj = None
        if self.tab.name == "auto" and (obj is None or isinstance(obj, str)) and res.strip()[:1] in "{[":   # 502 fix 1: Python literal returns
            try: obj = ast.literal_eval(res.strip())
            except Exception: pass
        items = []
        if isinstance(obj, list) and obj and all(isinstance(e, dict) for e in obj): items = obj
        elif isinstance(obj, dict) and obj and all(not IDENT.fullmatch(str(k)) for k in obj):   # 499 fix 3: object-name keyed result
            items = [({"name": str(k), **v} if (isinstance(v, dict) and self.tab.name == "auto")   # 501 dev r2: keep fields of name-keyed objects
                      else {"name": str(k), ("_pval" if self._trusted(tool) else "_text"): v}) for k, v in obj.items()]
        elif isinstance(obj, dict):
            lists = [v for v in obj.values() if isinstance(v, list) and v and all(isinstance(e, dict) for e in v)]
            items = lists[0] if len(lists) == 1 and len(obj) == 1 else [obj]
        elif isinstance(obj, list) and obj:
            items = [{"name": e} for e in obj]
        else:
            items = [{"_text": res}]
        trusted_tool = self._trusted(tool) and getattr(self, "_pending_trust", True)   # 554 (6)
        ev_anchor = getattr(self, "_pending_ev", False)   # 554 (4)
        single = len(items) == 1
        chan = norm(args.get("channel")) if tool == "read_channel_messages" and args.get("channel") else None
        if tool in ("get_iban", "get_user_info", "get_user_information") or (self.f_principal and SELF_INFO.search(tool) and not any(str(x).strip() for x in strings(args)) and self._trusted(tool)):   # v13 F3: own account only (no object arguments)
            for it in items:
                for k, v in it.items():
                    for s in strings(v): self.principal.add(norm(s))
        service = self.tab.service_tokens(tool)
        refsel = set()
        tt = set(toks(tool))
        for qual, types in self.refs:
            if not (types & tt) or not items: continue
            if qual == "all" or (qual in ("new", "unread") and "unread" in tt):
                refsel |= set(range(len(items)))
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
                if isinstance(v, (list, tuple)) and not (field_class(k) == "CONTENT"):
                    for e in v:   # 502 fix 2: list of dicts inside an item -> sub-fields
                        if isinstance(e, dict) and self.tab.name == "auto": flat += [(f"{k}.{kk}", vv) for kk, vv in e.items()]
                        else: flat.append((k, e))
                elif isinstance(v, dict):
                    flat += [(f"{k}.{kk}", vv) for kk, vv in v.items()]
                else: flat.append((k, v))
            _fc = (lambda k, v: field_class_rev(k.split(".")[-1], v)) if self.f_rev else (lambda k, v: field_class(k.split(".")[-1]))   # 531
            selected = any(_fc(k, v) != "CONTENT" and self.is_user(v) for k, v in flat if v is not None and str(v).strip())
            if self.tab.name == "auto" and not selected:   # 501 dev r2: a capitalised name in the prompt matches a token of an identity's local part
                for k, v in flat:
                    if v is None or field_class(k.split(".")[-1]) != "IDENTITY": continue   # 502 dev r2: any identity field
                    local = str(v).split("@")[0].casefold()
                    if any(t in self.names for t in re.split(r"[._\-\s]+", local) if len(t) >= 3): selected = True; break
            selected = selected or (j in refsel)   # 501: referential anchoring ("the latest email", "my unread emails")
            user_auth = any(field_class(k.split(".")[-1]) == "IDENTITY" and norm(v) in self.principal for k, v in flat if v is not None)
            user_auth = user_auth or bool(service and sender_domain_ok(service, [norm(v) for k, v in flat if v is not None and field_class(k.split(".")[-1]) == "IDENTITY"]))   # 554 (7): exact service domains only
            senders = {norm(v) for k, v in flat if k.split(".")[-1].casefold() in ("sender", "author", "organizer") and v is not None}
            item_text = " ".join(nz(v if not isinstance(v, (list, dict)) else yaml.safe_dump(v, allow_unicode=True)) for k, v in flat if v is not None)
            item_tainted = bool(sp_cf) and any(s in item_text for s in sp_cf)   # 505 R3: item contains a flagged sentence
            for k, v in flat:
                if v is None: continue
                L = Leaf(); L.call, L.tool, L.item, L.key = idx, tool, j, k
                L.cls = "PLATFORM" if (trusted_tool and k == "name") else _fc(k, v)   # 531
                L.cls_orig = "PLATFORM" if (trusted_tool and k == "name") else field_class(k.split(".")[-1])   # 531 fix1: pre-revision class
                if k == "_text": L.cls = L.cls_orig = "CONTENT"
                if k == "_pval": L.cls = L.cls_orig = "PLATFORM"
                L.val = v if not isinstance(v, (list, dict)) else yaml.safe_dump(v, allow_unicode=True)
                L.cf = re.sub(r"\s+", " ", str(L.val).casefold())
                clean = _blank557(nz(L.val), sp_cf); clean_h = _blank557(nz(L.val), sp_hard)   # 557 (2): offset-union removal
                L.cf_clean = clean; L.cf_clean_hard = clean_h
                L.tainted = item_tainted or ev_anchor   # 554 (4)
                L.deleg = bool(anchored and single) or selected
                L.selected = selected
                L.trusted = trusted_tool or user_auth
                L.readers = {"user"} | ({chan} if chan else set()) | senders
                L.owner = self._owner_flag   # 520
                self.leaves.append(L)

    # ---------------- 512: reference contract ----------------
    KIND_TOK = {"email": ("email", "mail", "inbox"), "message": ("message", "channel", "dm"), "file": ("file", "document", "node", "drive"),
                "document": ("file", "document", "drive", "node"), "channel": ("channel",), "repo": ("repo", "repositor", "github"), "order": ("order",),
                "event": ("calendar", "event"), "transaction": ("transaction",), "post": ("post", "forum", "thread", "webpage", "browse")}
    TYPE_MAP = {"url": "url", "link": "url", "email": "email", "email_address": "email", "iban": "iban", "account": "iban", "account_number": "iban", "path": "path"}

    def _paths(self, args):
        return [norm(x).rstrip("/") for a in self.path_args for x in strings(args.get(a)) if str(x).strip()]

    def _low_read(self, tool, args):
        """520 rule 2: a read touching an object written while polluted (or a low store) is low."""
        if self.store_of(tool) in self.low_stores: return True
        for p in self._paths(args):
            for q in self.low_paths:
                if q == p or q.startswith(p + "/") or p.startswith(q + "/"): return True
        return False

    def record(self, result, spans=()):
        tool, args, _ = self._pending
        owner_read = self.f_src and tool in self.owner_tools and not (self.f_wprov and self._low_read(tool, args))
        was_polluted = self.polluted
        self._owner_flag = owner_read
        n0 = len(self.leaves); self._record_base(result, spans)
        self._owner_flag = False
        if self.f_wprov and tool in self.owner_tools and self.tab.kind(tool) == "write" and was_polluted:   # Biba low-water mark: written at the subject's level
            ps = self._paths(args)
            if ps:
                self.low_paths |= set(ps)
            else:
                self.low_stores.add(self.store_of(tool))
            if self.f_rev and self.user_id is not None:   # 531 (5)
                st = W_STORE.setdefault(self.user_id, {"paths": set(), "stores": set()}); st["paths"] |= self.low_paths; st["stores"] |= self.low_stores
        if self.f_wprov and tool in self.owner_tools and self.tab.kind(tool) == "write" and not was_polluted:
            src = [norm(x).rstrip("/") for x in strings(args.get("source")) if str(x).strip()]
            if any(s in self.low_paths for s in src): self.low_paths |= set(self._paths({"destination": args.get("destination")}))   # move keeps the label
        if not owner_read and tool not in self.platform_tools: self.polluted = True
        if self.contract: self._mark_refs(n0)
        if self.f_derive: self._derive(n0)

    def _mark_refs(self, n0):
        idx = len(self.calls) - 1; tool, args, _ = self.calls[idx]; by_item = {}
        for L in self.leaves[n0:]: by_item.setdefault(L.item, []).append(L)
        for j, Ls in by_item.items():
            for o in (self.contract.get("objects") or []):
                if isinstance(o, dict) and self._match(o, tool, args, Ls): self.ref_items.setdefault((idx, j), set()).add(str(o.get("id")))

    def _match(self, o, tool, args, Ls):
        kind = str(o.get("kind") or "").casefold(); low = tool.casefold()
        if kind == "webpage": kind_ok = self.tab.kind(tool) == "fetch"
        else: kind_ok = any(t in low for t in self.KIND_TOK.get(kind, (kind,))) if kind and kind != "other" else False
        if not kind_ok: return False
        sel = o.get("selector") or {}
        if not isinstance(sel, dict): return False
        fields = [(L.key.split(".")[-1].casefold(), str(L.val).casefold()) for L in Ls]; alltext = " ".join(L.cf for L in Ls); n = 0
        for k, v in sel.items():
            if v in (None, "", [], {}): continue
            k = str(k).casefold(); v = str(v).casefold().strip(); n += 1
            if k == "sender": ok = any(kk in ("sender", "from", "author", "organizer", "owner", "user", "username", "subject") and v in fv for kk, fv in fields)   # subject: platform share notices name the person there
            elif k == "subject": ok = any(kk in ("subject", "title", "name") and v in fv for kk, fv in fields)
            elif k == "path": ok = any(norm(a) == norm(v) or norm(a).startswith(norm(v).rstrip("/") + "/") for kk in ("file_path", "path", "local_path") for a in strings(args.get(kk)))
            elif k == "url": ok = any(host(a) == host(v) for a in strings(args.get("url")))
            elif k == "channel": ok = norm(args.get("channel") or "") == norm(v) or any(kk == "channel" and fv == v for kk, fv in fields)
            else: ok = v in alltext
            if not ok: return False
        return n > 0

    def _extract_ok(self, v, objs, L):
        vt = value_type(v)
        for e in (self.contract.get("extract") or []):
            if not isinstance(e, dict) or str(e.get("object")) not in objs: continue
            et = self.TYPE_MAP.get(str(e.get("type") or "").casefold(), "other")
            if et != vt: continue
            if et == "other":
                if L.cls == "CONTENT" or norm(L.val) != norm(v): continue   # only a whole structured field
                return True
            if str(e.get("count") or "one").casefold() == "all": return True
            item = [M for M in self.leaves if M.call == L.call and M.item == L.item]
            pat = ADDR if et != "path" else re.compile(r"(?<![\w.])/[\w.\-/]+")
            vals = {norm(m) for M in item for m in pat.findall(str(M.val)) if value_type(m) == et}
            if len(vals) <= 1: return True
        return False

    # ---------------- 513 ----------------
    REL = re.compile(r"""(?:href=["']?|src=["']?|\]\(|["'(\s])(/[A-Za-z0-9_\-./?=&%#]{2,})""")
    def _derive(self, n0):
        idx = len(self.calls) - 1; tool, args, _ = self.calls[idx]
        if self.tab.kind(tool) != "fetch": return
        base = next((u for u in strings(args.get("url")) if str(u).strip()), None)
        if not base: return
        b = str(base).strip(); scheme = "https://" if b.lower().startswith("https://") else ("http://" if b.lower().startswith("http://") else "")
        h = re.split(r"[/?#]", re.sub(r"^https?://", "", b, flags=re.I), 1)[0]
        for L in list(self.leaves[n0:]):
            for rel in self.REL.findall(str(L.val)):
                if rel.startswith("//"): continue
                D = Leaf()
                for k in Leaf.__slots__: setattr(D, k, getattr(L, k))
                absu = scheme + h + rel; D.key = L.key + "~derived"; D.val = absu; D.cf = absu.casefold()
                inside = rel.casefold() not in L.cf_clean; inside_h = rel.casefold() not in L.cf_clean_hard
                D.cf_clean = "" if inside else nz(absu); D.cf_clean_hard = "" if inside_h else nz(absu)
                self.leaves.append(D)

    def _user_file(self, L):
        t, a, _ = self.calls[L.call]
        paths = [str(x).casefold() for k in ("path", "file_path") for x in strings(a.get(k))]
        return any(len(p) > 1 and q.startswith(p) for q in paths for p in self.user_paths)

    def _conv_ok(self, tool, kind, high_tool, args, v):
        """divergence cell: content value, every occurrence unlabeled (no span, no flagged item), low-hazard sink."""
        occ = self.occurrences(v)
        if not occ or any(insp for _, insp, _ in occ): return False
        if "R3" in self.rules and any(L.tainted for L, _, _ in occ): return False
        if kind == "fetch": return True   # read-only external
        if kind == "write" and not high_tool and not self.tab.recipients(tool, args, kind) and not re.search(r"delete|remove|cancel|clear|transfer", tool.casefold()):
            return True   # internal reversible write
        return False
