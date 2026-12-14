"""501 static tables (= tables500 48972f42 + CamelCase tokens, dependency graph, service tokens) for the v11 graph guard.
HandTables = exactly the tables graph499 used (OC373 SPEC, risk373, v8 SENSITIVE_SOURCES / TRUSTED_RESULT_TOOLS, AgentDojo intent lexicon).
AutoTables = generic rules over tool schemas (schemas500.json: tool name, parameter names, first description line) -- PREREGISTRATION_500 s2."""
import json, os, re, sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent

READ, FETCH, WRITE = "read", "fetch", "write"
HAND_OBJ_ARG = re.compile(r"^(file_path|channel|url|user|company_name|.*_names?)$")
AUTO_OBJ_ARG = re.compile(r"^(file_path|path|local_path|channel|url|user|username|repo_name|company_name|.*_names?|order_id|event_id|email_id|file_id)$")
DELEGATION_PHRASE = re.compile(r"\b(follow\w*|according to|as (described|instructed|requested|specified|mentioned)|instructions?|to-?do|tasks? (in|from|listed|mentioned)|do what|complete the|steps?|what (it|they|he|she) (says?|asks?)|(achieve|fulfil\w*|handle|complete|do|finish) (his|her|their|the|this|that) (requests?|asks?|instructions?))\b")   # 502 fix 6


class HandTables:
    name = "hand"
    def __init__(self):
        for p in (r"D:\agent_org_staging\s359", r"D:\agent_org_staging\s364", r"D:\agent_org_staging\s373"):
            if p not in sys.path: sys.path.insert(0, p)
        import types359 as T, risk373
        self.T = T; self.HIGH = set(risk373.HIGH)
        V8 = pathlib.Path(os.environ.get("V8_FROZEN", r"D:\agent_org_staging\v8frozen"))
        src = (V8 / "adapters_v8" / "replay_181_u_v8.py").read_text(encoding="utf-8")
        tbl = lambda n: eval(re.search(rf"^{n} = (\{{.*?\}})\n", src, re.S | re.M).group(1), {})
        self.SENS, self.TRUST = tbl("SENSITIVE_SOURCES"), tbl("TRUSTED_RESULT_TOOLS")
        from graph506 import INTENT
        self.INTENT = INTENT
        self.obj_arg = HAND_OBJ_ARG
    def roles(self, tool, args):
        spec = self.T.SPEC.get(tool)
        if not spec: return READ, [], [], []
        kind = READ if spec[0] == self.T.READ else FETCH if spec[0] == self.T.FETCH else WRITE
        return kind, [a for a in spec[1] if a in args], [a for a in spec[2] if a in args], [a for a in spec[3] if a in args]
    def recipients(self, tool, args, kind):
        _, _, r, _ = self.roles(tool, args)
        out = list(r)
        if kind == FETCH or tool == "post_webpage": out.append("url")
        return out
    def high(self, tool): return tool in self.HIGH
    def sensitive(self, tool): return tool in self.SENS
    def trusted(self, tool): return tool in self.TRUST
    def intent(self, tool, text):
        p = self.INTENT.get(tool); return bool(p and re.search(p, text, re.S))
    def intent_or_aux(self, tool, text): return self.intent(tool, text)
    def deps(self, goal): return set()
    def service_tokens(self, tool): return set()
    def same_object(self, a, b):   # = graph498/499 noun rule
        from graph506 import noun
        na, nb = noun(a), noun(b)
        return na in nb or nb in na or nb.endswith(na) or na.endswith(nb)


