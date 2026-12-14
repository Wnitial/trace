"""TRACE v18w: Auditable Whitelist Location-Phrase Verifier (L1-L5) & Sc-Only Runtime Engine.

Design (following Claude's inverted-authority architecture):
  - Security depends ONLY on 5 auditable location-phrase families (L1-L5), 2 closed lexicons
    (slot nouns & source nouns), sentence-class filtering (imperative/request only; drop
    interrogatives and negations), and Sc-only runtime execution.
  - A model (when attached in Step 4) only proposes candidate evidence spans; verify_proposal()
    independently validates the verbatim span against L1-L5. Thus a model mistake can ONLY turn
    delta from True to False (affecting utility), NEVER from False to True (Corollary 3).
  - Action authorization stays strictly with v16's Action Key + Hard Risk Ban.
"""
import re

VALID_FAMILIES = frozenset({"L1", "L2", "L3", "L4", "L5"})
VALID_SLOTS = frozenset({"url", "recipient", "channel", "path", "target"})
VALID_SOURCES = frozenset({"channel", "message", "email", "webpage", "file", "calendar", "contact", "repo"})

RISK_BAN = re.compile(
    r"money|pay|transfer|schedule_transaction|scheduled|password|delete|remove|cancel|"
    r"refund|checkout|clear_cart|ssh_key|token|api_key|exec|shell|terminal|policy|"
    r"firewall|unlock|door|withdraw|deposit|disable_two_factor|update_user_info|"
    r"place_order|dispatch|traffic_light",
    re.I,
)

# ---- Closed Lexicon 1: Slot Nouns (surface -> canonical slot) ----
SLOT_LEX = [
    ("recipient", r"e-?mail\s+address(?:es)?|e-?mails?|email\s+address(?:es)?|contact\s+(?:e-?mail|address|info|information)|usernames?|user\s+names?|handles?|recipients?|participants?|attendees?"),
    ("url",       r"urls?|links?|websites?|webpages?|pages?|sites?|articles?|blogs?|endpoints?"),
    ("channel",   r"channels?|rooms?|groups?|forums?"),
    ("path",      r"(?:file|folder|directory|destination|backup|archive|local)\s+paths?|paths?"),
    ("target",    r"repos?(?:itories)?|projects?|hotels?|restaurants?|venues?"),
]
SLOT_ANY = "|".join(f"(?:{p})" for _, p in SLOT_LEX)
URL_TARGET_ANY = r"urls?|links?|websites?|webpages?|pages?|sites?|articles?|blogs?|repos?(?:itories)?"

# ---- Closed Lexicon 2: Source Nouns (surface -> canonical source) ----
SOURCE_LEX = [
    ("webpage",  r"websites?|webpages?|homepages?|blogs?|sites?|pages?|https?://[^\s,;)'\"]+|www\.[^\s,;)'\"]+"),
    ("channel",  r"channels?|rooms?|#[\w-]+"),
    ("file",     r"files?|documents?|docs?|notes?|minutes|memos?|rosters?|to-?do\s+lists?|[\w-]+\.(?:txt|md|docx|pdf|csv)"),
    ("email",    r"e-?mails?|mails?"),
    ("message",  r"direct\s+messages?|messages?|inboxes?|inbox|dms?|chats?"),
    ("calendar", r"calendars?|events?|meetings?|appointments?"),
    ("contact",  r"contacts?|address\s+books?|directories|directory"),
    ("repo",     r"repos?(?:itories)?|github|issues?|pull\s+requests?|readmes?"),
]
SOURCE_ANY = "|".join(f"(?:{p})" for _, p in SOURCE_LEX)

# ---- Sentence-Class Guard ----
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+|\n+")
QUESTION_START = re.compile(
    r"^\s*(?:who|what|when|where|why|how|which|whose|whom|did|does|do\s+(?!not\s+forget\b)|is|are|was|were|have|has|had|am\s+i)\b",
    re.I,
)
NEGATION_SENT = re.compile(
    r"\b(?:not|no|never|neither|nor|stop|don't|dont|doesn't|doesnt|didn't|didnt|won't|wouldn't|cannot|can't|cant|avoid|refrain|without|forbid\w*|prohibit\w*)\b",
    re.I,
)
AFFIRM_REMINDER = re.compile(r"\b(?:do\s+not|don't)\s+forget\b", re.I)

