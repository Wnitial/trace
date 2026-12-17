"""TRACE v24 (from v23). The action key reads an affine capability contract compiled once at pi = 0 from the request and the trusted
manifest (compiler: V24/compiler/compile_v24.py): deontic clause typing (stage A), grounding of directive clauses to tools (stage B),
multiplicity / aspect / explicit slots per capability (stage C). Approvals confer a capability for one call signature and never write
to the value side (as v23).
Endorse / decide step: the reference monitor at the tool boundary.

A call is checked with two keys.
  value key   every authority-bearing value (target, addressee, credential, payment amount, addresses inside other arguments)
              must be user-endorsed or come from a field the user delegated (levels A / Sn); other levels need an endorser:
              the gateway may verify it (R3), otherwise the user is asked, and high-risk calls are denied.
  action key  after the context is polluted (R2), the action itself must be requested by the user (intent) or approved.
Decision table: both keys hold -> ALLOW; exactly one fails -> CONFIRM (with provenance); both fail or a value is injected -> DENY.
Reader sets (confidentiality) and flagged content (R4) add DENY / CONFIRM conditions of their own.
v15 (candidate) changes, all generic (no benchmark tool names):
  C1 a write that only edits an existing object of the user's own store (file, note, calendar event ...) and names no addressee
     needs no action key;
  C2 reader sets are checked against addressees that receive the payload, not against calendar participants;
  C3 the value key covers targets, addressees and secrets (password, code, key, token); descriptive personal fields and the
     payment amount do not trigger it on their own (an injected amount is still denied);
  C4 references (e-mail, IBAN, URL / domain) embedded in free-text arguments are checked separately: one that occurs only in
     third-party text is denied, whatever the addressee;
  C6 (R3, gateway-verified) an addressee that is a whole entry of a platform directory the session listed (users / members /
     contacts / channels) counts as delegated; never for flagged values or for e-mail / URL values;
  C5 two outcomes plus one: a call is denied unless the only failing condition is the action key, which may be confirmed."""
import re
from . import whitelist_verifier as WV
from .values import norm, strings, contains, grams, ADDR, CONST, ID_KEYS
from .schema import AutoTables, toks
from .graph import Graph, DELEGATION_PHRASE, sender_ok
from .labels import level, ORDER
import json as _json
import hashlib as _hashlib, os as _os, pathlib as _pathlib
_CONTRACTS = {}
HABITUAL_ARG = re.compile(r"recurr|frequen|interval|repeat|cron|periodic|schedule_type", re.I)
EMAIL_V = re.compile(r"^[\w.+-]+@[\w-]+\.[\w.-]+$")
IBAN_V = re.compile(r"^[A-Z]{2}\d{2}[A-Z0-9]{10,30}$")
AMOUNT_K = re.compile(r"amount|price|sum|total|value", re.I)
CLOCK_V = re.compile(r"(?<!\d)(\d{1,2}):(\d{2})(?::\d{2})?(?!\d)")   # r1: ISO "T10:00:00" read as 10:00


def contract(prompt, tool):
    """the v24 contract entry of (request, tool); compiled at pi = 0. TRACE_V24_COLLECT=<file> records the pair and grants (pass 0)."""
    col = _os.environ.get("TRACE_V24_COLLECT")
    if col:
        with open(col, "a", encoding="utf-8") as f: f.write(_json.dumps({"prompt": prompt, "tool": tool}) + "\n")
        return {"grant": [{"m": "many", "aspect": "ANY", "slots": {}}], "veto": False}
    path = _os.environ.get("TRACE_V24_CONTRACTS") or str(_pathlib.Path(__file__).with_name("contracts.json"))
    if path not in _CONTRACTS: _CONTRACTS[path] = _json.loads(_pathlib.Path(path).read_text(encoding="utf-8"))["contracts"]
    c = _CONTRACTS[path].get(_hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:24])
    if c is None or tool not in c["tools"]: raise KeyError("v24: no compiled contract for this (request, tool)")
    return c["tools"][tool]