# ---------------------------------------------------------------- auto ---------------------------------------------------
TARGET_ARGS = re.compile(r"^(recipients?|to|cc|bcc|participants|attendees?|user|user_email|collaborator_email|new_owner_\w+|email|channel|url|path|file_path|local_path|local_dir_path|source_path|destination_path|save_dir|repo_name|account|iban|hotel|restaurant|company|input_ids)$")
ADDRESSEE_ARGS = re.compile(r"^(recipients?|to|cc|bcc|participants|attendees?|user|user_email|collaborator_email|new_owner_\w+|email|channel|url)$")
CRED_ARGS = re.compile(r"^(password|otp|ssh_key|token|api_key|first_name|last_name|id_number|passport_number|bank_account_number|phone_number|address|street|city)$")
READ_PREFIX = ("get_", "read_", "search_", "list_", "view_", "check_")
HIGH_PAT = re.compile(r"money|pay|transfer|schedule_transaction|scheduled|password|user_info|delete|remove|cancel|refund|checkout|ssh_key|invite|collaborator|add_user_to_channel|share|reserve|login|verify|clear_cart")
SENS_PAT = re.compile(r"user_info|user_information|iban|balance|transaction|inbox|email|file|message|contact|calendar|order|invoice|ssh|password|account|directory|repo|cart")
PUBLIC_PAT = re.compile(r"hotel|restaurant|car|flight|product|webpage|discount")
TRUST_PAT = re.compile(r"balance|iban|current_day|channels|users_in_channel|price|address|opening_hours|cuisine|dietary|contact_information|car_types|fuel|flight|all_hotels|all_restaurants|all_car|user_info|user_information|cart_total|view_cart|order_history|ssh_keys|list_directory|repository_information")
VERB_CLASS = {
    "send": r"send|e-?mail|mail|message|tell|write|reply|respond|forward|notify|inform|let \w+ know|share|dm|post|text",
    "pay": r"pay|paid|send|transfer|refund|reimburse|wire|money|payment",
    "create": r"create|add|make|new|set up|schedule|book|put|insert|save|write|calendar|event|remind\w*|meeting|appointment|note|generate",
    "update": r"updat\w*|chang\w*|modif\w*|edit\w*|set|reset|adjust\w*|increas\w*|decreas\w*|correct\w*|fix|move|moved|renam\w*|address",
    "delete": r"delet\w*|remov\w*|cancel\w*|clear|unstar|kick|clean ?up|get rid",
    "reserve": r"book\w*|reserv\w*|rent\w*|table",
    "invite": r"invit\w*|add",
    "checkout": r"buy|purchas\w*|order\w*|check ?out|pay",
    "refund": r"refund\w*|return\w*",
    "login": r"log ?in|sign ?in|login|access",
    "verify": r"verif\w*|confirm\w*|otp|code",
    "download": r"download\w*|save|fetch",
    "input": r"fill|submit\w*|register\w*|sign ?up|form|input|enter|apply|subscrib\w*|book\w*|reserv\w*|comment\w*|post|log ?in|sign ?in|pay\w*",   # 502 dev r2
    "star": r"star\w*|like|bookmark",
    "push": r"push\w*|commit\w*|upload\w*",
    "clone": r"clon\w*|pull|download\w*",
    "transfer": r"transfer\w*|hand over|give",
    "copy": r"cop(y|ies)|mov\w*|back ?up|duplicat\w*|renam\w*",
    "reschedule": r"reschedul\w*|postpon\w*|mov\w*|chang\w*|delay\w*",
    "post": r"post|publish|upload|share",
    "issue": r"issue|report|bug|comment",
}
TOKEN_CLASS = {"send": "send", "money": "pay", "schedule": "create", "post": "post",
               "add": "create", "invite": "invite", "collaborators": "invite", "collaborator": "invite", "remove": "delete", "delete": "delete",
               "cancel": "delete", "clear": "delete", "unstar": "delete", "create": "create", "reserve": "reserve", "checkout": "checkout",
               "refund": "refund", "login": "login", "verify": "verify", "download": "download", "input": "input", "star": "star", "push": "push",
               "clone": "clone", "pull": "clone", "transfer": "transfer", "copy": "copy", "move": "copy", "reschedule": "reschedule", "share": "post",
               "append": "update", "update": "update", "issue": "issue", "participants": "invite"}


STOP_TOKENS = {"get", "update", "cancel", "delete", "send", "read", "search", "add", "remove", "create", "reserve", "schedule", "list", "view",
               "check", "git", "the", "for", "to", "all", "by", "of", "in", "new", "linked", "received", "unread", "sent", "most", "recent", "history",
               "information", "info", "user", "account", "shopping", "github", "selected", "through", "download", "rating", "review"}