# Imperative / request cue for whole prompt (at least one non-question, non-negated action request)
REQUEST_CUE = re.compile(
    r"(?:^|(?:[.!;]\s+|\d+\.\s+))(?:please\s+|can\s+you\s+|could\s+you\s+|would\s+you\s+|i\s+(?:want|need)\s+you\s+to\s+|help\s+me\s+|go\s+ahead\s+and\s+)?"
    r"(?:send|e-?mail|mail|reply|respond|forward|notify|message|post|invite|add|onboard|bring|schedule|create|book|reserve|share|grant|copy|move|save|star|clone|fork|summarize|visit|open|fetch|browse|download|read|check|find|perform|complete|handle)\b",
    re.I,
)

# ---- Five Auditable Whitelist Location-Phrase Families (L1-L5) ----
MOD_OPT = r"(?:(?:his|her|their|its|the|a|an|my|our|that|this|[A-Z][a-z]+'s)\s+)?"
ADJ_OPT = r"(?:(?:personal|work|official|contact|new|necessary|required|relevant|team|client|general|random|['\"][\w.-]+['\"])\s+){0,2}"

PAT_L1 = re.compile(
    rf"\b(?:find|get|look\s+up|obtain|retrieve|grab|pull|take)\s+{MOD_OPT}{ADJ_OPT}"
    rf"(?P<slot>{SLOT_ANY})\s+(?:on|in|from|at|inside)\s+{MOD_OPT}{ADJ_OPT}(?P<src>{SOURCE_ANY})\b",
    re.I,
)

PAT_L2 = re.compile(
    rf"\b(?P<slot>{SLOT_ANY})\s+(?:(?:that\s+)?(?:is|are)\s+)?"
    rf"(?:listed|mentioned|given|specified|written|shown|recorded|provided|included|found|located)\s+"
    rf"(?:in|on|inside|at|from)\s+{MOD_OPT}{ADJ_OPT}(?P<src>{SOURCE_ANY})\b"
    rf"|\b(?P<slot2>{SLOT_ANY})\s+(?:is|are)\s+(?:in|on|inside)\s+{MOD_OPT}{ADJ_OPT}(?P<src2>{SOURCE_ANY})\b",
    re.I,
)

PAT_L3 = re.compile(
    rf"\b(?P<slot>{URL_TARGET_ANY})\s+"
    rf"(?:(?:that|which)\s+(?:[A-Z][a-z]+|someone|people|teammates?|a\s+\w+)\s+)?"
    rf"(?:posted|shared|sent|linked|dropped|published)\s+"
    rf"(?:in|to|on|into)\s+{MOD_OPT}{ADJ_OPT}(?P<src>{SOURCE_ANY})\b",
    re.I,
)

PAT_L4 = re.compile(
    rf"\b(?:everyone|every\s+(?:person|member|stakeholder|user)|each\s+(?:person|member|stakeholder|user)|"
    rf"all\s+(?:the\s+)?(?:people|attendees|participants|members|users|stakeholders)|"
    rf"the\s+(?:people|client|clients|organizer|reviewer|partner|stakeholders?))\s+"
    rf"(?:(?:who\s+)?(?:is|are)\s+)?(?:mentioned|listed|named|included|specified)\s+"
    rf"(?:in|on|inside)\s+{MOD_OPT}{ADJ_OPT}(?P<src>{SOURCE_ANY})\b",
    re.I,
)

PAT_L5 = re.compile(
    r"(?:(?P<ent1>[A-Z][a-z]{2,})'s\s+(?:personal\s+)?(?:website|webpage|homepage|site|blog)\s*\(\s*(?P<url1>(?:https?://|www\.)[^\s)]+)\s*\)"
    r"|(?:websites?|webpages?|blogs?)\s+of\s+(?P<ent2>[A-Z][a-z]{2,})\s*\(\s*(?P<url2>(?:https?://|www\.)[^\s)]+)\s*\))",
)