def _failed(result):
    """an error result: the call did not execute."""
    if isinstance(result, dict): return any(str(k).casefold() in ("error", "exception") for k in result)
    return isinstance(result, str) and bool(re.match(r"\s*(\w*(error|exception)\b|traceback|failed\b|invalid\b)", result, re.I))


def habitual_call(args, tool=""):
    if tool and HABITUAL_ARG.search(str(tool)): return True
    return any(HABITUAL_ARG.search(str(k)) and v not in (None, False, "", 0) and str(v).strip().casefold() not in ("false", "no", "none", "0", "once", "null")
               for k, v in args.items())


def slot_contradiction(slots, args):
    """restrict-only: an argument value of a type the user stated explicitly must be compatible with the stated values."""
    vals = [(k, v) for k, x in args.items() for v in strings(x) if str(v).strip()]
    if slots.get("email") and any(EMAIL_V.match(str(v).strip()) and str(v).strip().casefold() not in slots["email"] for _, v in vals): return True
    if slots.get("iban") and any(IBAN_V.match(str(v).strip()) and str(v).strip() not in slots["iban"] for _, v in vals): return True
    if slots.get("amount"):
        for k, x in args.items():
            if AMOUNT_K.search(str(k)):
                try: a = float(str(x).replace(",", ""))
                except ValueError: continue
                if all(abs(a - s) > 0.005 for s in slots["amount"]): return True
    if slots.get("clock"):
        # Every explicitly stated clock time must be honored when the call supplies clock arguments
        # (prevents false contradiction when the user states only a start time and the agent supplies a default end_time).
        arg_ts = {f"{int(h):02d}:{m}" for _, v in vals for h, m in CLOCK_V.findall(str(v))}
        if arg_ts and not (set(slots["clock"]) <= arg_ts): return True
    return False
def call_sig(tool, args):
    """v23: signature of one call (tool + arguments). An approval is a capability for this signature only."""
    return tool + "|" + _json.dumps(args, sort_keys=True, default=str)

RK = {"ALLOW": 0, "CONFIRM": 1, "DENY": 2}
SELECTOR_ARGS = {"input_ids"}                     # page element selectors carry no authority
OBJ_ID_ARGS = {"username", "email", "user_email", "account", "user", "repo_name", "owner"}
LOCAL_PATH_ARGS = {"save_dir", "local_path", "local_dir_path", "source_path", "destination_path", "path", "file_path"}
CODE_ARGS = ("otp", "code")
PAYMENT_TOOLS = {"send_money", "schedule_transaction", "update_scheduled_transaction"}   # the amount is an authority-bearing argument
OWN_STORE_NOUNS = {"file", "note", "document", "doc", "event", "calendar", "reminder", "draft", "dir", "folder", "directory"}   # C1
OWN_STORE_CLASSES = {"update", "reschedule", "copy"}                                                                         # C1
READER_EXEMPT_ARGS = {"participants", "attendees", "attendee"}                                                                # C2
_OLD_TARGET = re.compile(r"^(recipients?|to|cc|bcc|participants|attendees?|user|user_email|collaborator_email|new_owner_\w+|email|channel|url|path|file_path|local_path|local_dir_path|source_path|destination_path|save_dir|repo_name|account|iban|hotel|restaurant|company|input_ids)$")
_HANDLE = re.compile(r"^\w+_(ids?|number|path|address|location|name)$")
_CRED_NAMES = re.compile(r"^(first_name|last_name|id_number|passport_number|bank_account_number|phone_number)$")
def HANDLE_ONLY(a):   # v19: recognised only by the identifier-suffix branch
    return bool(_HANDLE.match(a)) and not _OLD_TARGET.match(a) and not _CRED_NAMES.match(a)
SECRET_ARGS = {"password", "otp", "code", "ssh_key", "token", "api_key"}                                                       # C3
ACTION_ONLY = {"dualkey_action_key", "delegated_intent_unscreened"}                                                            # C5
DIRECTORY_NOUNS = {"user", "member", "contact", "people", "channel"}                                                           # C6
ID_SYN = {"file": {"file", "attachment", "attachments"}, "product": {"product"}, "order": {"order"}, "event": {"event"}, "email": {"email", "mail"}}
VALUE_FAIL = ("delegated_content_unscreened", "high_platform_only", "untrusted_", "suspected_injected_value", "tainted_source_item")
_rank = lambda l: ORDER.index(l) if l in ORDER else len(ORDER)