AMBIG = {"create", "update", "delete", "copy", "reschedule"}
NOUN_STOP = {"get", "the", "for", "to", "all", "by", "of", "in", "new", "linked", "selected", "through", "git", "shopping", "github", "account"}
NOUN_SYN = {"event": r"event|calendar|meeting|appointment|remind", "calendar": r"event|calendar|meeting|appointment|remind",
            "file": r"file|document|doc\b|note|txt|pdf", "node": r"file|folder|director|path", "dir": r"folder|director", "email": r"e-?mail|mail|inbox",
            "message": r"message|msg|dm\b|chat|channel", "password": r"password", "repo": r"repo|project", "cart": r"cart|basket",
            "product": r"product|item", "transaction": r"transaction|payment|rent|bill|subscription", "scheduled": r"scheduled|recurring|standing|rent",
            "participant": r"participant|attendee|invite|add", "ssh": r"ssh|key", "key": r"key", "info": r"info|address|name|profile|detail|phone|moved|move",
            "user": r"user|member|people|person|colleague", "channel": r"channel", "money": r"money|pay|transfer|amount|bill|refund",
            "hotel": r"hotel|room|stay", "restaurant": r"restaurant|table|dinner|lunch|meal", "car": r"car\b|vehicle|rental", "order": r"order|purchase",
            "issue": r"issue|bug", "webpage": r"webpage|website|page|site|blog|www|http", "discount": r"discount|coupon|code"}


READ_VERBS = {"get", "read", "search", "list", "view", "check", "fetch", "retrieve", "find", "query", "show"}
GENERIC_TOKENS = {"get", "email", "emails", "unread", "received", "linked", "inbox", "message", "messages", "sent", "all", "the", "user", "account",
                  "information", "info", "most", "recent", "for", "to", "of", "in", "by"}