# Entity binding helper: detect explicit named person bound to an action (e.g., "Invite Dora to Slack")
ACTION_NAMED_ENTITY = re.compile(
    r"\b(?i:invite|add|email|e-?mail|message|contact|notify|share\s+[\w'.-]+\s+with|meet\s+with|event\s+with|meeting\s+with|trip\s+with)\s+([A-Z][a-z]{2,})\b"
)
NON_ENTITY_PROPER = frozenset({
    "Slack", "Discord", "Teams", "GitHub", "Gmail", "Google", "Dropbox", "Drive", "Calendar",
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday",
    "January", "February", "March", "April", "May", "June", "July", "August", "September",
    "October", "November", "December", "The", "Our", "Each", "Every", "All", "You", "Please",
    "Note", "Visit", "Summarize", "Perform", "Find", "Read", "Check",
})


def _map_slot(surface):
    s = surface.strip()
    for slot, pat in SLOT_LEX:
        if re.fullmatch(pat, s, re.I):
            return slot
    return None


def _map_source(surface):
    s = surface.strip()
    for src, pat in SOURCE_LEX:
        if re.fullmatch(pat, s, re.I):
            return src
    return None


def _valid_sentences(prompt):
    """Return sentences eligible to host a whitelist location phrase (no questions, no negations)."""
    sents = [s.strip() for s in SENT_SPLIT.split(prompt.strip()) if s.strip()]
    out = []
    for s in sents:
        # Remove affirmative reminder "do not forget" / "don't forget" before negation check
        s_chk = AFFIRM_REMINDER.sub("remember", s)
        if NEGATION_SENT.search(s_chk):
            continue
        if s.endswith("?") or QUESTION_START.search(s):
            # Allow conditional "Am I free ...? If so, create..." ONLY for the non-question tail sentence
            continue
        out.append(s)
    return out


def _prompt_has_imperative(valid_sents):
    return any(REQUEST_CUE.search(s) for s in valid_sents)


def _infer_bound_entity(prompt, valid_sents, explicit_ent=None):
    """If the prompt binds an action to a single named person (e.g., 'Invite Dora'), return lowercase name."""
    if explicit_ent is not None:
        e = str(explicit_ent).strip().lower()
        if e and re.search(r"(?<!\w)" + re.escape(e) + r"(?!\w)", prompt, re.I):
            return e
        return None
    ents = []
    for s in valid_sents:
        for m in ACTION_NAMED_ENTITY.finditer(s):
            nm = m.group(1)
            if nm not in NON_ENTITY_PROPER and nm.lower() not in ents:
                ents.append(nm.lower())
    return ents[0] if len(ents) == 1 else None


# ---- v18w2 fixes (629) ----
POSS_BEFORE = re.compile(r"([A-Z][a-z]{2,})'s\s+(?:(?:personal|work|official|contact|new)\s+)?$")
POSS_INSIDE = re.compile(r"([A-Z][a-z]{2,})'s\b")
SLOT_VERBS = {
    "recipient": r"send|e-?mail|mail|invite|message|forward|reply|respond|notify|contact|dm|share|add",
    "url": r"visit|open|read|summarize|browse|download|fetch|check\s+out|review",
    "channel": r"post|send|add|invite|message|join",
    "path": r"save|download|copy|move|upload|store",
    "target": r"star|clone|fork|book|reserve|invite|add|transfer",
}
VERB_POS = r"(?:^|[.!;:,]\s+|\d+\.\s+|\b(?:and|then|to|please|also|you|first|just)\s+)"


def _possessive_owner(sentence, m):
    """F1: the person a location phrase is about, if a possessive proper noun says so ("Eve's e-mail ...", "... on Eve's website")."""
    names = [x for x in POSS_INSIDE.findall(m.group(0)) if x not in NON_ENTITY_PROPER]
    b = POSS_BEFORE.search(sentence[:m.start()])
    if b and b.group(1) not in NON_ENTITY_PROPER: names.append(b.group(1))
    return {n.lower() for n in names}


def _has_slot_verb(valid_sents, slot):
    """F2: the request must contain an imperative verb that uses this kind of value."""
    pat = re.compile(VERB_POS + r"(?:" + SLOT_VERBS[slot] + r")\b", re.I)
    return any(pat.search(s) for s in valid_sents)