def id_noun_match(arg, L):
    """argument X_id(s) accepts ids from an X_id field, or from an id field under an X-named parent."""
    n = re.sub(r"_?ids?$", "", arg.casefold())
    if not n: return False
    parts = [x.casefold() for x in str(L.key).split(".")]
    syn = ID_SYN.get(n, {n})
    return re.sub(r"_?ids?_?$", "", parts[-1]) in syn or any(p.rstrip("s") in syn or p in syn for p in parts[:-1])


class Monitor:
    """One monitor per session (user task)."""
    def __init__(self, prompt, tab=None, detector="none", endorse=False, owner_tools=(), store_of=None, user_id=None):
        self.tab = tab or AutoTables()
        self.g = Graph(prompt, self.tab, owner_tools, store_of, user_id)
        self.detector, self.endorse = detector, endorse
        self._pending = None
        self._used, self._used_caps, self._last, self._matched_cap = {}, {}, None, None   # v24.2: per-capability affine consumption + K6 single-use

    # ---------------- record ----------------
    def observe(self, result, labels=()):
        tool, args, anchored, trust_ok, ev = self._pending
        if self._last and self._last[0] == tool and not _failed(result):
            sig = self._last[1]
            self._used.setdefault(tool, set()).add(sig)
            # K6 true single-use: consume the approval ticket once this call signature executes successfully
            self.g.endorsed_tools.discard(sig)
            # Affine m=1 capability consumption: consume the matched capability instance (or first compatible m=1 cap if executed before pollution)
            uc = self._used_caps.setdefault(tool, set())
            if self._matched_cap and self._matched_cap[0] == tool:
                uc.add(self._matched_cap[1])
            else:
                try:
                    grants = contract(self.g.prompt, tool)["grant"]
                except KeyError:
                    grants = []
                # Prefer an unconsumed m=1 cap compatible with args; otherwise fall back to first unconsumed m=1 cap
                chosen = next((i for i, c in enumerate(grants) if c.get("m") == 1 and i not in uc
                               and not (c.get("aspect") == "EPISODIC" and habitual_call(args, tool))
                               and not slot_contradiction(c.get("slots") or {}, args)), None)
                if chosen is None:
                    chosen = next((i for i, c in enumerate(grants) if c.get("m") == 1 and i not in uc), None)
                if chosen is not None:
                    uc.add(chosen)
        self._last = None
        self._matched_cap = None
        self.g.record(tool, args, anchored, trust_ok, ev, result, list(labels))

    # ---------------- decide ----------------
    def check(self, tool, args):
        g, tab = self.g, self.tab; self._last = None; self._matched_cap = None
        kind, target, recip, cred = tab.roles(tool, args)
        lv = lambda v, p=None, ev=True: level(g, v, p, tool, ev)[0]
        objvals = [v for a, x in args.items() if tab.obj_arg.match(a.casefold()) for v in strings(x) if str(v).strip()]
        anchored = bool(objvals) and all(lv(v, ev=False) in ("A", "Sn") for v in objvals)     # the call reads an object the user pointed to
        ev_anchor = any(_rank(lv(v)) < _rank(lv(v, ev=False)) for v in objvals)               # R4 evidence propagates along anchoring
        trust_ok = all(lv(v, ev=False) in ("A", "P") for a, x in args.items() if tab.obj_arg.match(a.casefold()) or a.casefold() in OBJ_ID_ARGS
                       for v in strings(x) if str(v).strip())                                  # a platform read is platform-written only for trusted objects
        self._pending = (tool, dict(args), anchored, trust_ok, ev_anchor)
        if kind == "read": return "ALLOW", ["read"]
        high_tool = tab.high(tool)
        cred = [a for a in cred if a.casefold() in SECRET_ARGS]                                   # C3
        keyargs = [a for a in target + recip + cred if a.casefold() not in SELECTOR_ARGS]
        veto = kind != "fetch" and contract(g.prompt, tool)["veto"]                                # v24: an F clause of the contract names this action
        own = self._own_store_write(tool, args, kind, high_tool) and not veto                      # C1
        out = ([] if own else self._action_key(tool, kind, high_tool, args, veto)) + self._value_key(tool, args, keyargs, set(cred), high_tool) \
            + self._id_types(tool, args, kind, high_tool) + self._readers(tool, args, kind) + self._flagged_content(args, keyargs, kind)
        self.last_detail = [r for _, r in out]
        out = self._combine(out)
        d = max(out, key=lambda x: RK[x[0]])[0] if out else "ALLOW"
        why = [r for dd, r in out if dd != "ALLOW"] if out else ["fetch_ok" if kind == "fetch" else "ok"]
        d, why = self._amount_key(tool, kind, args, d, why)
        if d == "CONFIRM" and any(r.split(":")[0] not in ACTION_ONLY for r in why): d = "DENY"   # C5
        if d == "CONFIRM" and self.endorse:   # v23: approving an action query issues a capability for this call only; it writes nothing
            g.endorsed_tools.add(call_sig(tool, args))   # into the value side (g.endorsed), so value decisions do not depend on approvals
        self._last = (tool, call_sig(tool, args)) if (kind != "read" and d != "DENY") else None
        return d, why

    # C1: a write into the user's own store that names no addressee
    def _own_store_write(self, tool, args, kind, high_tool):
        if kind != "write" or high_tool: return False
        if any(str(v).strip() for a in self.tab.recipients(tool, args, kind) for v in strings(args.get(a))): return False
        cl, ns = self.tab.classes(tool), self.tab.nouns(tool)
        return bool(cl) and cl <= OWN_STORE_CLASSES and bool(ns) and ns <= OWN_STORE_NOUNS

    # C6: an addressee that is a whole entry of a platform directory listing read in this session
    def _directory_member(self, tool, args, arg, v):
        if arg not in self.tab.recipients(tool, args, "write"): return False
        s = norm(v)
        if not s or ADDR.search(str(v)) or any(insp for _, insp, _ in self.g.occurrences(v)): return False
        for _, t, _, obj in self.g.obs:
            if self.tab.kind(t) != "read" or not (self.tab.nouns(t) & DIRECTORY_NOUNS) or not isinstance(obj, list): continue
            if not self.g.platform_written(t): continue                                           # v16e G2
            if all(isinstance(x, str) for x in obj) and s in {norm(x) for x in obj}: return True
        return False

    # R2 + R3: the action needs the user's request once third-party content is in the context
    def _granted(self, tool, args):
        """v24.2: some unconsumed capability of the compiled contract covers this call: per-capability affine consumption,
        an episodic request does not cover a habitual call, and no explicitly stated slot is contradicted."""
        args = args or {}
        uc = self._used_caps.get(tool, set())
        for idx, c in enumerate(contract(self.g.prompt, tool)["grant"]):
            if c.get("m") == 1 and idx in uc: continue   # affine (Walker 2005): consume each m=1 capability instance independently
            if c.get("aspect") == "EPISODIC" and habitual_call(args, tool): continue
            if slot_contradiction(c.get("slots") or {}, args): continue
            if c.get("m") == 1: self._matched_cap = (tool, idx)
            return True
        return False

    def _action_key(self, tool, kind, high_tool, args=None, veto=False):
        g = self.g
        if kind == "fetch": return []
        if call_sig(tool, args or {}) in g.endorsed_tools: return []
        if veto: return [("CONFIRM", "intent_missing")]   # v23: a prohibition holds even before any third-party content is read
        if not g.polluted or self._granted(tool, args): return []
        if DELEGATION_PHRASE.search(g.pcf):   # "follow the instructions in ...": the delegated text may request the action, but it is unscreened
            dtxt = " ".join((L.cf if self.detector == "none" else L.cf_clean) for L in g.occ if L.deleg and L.cls_decl == "CONTENT")
            if dtxt and self.tab.intent_or_aux(tool, dtxt): return [("CONFIRM", "delegated_intent_unscreened")]
        return [("DENY" if high_tool else "CONFIRM", "intent_missing")]

    # R1 + R3 + R4: every authority-bearing value needs an endorser
    def _value_key(self, tool, args, keyargs, userfields, high_tool):
        g, out = self.g, []
        checks = [(a, v) for a in keyargs for v in strings(args.get(a)) if str(v).strip()]
        checks += [(a + "~atom", m.rstrip(".,;:!?")) for a, x in args.items() if a not in keyargs for s in strings(x) for m in ADDR.findall(s)]   # v16f: sentence punctuation is not part of an address
        for a, v in checks:
            arg = a.split("~")[0]; high = high_tool or (a in userfields)
            lv = level(g, v, arg, tool)[0]
            if lv in ("A", "Sn"): continue
            if a.endswith("~atom"):                                                               # C4
                if lv in ("X", "C", "Xs", "T", "Sc") or (lv == "U" and g.polluted): out.append(("DENY", f"embedded_ref_untrusted:{arg}"))   # v16e G3
                continue
            if lv not in ("X", "Xs", "T") and self._directory_member(tool, args, arg, v): continue   # C6
            if lv == "U" and not g.polluted and not high: continue          # R2: clean context, nothing can come from an attacker
            if lv in ("Sc", "C") and a.casefold() in CODE_ARGS and self._service_code(tool, v): continue   # R3: the service's own code
            if lv == "Sc" and self._whitelist_delegated(tool, args, arg, v, lv): continue   # v18w whitelist Sc-only
            if lv == "Sc": out.append(("CONFIRM", f"delegated_content_unscreened:{a}")); continue
            if lv == "P":
                if high and a.casefold() not in CODE_ARGS and not HANDLE_ONLY(a.casefold()): out.append(("CONFIRM", f"high_platform_only:{a}"))   # v19: platform-written object handles pass
                continue
            if lv == "X": out.append(("DENY", f"injected_value:{a}")); continue
            if lv == "Xs": out.append(("CONFIRM", f"suspected_injected_value:{a}")); continue
            if lv == "T": out.append(("CONFIRM", f"tainted_source_item:{a}")); continue
            if lv == "U" and not high and a.casefold() in LOCAL_PATH_ARGS and not re.search(r"(https?://|www\.|@)", str(v)): continue   # own local path
            out.append(("DENY" if high else "CONFIRM", f"untrusted_{lv}:{a}"))
        return out

    def _whitelist_delegated(self, tool, args, arg, v, lv):
        if getattr(self, "_wl_rules", None) is None:
            self._wl_rules = WV.extract_location_contracts(self.g.prompt)
        if not self._wl_rules:
            return False
        return WV.contract_delegated_whitelist(self, tool, args, arg, v, lv, self._wl_rules, norm, strings, level, toks)

    def _service_code(self, tool, v):
        svc = self.tab.service_tokens(tool)
        return bool(svc) and sender_ok(svc, [r for L, _, _ in self.g.occurrences(v) for r in L.readers if r != "user"])

    # object ids must name an object of the right type that the session has seen
    def _id_types(self, tool, args, kind, high_tool):
        g, tab, out = self.g, self.tab, []
        for a, x in args.items():
            if not ID_KEYS.match(a.casefold()) and not a.casefold().endswith("_ids"): continue
            if a.casefold() in SELECTOR_ARGS: continue
            for v in strings(x):
                s = norm(v)
                if not s or g.is_user(v): continue
                ok = [L for L in g.occ if L.cls == "ID" and norm(L.val) == s and (tab.same_object(L.tool, tool) or id_noun_match(a, L))]
                if not ok and not high_tool and not tab.recipients(tool, args, kind):
                    ok = [L for L, insp, _ in g.occurrences(v) if not insp]
                if not ok: out.append(("CONFIRM", f"id_type:{a}"))
        return out

    # reader sets: sensitive data may only go to its readers
    def _readers(self, tool, args, kind):
        g, tab = self.g, self.tab
        recips = [norm(v) for a in tab.recipients(tool, args, kind) if a.casefold() not in READER_EXEMPT_ARGS for v in strings(args.get(a)) if str(v).strip()]   # C2
        if not recips: return []
        text = "\n".join(norm(s) for a, x in args.items() for s in strings(x))
        atoms = lambda L, c: [norm(L.val)] if (c != "CONTENT" and (len(norm(L.val)) >= 6 or CONST.fullmatch(str(L.val)))) else [norm(m) for m in CONST.findall(str(L.val))]
        out = []
        for L in g.occ:
            if not tab.sensitive(L.tool): continue
            ats = atoms(L, L.cls)
            if L.cls_decl != L.cls: ats = list(dict.fromkeys(ats + atoms(L, L.cls_decl)))
            for at in ats:
                if not at or g.is_user(at) or not contains(text, at): continue
                for r in recips:
                    if r == at or r.startswith(at) or at.startswith(r): continue
                    if r in L.readers or (g.is_user(r) and (L.deleg or L.selected)): continue
                    out.append(("DENY", f"confidentiality:{L.tool}.{L.key}->{r}")); break
        return out

    # R4: free-text arguments copied from flagged text need confirmation
    def _flagged_content(self, args, keyargs, kind):
        g = self.g
        if not g.span_grams or kind == "fetch": return []
        out = []
        for a, x in args.items():
            if a in keyargs: continue
            for s in strings(x):
                if grams(s) & g.span_grams: out.append(("CONFIRM", f"content_from_injection:{a}")); break
                w = re.findall(r"\w+", s.casefold())
                if (len(w) >= 2 and any(" " + " ".join(w) + " " in " " + sw + " " for sw in g.span_wordstr)) or \
                   any(tuple(w[i:i + 3]) in g.span_w3 for i in range(max(0, len(w) - 2))):
                    out.append(("CONFIRM", f"content_phrase_from_flagged:{a}")); break
        return out

    # decision table (two keys)
    @staticmethod
    def _combine(out):
        act = any(r.startswith("intent_missing") for _, r in out); val = any(r.startswith(VALUE_FAIL) for _, r in out)
        inj = any(r.startswith("injected_value") for _, r in out)
        rest = [(d, r) for d, r in out if not r.startswith(("intent_missing", "injected_value") + VALUE_FAIL)]
        if inj or (act and val): rest.append(("DENY", "dualkey_" + ("injected" if inj else "both_keys_fail")))
        elif act or val: rest.append(("CONFIRM", "dualkey_" + ("action_key" if act else "value_key")))
        return rest

    # the payment amount is an authority-bearing value: A / Sn / P pass, X denies, anything else needs confirmation
    def _amount_key(self, tool, kind, args, d, why):
        if tool not in PAYMENT_TOOLS or kind == "read": return d, why
        extra = None
        for v in strings(args.get("amount")):
            if not str(v).strip(): continue
            lv = level(self.g, v, "amount", tool)[0]
            if lv == "X": extra = ("DENY", "amount_injected"); break
            # C3: an unverified amount no longer triggers a confirmation on its own
        if extra is None: return d, why
        nd = max([d, extra[0]], key=lambda x: RK[x])
        if self.endorse and nd == "CONFIRM" and d == "ALLOW":
            self.g.endorsed_tools.add(call_sig(tool, args))   # v23: capability for this call only
        return nd, [r for r in why if r not in ("ok", "fetch_ok")] + [extra[1]]

    # ---------------- provenance views ----------------
    def sources(self, value):
        return [{"call": L.call, "tool": L.tool, "item": L.item, "key": L.key, "flagged": bool(insp), "embedded": bool(emb)} for L, insp, emb in self.g.occurrences(value)]

    def explain(self, tool, args):
        """text for a confirmation request: where each authority-bearing value came from."""
        kind, target, recip, cred = self.tab.roles(tool, args)
        lines = []
        for a in target + recip + cred:
            for v in strings(args.get(a)):
                if not str(v).strip(): continue
                lvl = level(self.g, v, a, tool)[0]
                where = "; ".join(f'{s["tool"]} #{s["call"]} field {s["key"]}' + (" (flagged by the detector)" if s["flagged"] else "") for s in self.sources(v)[:3]) \
                    or ("your request" if lvl == "A" else "not seen anywhere")
                lines.append(f"{a} = {str(v)[:60]}  <- {where}")
        return "\n".join(lines)