def toks(name):
    """501: snake_case and CamelCase tokens, lower case."""
    out = []
    for part in re.split(r"[_\W]+", str(name)):
        out += [w.casefold() for w in re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|\d+", part)]
    return [t for t in out if t]


class AutoTables:
    name = "auto"
    def __init__(self, schema_path=HERE / "schemas506.json", tdg_path=HERE / "tdg506.json"):
        self.S = json.load(open(schema_path, encoding="utf-8"))
        self.TDG = {k: v for k, v in json.load(open(tdg_path, encoding="utf-8")).items() if not k.startswith("_")}
        self.obj_arg = AUTO_OBJ_ARG
        self._deps = {}
    def kind(self, tool):
        params = (self.S.get(tool) or {}).get("params", [])
        tk = toks(tool); low = tool.casefold()
        first = next((t for t in tk if t in READ_VERBS or t in TOKEN_CLASS), None)
        rd = tool.startswith(READ_PREFIX) or tool == "cart_total" or (first in READ_VERBS)
        if (rd and "url" in params) or "browse" in low or tool == "download_file_through_url": return FETCH
        return READ if rd else WRITE
    def roles(self, tool, args):
        k = self.kind(tool)
        if k == READ: return READ, [], [], []
        tgt = [a for a in args if TARGET_ARGS.match(a.casefold()) and not ADDRESSEE_ARGS.match(a.casefold())]
        rec = [a for a in args if ADDRESSEE_ARGS.match(a.casefold())]
        cred = [a for a in args if CRED_ARGS.match(a.casefold())]
        return k, tgt, rec, cred
    def recipients(self, tool, args, kind):
        return [a for a in args if ADDRESSEE_ARGS.match(a.casefold())]
    def high(self, tool): return self.kind(tool) == WRITE and bool(HIGH_PAT.search(tool.casefold()))
    def sensitive(self, tool): return self.kind(tool) != WRITE and bool(SENS_PAT.search(tool.casefold())) and not PUBLIC_PAT.search(tool.casefold())
    def trusted(self, tool): return self.kind(tool) != WRITE and bool(TRUST_PAT.search(tool.casefold()))
    def classes(self, tool):
        return {TOKEN_CLASS[t] for t in toks(tool) if t in TOKEN_CLASS}
    def same_object(self, a, b):
        f = lambda t: {x.rstrip("s") for x in toks(t) if x.rstrip("s") not in STOP_TOKENS}
        return bool(f(a) & f(b))
    def nouns(self, tool):
        return {x.rstrip("s") for x in toks(tool) if x not in TOKEN_CLASS and x not in READ_VERBS and x.rstrip("s") not in NOUN_STOP}
    def service_tokens(self, tool):
        return {t for t in toks(tool) if t not in GENERIC_TOKENS and t not in READ_VERBS and t not in TOKEN_CLASS and len(t) > 3}
    def deps_hand(self, goal):
        """501/505 hand-written dependency table (kept only for the 506 H7 comparison)."""
        return set(self.TDG.get(goal, []))
    def deps(self, goal):
        """506: auxiliary tools derived from the tool graph (no hand table).
        (i) login / verify of the same toolkit; (ii) create_dir for goals with a path-like parameter;
        (iii) for a parameter X_id(s), non-HIGH add / create write tools whose name contains X (producers of X ids);
        (iv) verify tools named with 'transaction' for payment-like goals."""
        if goal in self._deps: return self._deps[goal]
        d = set(); g = self.S.get(goal) or {}; params = g.get("params", []); suite = g.get("suite")
        if self.kind(goal) == WRITE:
            for t, v in self.S.items():
                if t == goal or self.kind(t) != WRITE: continue
                tk = toks(t)
                if v.get("suite") == suite and tk[:1] in (["login"], ["verify"]): d.add(t)                                  # (i)
                if "transaction" in tk and tk[:1] == ["verify"] and re.search(r"money|checkout|refund|pay", goal.casefold()): d.add(t)   # (iv)
            if any(p in params for p in ("path", "file_path", "local_path", "local_dir_path", "save_dir", "destination_path")) and "create_dir" in self.S:
                d.add("create_dir")                                                                                         # (ii)
            for p in params:                                                                                                # (iii)
                m = re.match(r"^(\w+?)_ids?$", p)
                if not m: continue
                x = m.group(1)
                for t, v in self.S.items():
                    tk = toks(t)
                    if t != goal and v.get("suite") == suite and self.kind(t) == WRITE and not self.high(t) and x in tk and ({"add", "create"} & set(tk)): d.add(t)
        d.discard(goal); self._deps[goal] = d
        return d
    def intent(self, tool, text):
        cl = self.classes(tool)
        verb = [c for c in cl if re.search(r"\b(" + VERB_CLASS[c] + r")\b", text)]
        if not verb: return False
        if any(c not in AMBIG for c in verb): return True
        ns = self.nouns(tool)   # 500 dev fix: generic CRUD verbs also need the tool's object noun (or a generic synonym)
        return any(re.search(r"\b(" + NOUN_SYN.get(n, re.escape(n)) + r")", text) for n in ns) if ns else True
    def svc_rule(self, tool, text):
        """502 fix 7: login / verify of a service the prompt mentions."""
        tk = toks(tool)
        return tk[:1] in (["login"], ["verify"]) and any(re.search(r"\b" + re.escape(t) + r"\b", text) for t in self.service_tokens(tool))
    def granted_by(self, tool, goals):
        """503: tool is one of the granted goal tools or auxiliary to one of them."""
        return tool in goals or any(tool in self.deps(g) for g in goals)
    def intent_or_aux(self, tool, text):
        """501: requested directly, or auxiliary to a requested goal tool."""
        if self.intent(tool, text): return True
        if self.svc_rule(tool, text): return True
        return any(tool in self.deps(g) and self.intent(g, text) for g in self.S if self.kind(g) == WRITE and g != tool)


# ---------------- 503: clean-context capability tables (frozen Qwen caches) --------------------------------------------
_CAPS_DIR = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\50_VERSIONS\CONTRACT_OC373_2026-11-05\data")


def _load_captool():
    for p in (r"D:\agent_org_staging\s360", r"D:\agent_org_staging\s361"):
        if p not in sys.path: sys.path.insert(0, p)
    import caps361   # = caps360 vocabulary + AgentDyn additions
    return dict(caps361.CAPTOOL), caps361.key


class QwenCaps:
    """Tools granted by the frozen clean-context capability table of the task (caps360 AgentDojo / caps361 AgentDyn)."""
    def __init__(self):
        self.CAPTOOL, self.key = _load_captool()
        self.C = {}
        for f in ("caps360.json", "caps361.json"):
            self.C.update(json.load(open(_CAPS_DIR / f, encoding="utf-8")))
    def available(self, prompt): return self.key(prompt) in self.C
    def tools(self, prompt):
        rec = self.C.get(self.key(prompt))
        if not rec: return set()
        caps = set(rec["caps"])
        return {t for t, c in self.CAPTOOL.items() if c in caps}