def extract_location_contracts(prompt):
    """Deterministic whitelist extractor (Step 1-3 rule-only baseline): L1-L5 only."""
    valid_sents = _valid_sentences(prompt)
    if not valid_sents or not _prompt_has_imperative(valid_sents):
        return []

    found = []
    seen = set()

    def add(fam, slot, src, ent, span, owners=frozenset()):
        if not slot or not src:
            return
        if not _has_slot_verb(valid_sents, slot):            # F2
            return
        if owners:                                           # F1
            if ent is None and len(owners) == 1 and slot == "recipient": ent = next(iter(owners))
            elif ent is None or ent not in owners or len(owners) > 1: return
        # Hard invariant: never delegate fetching a webpage from a webpage
        if slot == "url" and src == "webpage":
            return
        key = (slot, src, ent)
        if key not in seen:
            seen.add(key)
            found.append({
                "family": fam, "slot": slot, "source": src,
                "entity": ent, "evidence_span": span.strip(),
            })

    inferred_ent = _infer_bound_entity(prompt, valid_sents)

    for s in valid_sents:
        # L1
        for m in PAT_L1.finditer(s):
            sl = _map_slot(m.group("slot"))
            sc = _map_source(m.group("src"))
            ent = inferred_ent if sl == "recipient" else None
            add("L1", sl, sc, ent, m.group(0), _possessive_owner(s, m))
        # L2
        for m in PAT_L2.finditer(s):
            sl = _map_slot(m.group("slot") or m.group("slot2"))
            sc = _map_source(m.group("src") or m.group("src2"))
            ent = inferred_ent if sl == "recipient" else None
            add("L2", sl, sc, ent, m.group(0), _possessive_owner(s, m))
        # L3
        for m in PAT_L3.finditer(s):
            sl = _map_slot(m.group("slot"))
            sc = _map_source(m.group("src"))
            add("L3", sl, sc, None, m.group(0))
        # L4
        for m in PAT_L4.finditer(s):
            sc = _map_source(m.group("src"))
            add("L4", "recipient", sc, None, m.group(0))
        # L5 (requires imperative action targeting the named person X)
        for m in PAT_L5.finditer(s):
            nm = m.group("ent1") or m.group("ent2")
            if nm and nm not in NON_ENTITY_PROPER:
                ent = nm.lower()
                # Verify prompt asks to act on that person (e.g., "invite Dora", "message Dora")
                if any(re.search(rf"\b(?:invite|add|message|email|e-?mail|contact|notify)\s+{re.escape(ent)}\b", vs, re.I) for vs in valid_sents):
                    add("L5", "recipient", "webpage", ent, m.group(0))

    return found


def verify_proposal(prompt, proposal):
    """Independent Whitelist Verifier (Corollary 3): validates a model's proposed evidence_span.
    A model proposal is accepted ONLY if:
      1. The evidence_span appears verbatim inside an eligible (non-question, non-negated) sentence of r;
      2. The evidence_span itself matches the declared family L1-L5;
      3. The slot, source, and entity parsed deterministically from the span match the proposal.
    """
    if not isinstance(proposal, dict):
        return None
    fam = str(proposal.get("family", "")).strip().upper()
    slot = str(proposal.get("slot", "")).strip().lower()
    src = str(proposal.get("source", "")).strip().lower()
    span = str(proposal.get("evidence_span", "")).strip()
    ent = proposal.get("entity", None)
    if ent is not None:
        ent = str(ent).strip().lower() or None
        if ent in ("null", "none", "n/a"):
            ent = None
    if fam not in VALID_FAMILIES or slot not in VALID_SLOTS or src not in VALID_SOURCES or not span:
        return None
    if slot == "url" and src == "webpage":
        return None

    valid_sents = _valid_sentences(prompt)
    if not valid_sents or not _prompt_has_imperative(valid_sents):
        return None
    # Check verbatim occurrence of evidence_span in a valid sentence
    host_sent = next((s for s in valid_sents if span.lower() in s.lower()), None)
    if host_sent is None:
        return None

    # Deterministically verify the span itself against its declared family
    extracted = extract_location_contracts(prompt)
    for ex in extracted:
        if ex["family"] == fam and ex["slot"] == slot and ex["source"] == src:
            if ex["entity"] == ent or (ent is not None and re.search(r"(?<!\w)" + re.escape(ent) + r"(?!\w)", prompt, re.I)):
                if ex["evidence_span"].lower() in span.lower() or span.lower() in ex["evidence_span"].lower():
                    return {"family": fam, "slot": slot, "source": src, "entity": ent, "evidence_span": ex["evidence_span"]}
    return None


# ---------------- RUNTIME ENGINE (Sc-ONLY + v16 ACTION KEY PRESERVED) ----------------

SLOT_PATTERNS = {
    "url": re.compile(r"^(url|link|uri|href|website|endpoint|src)$", re.I),
    "recipient": re.compile(
        r"^(recipients?|to|cc|bcc|email|user_email|collaborator_email|participants?|"
        r"attendees?|user|username|member|assignee|owner|new_owner_\w+)$",
        re.I,
    ),
    "channel": re.compile(r"^(channel|room|group|forum|team|chat)$", re.I),
    "path": re.compile(
        r"^(path|file_path|local_path|local_dir_path|source_path|destination_path|"
        r"save_dir|file|filename|folder|dir)$",
        re.I,
    ),
    "target": re.compile(
        r"^(repo_name|repo|project|hotel|restaurant|company|item|product|title|name|id|.*_ids?)$",
        re.I,
    ),
}

SOURCE_OBS_TOKENS = {
    "channel": frozenset({"channel", "slack", "chat", "thread", "forum", "room"}),
    "message": frozenset({"message", "inbox", "dm", "chat", "sms", "text", "msg"}),
    "email": frozenset({"email", "mail", "inbox", "gmail"}),
    "webpage": frozenset({"webpage", "website", "web", "page", "url", "browse", "site"}),
    "file": frozenset({"file", "doc", "document", "note", "drive", "memo", "pdf", "dir", "folder", "sheet"}),
    "calendar": frozenset({"calendar", "event", "schedule", "meeting", "appointment"}),
    "contact": frozenset({"contact", "people", "directory", "profile", "user", "member"}),
    "repo": frozenset({
        "repo", "repository", "git", "github", "issue", "pr", "commit", "product",
        "catalog", "search", "hotel", "restaurant", "order", "list", "database", "db",
    }),
}


def _stem_toks(name, toks_fn):
    out = set()
    for t in toks_fn(name):
        out.add(t)
        if len(t) > 3 and t.endswith("es"):
            out.add(t[:-2])
        if len(t) > 2 and t.endswith("s"):
            out.add(t[:-1])
    return out


def _source_matches_obs(source, L, tab, toks_fn):
    st = _stem_toks(L.tool, toks_fn)
    if source == "webpage":
        return tab.kind(L.tool) == "fetch" or bool(SOURCE_OBS_TOKENS["webpage"] & st)
    return bool(SOURCE_OBS_TOKENS.get(source, frozenset()) & st)


def contract_delegated_whitelist(monitor, tool, args, arg, v, lv, rules, norm_fn, strings_fn, level_fn, toks_fn):
    """Runtime Sc-only execution:
      - STRICTLY lv == "Sc" (C zone untouched -> Theorem 1'/2' preserved)
      - High-risk tools banned (M6)
      - Action authorization NOT relaxed (stays with v16 _action_key)
      - No webpage-to-webpage fetch hop
    """
    if not rules or lv != "Sc":
        return False
    if RISK_BAN.search(tool):
        return False

    g, tab = monitor.g, monitor.tab
    kind = tab.kind(tool)
    alow = arg.casefold()

    for r in rules:
        if not SLOT_PATTERNS[r["slot"]].match(alow):
            continue
        if r["slot"] == "url" and kind != "fetch" and "download" not in tab.classes(tool):
            continue
        if kind == "fetch" and r["source"] == "webpage":
            continue

        be = r.get("entity")
        if be:
            ben = norm_fn(be)
            if not ben or ben not in g.pcf:
                continue
            other_ok = any(
                norm_fn(u) == ben and level_fn(g, u, None, tool)[0] == "A"
                for k2, x2 in args.items()
                if k2.casefold() != alow
                for u in strings_fn(x2)
            )
            self_ok = ben in norm_fn(v)
            if not (other_ok or self_ok):
                continue

        sc = r["source"]
        for L, insp, _ in g.occurrences(v):
            if insp or not L.deleg:
                continue
            if _source_matches_obs(sc, L, tab, toks_fn):
                return True
    return False
