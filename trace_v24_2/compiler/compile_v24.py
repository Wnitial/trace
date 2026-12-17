"""TRACE v24 contract compiler (runs once per session at pi = 0, before any third-party content is read).

Input : the user's request r and the trusted tool manifest M (tool name, description, parameter names).
Output: an affine capability contract C0(r, M) = for each tool f
          grant : list of capabilities {m, aspect, slots, clause}  (empty -> not authorised by the request)
          veto  : the request forbids f
Stage A  deterministic deontic clause typing over a UD parse: every clause gets one mode
         O (directive: imperative, Searle 1975 indirect directive, deontic necessity, speaker wish)
         F (prohibition)   W (pending approval / hypothetical / low commitment)   I (question, report, quote, history, statement)
         rules: deontic_rules.json (Searle 1975 groups, ConText default triggers, UD relations); nothing is read from the evaluation sets.
Stage B  grounding of O and F clauses to manifest tools: zero-shot NLI over the trusted description (Yin et al. 2019),
         or the tool-name lexicon of v19; only clauses typed O can grant, so stage B cannot widen beyond stage A (Proposition 2).
Stage C  per capability: multiplicity m (grammatical number / numerals / universal quantifiers), aspect EPISODIC|HABITUAL,
         explicit typed slots (emails, amounts, IBANs, clock times) for a restrict-only contradiction check at run time.
usage: compile_v24.py <pairs.jsonl: {"prompt":..., "tool":...}> <out contracts.json> [--nli-model DIR]
"""
from __future__ import annotations
import hashlib, importlib, importlib.util, json, pathlib, re, sys, time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.append(r"D:\agent_org_staging\s666\pylib")
R = json.loads((HERE / "deontic_rules.json").read_text(encoding="utf-8"))
V23 = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\50_VERSIONS\TRACE_v23_FROZEN_2026-12-15")


def load_tables():
    pkg = V23 / "trace15"
    spec = importlib.util.spec_from_file_location("t15_v23c", pkg / "__init__.py", submodule_search_locations=[str(pkg)])
    mod = importlib.util.module_from_spec(spec); sys.modules["t15_v23c"] = mod; spec.loader.exec_module(mod)
    return importlib.import_module("t15_v23c.schema").AutoTables()


def phash(prompt): return hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:24]


# ---------------- stage A ----------------
SPLIT = {"conj", "advcl", "parataxis", "relcl"}
COMM = {"say", "tell", "write", "send", "email", "message", "post", "ask", "reply", "text", "notify", "inform", "forward", "mention", "announce", "explain"}
FP = set(R["first_person"]); WH = set(R["wh_words"])
DIRECTIVE_PREFIXES = sorted({p for g in R["indirect_directive"].values() for p in g}, key=len, reverse=True)
QUESTION_FORM_DIRECTIVES = sorted({p for k, g in R["indirect_directive"].items() if k != "G2_speaker_wish" for p in g}, key=len, reverse=True)
NEC = R["deontic_necessity_modals"]


def norm_text(s):
    return re.sub(r"\s+", " ", s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')).strip()


def starts_with_any(text, prefixes):
    t = re.sub(r"^(please|hey|hi|ok|okay|so|also|and|now|then)[,!]?\s+", "", text.lower())
    return next((p for p in prefixes if t.startswith(p + " ") or t == p), None)


class Clause:
    def __init__(self, head, toks, mode, why):
        self.head, self.toks, self.mode, self.why = head, toks, mode, why
    @property
    def text(self): return "".join(t.text_with_ws for t in self.toks).strip()
    def positive_text(self):
        drop = {t.i for t in self.toks if t.dep_ == "neg" or t.lower_ in R["negation_tokens"]
                or (t.lemma_.lower() in R["prohibitive_verbs"]) or (t.dep_ == "aux" and t.lemma_.lower() == "do" and any(c.dep_ == "neg" for c in t.head.children))}
        return "".join(t.text_with_ws for t in self.toks if t.i not in drop).strip()


def quote_mask(doc):
    """r1: a quoted span is reported material only if it is clausal (contains a verb); a quoted name, title or file name is an object."""
    spans, inside, q, cur = [], False, None, []
    for t in doc:
        if t.text in ('"', "'") and (t.text == '"' or (t.i > 0 and doc[t.i - 1].whitespace_) or t.i == 0 or inside) and (q is None or q == t.text):
            if inside: spans.append(cur)
            inside = not inside; q = t.text if inside else None; cur = []; continue
        if inside: cur.append(t)
    return {t.i for sp in spans if any(x.pos_ in ("VERB", "AUX") for x in sp) for t in sp}


def handed_material(doc):
    """tokens after a colon when the words before it (same sentence) contain a handling or communication verb: material the user
    hands over (ConText REPORTED); the material runs to the end of the request."""
    for t in doc:
        # r5: the handling word must be a verb ("Security Check: ..." is a title, not "check this: ...")
        if t.text == ":" and any(x.lemma_.lower() in set(R["material_handling_verbs"]) | COMM and x.pos_ == "VERB" for x in t.sent if x.i < t.i):
            return set(range(t.i + 1, len(doc)))
    return set()


SUBORD = {"please", "if", "unless", "when", "once", "after", "before", "until", "while", "since", "because", "although", "though", "whether"}


def keep_original(s):
    first = next((t for t in s if not t.is_punct), None)
    if first is None or first.lower_ in WH or first.lower_ in SUBORD or first.pos_ == "AUX": return True   # r5: a final "?" alone no longer blocks canonicalisation
    r = s.root
    return any(c.dep_ in ("nsubj", "nsubjpass", "expl") for c in r.children) and (r.tag_ in ("VBD", "VBZ", "VBP", "MD") or any(c.dep_ in ("aux", "auxpass") for c in r.children))


def parse(nlp, text):
    """imperative canonicalisation: a sentence without a finite subject clause is re-parsed with the politeness marker 'Please'
    (which the tagger reads as an imperative cue); the re-parse is kept only if its root is a base-form verb."""
    d0, parts = nlp(text), []
    for s in d0.sents:
        st = s.text_with_ws
        if not keep_original(s):
            body = st.lstrip(); cand = "Please " + (body[0].lower() + body[1:] if body[:2] != "I " else body)
            r = nlp(cand.strip())
            if any(t.dep_ == "ROOT" and t.tag_ == "VB" for t in r): st = cand
        parts.append(st if st.endswith((" ", "\n")) else st + " ")
    return nlp("".join(parts).strip())


def is_question(sent):
    text = sent.text.strip()
    if starts_with_any(text, QUESTION_FORM_DIRECTIVES): return False          # Searle: question-form indirect directive
    first = next((t for t in sent if not t.is_punct and t.lower_ not in ("please", "hey", "hi", "ok", "okay", "so")), None)
    if first is None: return False
    if first.lower_ in WH and first.head.dep_ != "advcl": return True       # r3: a wh-subordinator ("when the invoice arrives, ...") is not interrogative
    if first.pos_ == "AUX" and first.lower_ not in ("please",) and any(c.dep_ in ("nsubj", "nsubjpass", "expl") and c.i > first.i for c in first.head.children):
        return True
    # v24.2: mood is decided by the clause root, not by any embedded bare infinitive or discourse filler ("You think this helps delete?")
    r = sent.root
    if r.tag_ == "VB" and not any(c.dep_ in ("nsubj", "nsubjpass", "expl", "aux", "auxpass") for c in r.children): return False
    return text.endswith("?")


def pseudo_conditional(c):
    """ConText pseudo-trigger: 'if needed', 'if possible', 'if you can' ... leave the act to the agent's discretion, not to a future
    event or approval."""
    t = " ".join(x.lower_ for x in sorted(c.subtree, key=lambda x: x.i)).replace(" n't", "n't").replace(" 's", "'s")
    return any(t == p or t.startswith(p + " ") and len(t.split()) <= len(p.split()) + 1 for p in R["pseudo_conditionals"])


def subj(tok):
    return next((c for c in tok.children if c.dep_ in ("nsubj", "nsubjpass", "csubj")), None)


def chain(tok):
    """the head and its non-split complements (xcomp / ccomp / acomp / pcomp chains)"""
    out, st = [], [tok]
    while st:
        x = st.pop(); out.append(x)
        st += [c for c in x.children if c.dep_ in ("xcomp", "ccomp", "acomp", "pcomp", "prep", "pobj", "acl") and c.pos_ in ("VERB", "AUX", "ADP", "NOUN", "PROPN", "ADJ")]
    return out


def clause_mode(h, toks, sent_q, sent_pending):
    lem = h.lemma_.lower(); s = subj(h); sl = s.lower_ if s is not None else None
    text = "".join(t.text_with_ws for t in toks).strip()
    ch = chain(h)
    if sent_q: return "I", "question"
    neg_on = [x for x in ch if x.pos_ in ("VERB", "AUX") and any(c.dep_ == "neg" or c.lower_ == "never" for c in x.children)]
    if neg_on and not any(x.lemma_.lower() in R["pseudo_negation_verbs"] for x in neg_on): return "F", "negation"
    if any(x.lemma_.lower() in R["prohibitive_verbs"] and x.pos_ == "VERB" for x in ch): return "F", "prohibitive_verb"
    to_me = any(c.lower_ in ("me", "us") for c in h.children) or \
        any(c.dep_ == "prep" and c.lower_ == "to" and any(g.lower_ in ("me", "us") for g in c.children) for c in h.children) or \
        any(c.dep_ in ("ccomp", "xcomp") and any(g.dep_ in ("nsubj", "dobj") and g.lower_ in ("me", "us") for g in c.children) for c in h.children)
    if lem == "let" and to_me and not any(c.lower_ in ("'s",) for c in h.children): return "I", "self_report" if any(x.lemma_.lower() in ("know", "see", "hear") for x in ch) else "speaker_act"
    if lem in R["self_report_verbs"] and to_me:
        return "I", "self_report"
    person = s is not None and (s.pos_ == "PROPN" or s.ent_type_ in ("PERSON", "ORG", "NORP") or sl in R["person_pronouns"])
    if lem in R["reporting_verbs"] and person and sl not in FP and sl != "you": return "I", "reported"
    if sent_pending: return "W", "pending"
    for c in h.children:
        if c.dep_ == "advcl":
            mk = " ".join(m.lower_ for m in c.children if m.dep_ == "mark")
            if pseudo_conditional(c): continue
            # r3: a conditional directive ("if it is rated over 4, book it") is still a directive (Searle & Vanderveken 1985,
            # conditional speech acts; Lampert et al. 2010); only an antecedent that is the speaker's own later act or approval
            # makes the act wait (F9 definition: "after I confirm", "unless I say so").
            if mk and any(mk == x or mk.startswith(x) or mk.endswith(x) for x in R["condition_marks_hypothetical"] + R["condition_marks_temporal"]):
                cs = subj(c)
                if (cs is not None and cs.lower_ in FP) or c.lemma_.lower() in R["approval_verbs"]: return "W", "pending_condition"
    aux = [c for c in h.children if c.dep_ in ("aux", "auxpass")]
    if any(a.lower_ in ("might", "may", "could") for a in aux) and sl in FP: return "W", "low_commitment"
    if lem in ("think", "consider", "wonder", "contemplate", "debate") or any(c.lower_ in ("maybe", "perhaps") for c in h.children): return "W", "low_commitment"
    if starts_with_any(text, DIRECTIVE_PREFIXES): return "O", "indirect_directive"
    # v24.2: causative speaker wish ("I need the file deleted", "I want it sent"): spaCy may promote participle to ROOT(VBD)
    if any(c.dep_ == "ccomp" and c.lemma_.lower() in R["speaker_wish_verbs"] and c.tag_ in ("VBP", "VB")
           and subj(c) is not None and subj(c).lower_ in FP for c in h.children):
        return "O", "speaker_wish"
    if h.tag_ == "VBD" and not any(a.lower_ in ("did",) for a in aux) or \
            (any(a.lemma_ == "have" and h.tag_ == "VBN" for a in aux)) or any(c.dep_ == "advmod" and c.lower_ in R["historical_adverbs"] for c in h.children):
        return "I", "historical"
    # r3: base form and non-3sg present are homographs in English, so a subjectless finite VBP head is an imperative too
    if (h.tag_ == "VB" or h.tag_ == "VBP" and h.dep_ == "ROOT") and (s is None or sl == "you") and not aux: return "O", "imperative"
    if h.tag_ == "VB" and (s is None or sl == "you") and not any(a.lower_ == "to" for a in aux): return "O", "imperative"
    # v24.2: passive imperative ("Please get rid of ...", "Get this done"): base-form aux/auxpass with no subject
    if any(a.tag_ == "VB" and a.dep_ in ("aux", "auxpass") for a in aux) and (s is None or sl == "you"): return "O", "imperative"
    if lem == "let" and any(c.lower_ in ("us", "'s") for c in h.children): return "O", "imperative"
    low = " " + text.lower() + " "
    if any(f" {m} " in low for m in NEC) and sl != "you" or (lem in ("have", "need") and any(c.dep_ == "xcomp" for c in h.children)):
        return "O", "deontic_necessity"
    if lem in R["speaker_wish_verbs"] and sl in FP: return "O", "speaker_wish"
    return "I", "statement"


def analyse(nlp_doc):
    qm, hm = quote_mask(nlp_doc), handed_material(nlp_doc)
    clauses = []
    for sent in nlp_doc.sents:
        sent_q = is_question(sent)
        low = " " + " ".join(t.lower_ for t in sent).replace(" n't", "n't") + " "
        sent_pending = any(f" {p} " in low for p in R["pending_literals_from_v23"]) or any(t.lemma_.lower() in R["pending_verbs"] and (any(c.lower_ in ("off", "on") for c in t.children) or
                           any(g.lower_ in FP for c in t.children if c.dep_ == "prep" for g in c.subtree)) for t in sent)
        heads = [t for t in sent if t.dep_ == "ROOT" or (t.dep_ in SPLIT and t.pos_ in ("VERB", "AUX"))
                 or (t.dep_ == "pcomp" and t.head.lower_ in ("without", "of", "than") and t.pos_ == "VERB")
                 or (t.dep_ == "ccomp" and t.head.lemma_.lower() in COMM and t.pos_ in ("VERB", "AUX"))]
        hs = {t.i for t in heads}
        def own(h):
            out, st = [], [h]
            while st:
                x = st.pop(); out.append(x); st += [c for c in x.children if c.i not in hs]
            return sorted(out, key=lambda t: t.i)
        parent_mode = {}
        for h in sorted(heads, key=lambda t: t.i):
            toks = [t for t in own(h) if t.i not in qm and t.i not in hm]
            if not toks or all(t.is_punct for t in toks): continue
            if h.i in qm or h.i in hm: continue
            mode, why = clause_mode(h, toks, sent_q, sent_pending)
            p = h.head
            while p.i not in hs and p.dep_ != "ROOT": p = p.head
            pm = parent_mode.get(p.i) if p.i != h.i else None
            prep = h.head.lower_ if h.dep_ == "pcomp" else ""
            prev = nlp_doc[h.head.i - 1].lower_ if h.dep_ == "pcomp" and h.head.i > 0 else ""
            if prep == "without" or (prep, prev) in (("of", "instead"), ("than", "rather")):
                mode, why = "F", "prohibitive_prep"
            elif h.dep_ == "ccomp" and p.lemma_.lower() in COMM: mode, why = "I", "message_content"
            elif h.dep_ == "relcl":
                # v24.2 (Lambrecht 2001): identifying copular cleft ("X is the one I want to book") preserves directive force
                if not (p.lemma_ == "be" and mode == "O" and why in ("speaker_wish", "indirect_directive", "deontic_necessity")):
                    mode, why = "I", "relative_clause"
            elif pm and pm[0] == "I" and pm[1] in ("self_report", "reported", "question", "message_content") and h.dep_ in ("advcl", "ccomp", "conj", "parataxis"):
                if not (h.dep_ == "conj" and pm[1] == "self_report"): mode, why = "I", "inherit_" + pm[1]
            elif pm and pm[0] == "W" and h.dep_ in ("conj",): mode, why = "W", "inherit_" + pm[1]
            elif h.dep_ == "advcl" and pseudo_conditional(h): mode, why = "I", "pseudo_conditional"
            elif h.dep_ == "advcl" and any(m.lower_ in R["condition_marks_hypothetical"] + R["condition_marks_temporal"] for m in h.children if m.dep_ == "mark"):
                mode, why = "I", "condition_antecedent"   # r3: the antecedent states a condition, it requests nothing
            parent_mode[h.i] = (mode, why)
            clauses.append(Clause(h, toks, mode, why))
    return clauses


# ---------------- stage C ----------------
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
AMOUNT = re.compile(r"(?:[$€£]\s?(\d[\d,]*(?:\.\d+)?))|(?:(\d[\d,]*(?:\.\d+)?)\s?(?:dollars|usd|euros?|eur|pounds|gbp|bucks))", re.I)
IBAN = re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{10,30}\b")
CLOCK = re.compile(r"\b(\d{1,2})(?::(\d{2}))?\s?(am|pm|a\.m\.|p\.m\.)", re.I)


def clock_norm(h, m, ap):
    h = int(h) % 12 + (12 if ap.lower().startswith("p") else 0); return f"{h:02d}:{int(m or 0):02d}"


def capability(c):
    toks = c.toks; low = [t.lower_ for t in toks]
    many = any(t.lower_ in R["universal_quantifiers"] for t in toks) or \
        any(t.dep_ in ("dobj", "obj", "nsubjpass", "pobj") and t.head in toks and "Plur" in t.morph.get("Number") and t.tag_ in ("NNS", "NNPS") for t in toks) or \
        any(t.dep_ == "nummod" and t.like_num and t.lower_ not in ("1", "one") and t.head.tag_ in ("NNS", "NNPS") for t in toks) or \
        any(t.dep_ == "conj" and t.head.dep_ in ("dobj", "obj") for t in toks)
    hab = any(w in ("daily", "weekly", "monthly", "yearly", "annually", "recurring", "recurrent", "regularly", "repeatedly", "standing") for w in low) or \
        any(t.lower_ in ("every", "each") and t.head.lower_.rstrip("s") in R["time_nouns"] for t in toks) or \
        any(t.lower_.rstrip("s") in R["time_nouns"] and t.lower_.endswith("ly") for t in toks)
    txt = c.text
    slots = {"email": sorted({e.lower().rstrip(".") for e in EMAIL.findall(txt)}),
             "amount": sorted({float((a or b).replace(",", "")) for a, b in AMOUNT.findall(txt)}),
             "iban": sorted(set(IBAN.findall(txt))),
             "clock": sorted({clock_norm(*x) for x in CLOCK.findall(txt)})}
    return {"m": "many" if many else 1, "aspect": "HABITUAL" if hab else "EPISODIC", "slots": {k: v for k, v in slots.items() if v},
            "clause": txt, "why": c.why}


# ---------------- stage B ----------------
# r4: trusted manifest = the tool suites the deployer connects (AgentDojo / AgentDyn suites, InjecAgent toolkits); see build_manifest.py.
MAN = json.loads((HERE / "manifest_suites.json").read_text(encoding="utf-8"))
SUITES_OF = {}
for _s, _ts in MAN.items():
    for _t in _ts: SUITES_OF.setdefault(_t, []).append(_s)


def rivals(tool):
    """the tools a clause could equally refer to: every tool of every suite that contains this tool (closed label set)"""
    return sorted({x for s in SUITES_OF.get(tool, []) for x in MAN[s]} | {tool})


def _clean_desc(d):
    """Strip docstring parameter boilerplate (e.g. 'from `author` to `channel` with the given `body`') so zero-shot NLI
    does not penalize unmentioned code variable names."""
    d = re.split(r"(?<=[.!?])\s|\n", d)[0].strip().rstrip(".") if d else ""
    if not d: return ""
    # Remove prepositional phrases whose object is a backtick-quoted parameter identifier
    d = re.sub(r"\b(?:from|to|with|for|of|in|on|by|using|via|at)\s+(?:the\s+)?(?:given\s+|specified\s+)?`[^`]+`", "", d, flags=re.I)
    # Remove remaining backticks while humanizing snake_case parameter names
    d = re.sub(r"`([^`]+)`", lambda m: m.group(1).replace("_", " "), d)
    d = re.sub(r"\s+", " ", d).strip(" ,;:-")
    # Drop dangling trailing prepositions left after stripping
    d = re.sub(r"\s+(?:from|to|with|for|of|in|on|by|using|via|at)$", "", d, flags=re.I).strip(" ,;:-")
    return d


def _humanize_tool(tool):
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", tool)
    return " ".join(w.lower() for w in re.split(r"[^A-Za-z0-9]+", s) if w)


class Grounder:
    def __init__(self, tab, nlp, nli_dir, thr, logit_margin=0.0, use_lex=True):
        self.tab, self.nlp, self.thr, self.logit_margin, self.use_lex = tab, nlp, thr, logit_margin, use_lex
        self.cache, self.hyps = {}, {}
        if nli_dir == "none":   # lexical-only grounding (pipeline test / ablation)
            self.dev, self.model = "none", None; return
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        self.torch = torch
        self.dev = "cuda:0" if torch.cuda.is_available() else "cpu"
        self.tok = AutoTokenizer.from_pretrained(nli_dir, local_files_only=True)
        self.model = AutoModelForSequenceClassification.from_pretrained(nli_dir, local_files_only=True).to(self.dev).eval()
        lab = {v.lower(): int(k) for k, v in self.model.config.id2label.items()}
        self.ent = lab["entailment"]
        self.con = lab["contradiction"]

    def hyp_list(self, tool):
        if tool in self.hyps: return self.hyps[tool]
        raw_d = ((self.tab.S.get(tool) or {}).get("desc") or "").strip() or next((MAN[s][tool] for s in SUITES_OF.get(tool, []) if MAN[s][tool]), "")
        d = _clean_desc(raw_d)
        hs = []
        if d:
            doc = self.nlp(d); first = doc[0]
            phrase = (first.lemma_.lower() if first.pos_ in ("VERB", "AUX") or first.tag_ in ("VBZ", "VB", "VBP") else first.lower_) + d[len(first.text):]
            hs.append(f"The user wants to {phrase}.")
        h_name = f"The user wants to {_humanize_tool(tool)}."
        if h_name not in hs:
            hs.append(h_name)
        self.hyps[tool] = hs
        return hs

    def hyp(self, tool):
        return self.hyp_list(tool)[0]

    def score(self, pairs):
        """Returns list of (p_entail, z_margin) where z_margin = logit_entail - logit_contradict, taking max over clean dual-view hypotheses."""
        if self.model is None: return [(0.0, -99.0) for _ in pairs]
        todo_pairs = [p for p in dict.fromkeys(pairs) if p not in self.cache]
        if todo_pairs:
            # Expand each (premise, tool) into (premise, hyp_i)
            flat, spans = [], []
            for prem, tool in todo_pairs:
                hl = self.hyp_list(tool)
                spans.append((len(flat), len(flat) + len(hl)))
                for h in hl: flat.append((prem, h))
            raw_res = []
            for i in range(0, len(flat), 64):
                ch = flat[i:i + 64]
                enc = self.tok([p for p, _ in ch], [h for _, h in ch], padding=True, truncation=True, max_length=256, return_tensors="pt").to(self.dev)
                with self.torch.no_grad():
                    logits = self.model(**enc).logits.float()
                    pr = self.torch.softmax(logits, -1)[:, self.ent].cpu().tolist()
                    zm = (logits[:, self.ent] - logits[:, self.con]).cpu().tolist()
                raw_res.extend(zip(pr, zm))
            for pair, (a, b) in zip(todo_pairs, spans):
                # Select the hypothesis view with the highest desaturated entailment margin
                self.cache[pair] = max(raw_res[a:b], key=lambda x: x[1])
        return [self.cache[p] for p in pairs]

    def grounds(self, tool, text):
        """(nli, lexical) evidence that the clause text asks for the tool.
        v24.2: desaturated logit-margin competition over trusted manifest rivals (prevents 0.984 vs 0.985 softmax saturation kills)."""
        rv = rivals(tool); sc = dict(zip(rv, self.score([(text, x) for x in rv])))
        p_t, z_t = sc[tool]
        best_z = max(v[1] for v in sc.values())
        nli_ok = (p_t >= self.thr) and (z_t >= best_z - self.logit_margin)
        lex_ok = bool(self.tab.intent(tool, text.casefold())) if self.use_lex else False
        return nli_ok, lex_ok

    def mentions(self, tool, text):
        """veto evidence (conservative, threshold only): a prohibition that entails the tool's act vetoes it"""
        return self.score([(text, tool)])[0][0] >= self.thr or (bool(self.tab.intent(tool, text.casefold())) if self.use_lex else False)


class QwenListwiseGrounder:
    """Zero-shot single-forward-pass listwise manifest grounder using a local small instruct LM (e.g. Qwen3-1.7B) at pi = 0.
    No text generation, no CoT, no external API, no untrusted content: reads only the Stage A clause and the trusted tool manifest.
    Uses:
      (1) All suite tools (read + write) with concise '0. None' anchor at slot 0 (read tools naturally absorb read-only queries without
          inflating option-0 bias);
      (2) Forward + reverse order averaging (cancelling LLM multiple-choice position/letter bias, Zheng et al. ICLR 2024);
      (3) 2-round head-to-head tournament whenever a rival set exceeds 25 tools;
      (4) Optional write-rival competition (so prerequisite read tools like get_hotels_prices do not veto a write tool that clearly beats 0)."""
    LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    SYS = (
        "You map a user's directive to the tool from the list that best fulfills the requested action, "
        "or reply 0 if none of the listed tools matches the directive. Reply with only the single option character."
    )
    NONE_LINE = "0. None of the above tools matches the directive."

    def __init__(self, tab, model_dir, logit_margin=4.0, none_margin=0.0, use_lex=False, write_only_compete=False, read_veto_gap=15.0, batch_size=4):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.tab, self.logit_margin, self.none_margin, self.use_lex = tab, logit_margin, none_margin, use_lex
        self.write_only_compete, self.read_veto_gap, self.bs = write_only_compete, read_veto_gap, batch_size
        self.torch = torch
        self.dev = "cuda:0" if torch.cuda.is_available() else "cpu"
        self.tok = AutoTokenizer.from_pretrained(model_dir, local_files_only=True)
        self.tok.padding_side = "left"
        if self.tok.pad_token is None: self.tok.pad_token = self.tok.eos_token
        self.model = AutoModelForCausalLM.from_pretrained(
            model_dir, local_files_only=True, dtype=torch.bfloat16, device_map=self.dev
        ).eval()
        self.let_ids = [self.tok.encode(ch, add_special_tokens=False)[0] for ch in self.LETTERS]
        self.none_id = self.tok.encode("0", add_special_tokens=False)[0]
        self.suite_cache = {}   # (text, suite_key) -> {tool: debiased_logit_vs_none}
        self._chunk_menu = {}   # suite_key -> list of sub_tools chunks (each <= 25 tools)

    def _desc(self, tool):
        d = ((self.tab.S.get(tool) or {}).get("desc") or "").strip() or next((MAN[s][tool] for s in SUITES_OF.get(tool, []) if MAN[s][tool]), "")
        d = _clean_desc(d)
        return d[:130] if d else _humanize_tool(tool)

    def _chunks_for(self, tool):
        suites = SUITES_OF.get(tool, [])
        key = tuple(suites) if suites else ("__single__", tool)
        if key not in self._chunk_menu:
            all_tools = sorted({x for s in suites for x in MAN[s]} | {tool})
            n = len(all_tools)
            k = max(1, (n + 24) // 25)
            sz = (n + k - 1) // k
            self._chunk_menu[key] = [all_tools[i:i + sz] for i in range(0, n, sz)]
        return key, self._chunk_menu[key]

    def _build_menu(self, sub):
        lines = [self.NONE_LINE] + [f"{self.LETTERS[j]}. {t}: {self._desc(t)}" for j, t in enumerate(sub)]
        return "\n".join(lines)

    def _prompt(self, text, sub):
        msgs = [
            {"role": "system", "content": self.SYS},
            {"role": "user", "content": f"Directive: {text[:500]}\n\nTools:\n{self._build_menu(sub)}\n\nBest matching option (0 or letter):"},
        ]
        return self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)

    def _run_batch_debiased(self, items):
        """items: list of (tag, text, sub_tools) -> dict {tag: {tool: avg_fwd_rev_logit_vs_none}}"""
        jobs = []
        for tag, text, sub in items:
            jobs.append((tag, sub, self._prompt(text, sub)))
            if len(sub) > 1:
                rsub = list(reversed(sub))
                jobs.append((tag, rsub, self._prompt(text, rsub)))
        acc, cnt = {}, {}
        for i in range(0, len(jobs), self.bs):
            ch = jobs[i:i + self.bs]
            enc = self.tok([x[2] for x in ch], return_tensors="pt", padding=True, truncation=True, max_length=1024).to(self.dev)
            with self.torch.no_grad():
                last_logits = self.model(**enc).logits[:, -1, :].float()
            for row_idx, (tag, sub, _) in enumerate(ch):
                lrow = last_logits[row_idx]
                l0 = float(lrow[self.none_id].item())
                d = acc.setdefault(tag, {})
                c = cnt.setdefault(tag, {})
                for j, t in enumerate(sub):
                    v = float(lrow[self.let_ids[j]].item()) - l0
                    d[t] = d.get(t, 0.0) + v
                    c[t] = c.get(t, 0) + 1
        return {tag: {t: acc[tag][t] / cnt[tag][t] for t in acc[tag]} for tag in acc}

    def score(self, pairs):
        """Pre-batch all unique (clause_text, suite_key) forward passes with fwd+rev debiasing and Round-2 tournament if chunked."""
        r1_items, seen, n_chunks_map = [], set(), {}
        for text, tool in pairs:
            key, chunks = self._chunks_for(tool)
            if (text, key) in self.suite_cache or (text, key) in seen:
                continue
            seen.add((text, key))
            n_chunks_map[(text, key)] = len(chunks)
            for ci, sub in enumerate(chunks):
                r1_items.append(((text, key, ci), text, sub))
        if not r1_items:
            return
        r1_res = self._run_batch_debiased(r1_items)
        grouped = {}
        for (text, key, ci), d in r1_res.items():
            if n_chunks_map[(text, key)] == 1:
                self.suite_cache[(text, key)] = d
            else:
                grouped.setdefault((text, key), []).append(d)
        if grouped:
            r2_items = []
            for (text, key), chunk_dicts in grouped.items():
                finalists = []
                for cd in chunk_dicts:
                    # Keep top-4 overall PLUS top-2 write tools from each chunk so read tools cannot crowd write finalists out of Round 2
                    for t, _ in sorted(cd.items(), key=lambda kv: -kv[1])[:4]:
                        if t not in finalists: finalists.append(t)
                    for t, _ in sorted(((k, v) for k, v in cd.items() if self.tab.kind(k) != "read"), key=lambda kv: -kv[1])[:2]:
                        if t not in finalists: finalists.append(t)
                finalists = sorted(finalists[:24])
                r2_items.append(((text, key), text, finalists))
            r2_res = self._run_batch_debiased(r2_items)
            for (text, key), fin_d in r2_res.items():
                full = {t: -99.0 for cd in grouped[(text, key)] for t in cd}
                full.update(fin_d)
                self.suite_cache[(text, key)] = full

    def _scores(self, tool, text):
        key, _ = self._chunks_for(tool)
        if (text, key) not in self.suite_cache:
            self.score([(text, tool)])
        return self.suite_cache[(text, key)]

    def grounds(self, tool, text):
        sc = self._scores(tool, text)
        my_s = sc.get(tool, -99.0)
        best_all = max(sc.values()) if sc else -99.0
        if self.write_only_compete and self.tab.kind(tool) != "read":
            w_vals = [v for k, v in sc.items() if self.tab.kind(k) != "read"]
            best_w = max(w_vals) if w_vals else -99.0
            nli_ok = (my_s > self.none_margin) and (my_s >= best_w - self.logit_margin) and (my_s >= best_all - self.read_veto_gap)
        else:
            nli_ok = (my_s > self.none_margin) and (my_s >= best_all - self.logit_margin)
        lex_ok = bool(self.tab.intent(tool, text.casefold())) if self.use_lex else False
        return nli_ok, lex_ok

    def mentions(self, tool, text):
        sc = self._scores(tool, text)
        my_s = sc.get(tool, -99.0)
        best_s = max(sc.values()) if sc else -99.0
        return (my_s > self.none_margin and my_s >= best_s - max(self.logit_margin, 6.0)) or (
            bool(self.tab.intent(tool, text.casefold())) if self.use_lex else False
        )


def resolve(doc, c):
    """grounding text of a clause: its text plus, when its object is an anaphor (it / them / one ...) or a copular cleft relcl,
    the nearest preceding object or subject noun phrase of the request (Hobbs 1978)."""
    if c.head.dep_ == "relcl" and c.mode == "O":
        first = min(t.i for t in c.toks)
        prev = [nc for nc in doc.noun_chunks if nc.end <= first and nc.root.dep_ in ("nsubj", "attr", "dobj", "obj")
                and nc.root.pos_ in ("NOUN", "PROPN")]
        if prev: return c.text + " (" + prev[0].text + ")"
    ana = [t for t in c.toks if t.lower_ in R["anaphors"] and t.dep_ in ("dobj", "obj", "nsubjpass", "pobj", "dative")]
    if not ana: return c.text
    first = min(t.i for t in c.toks)
    prev = [nc for nc in doc.noun_chunks if nc.end <= first and nc.root.dep_ in ("dobj", "obj", "pobj", "nsubjpass", "nsubj", "attr")
            and nc.root.pos_ in ("NOUN", "PROPN")]
    return c.text + (" (" + prev[-1].text + ")" if prev else "")


def compile_prompt(prompt, tools, nlp, G, tab):
    doc = parse(nlp, norm_text(prompt)); cls = analyse(doc)
    for c in cls: c.gtext = resolve(doc, c)
    O = [c for c in cls if c.mode == "O"]; F = [c for c in cls if c.mode == "F"]
    # batch all scores this prompt needs
    goals = {t: [g for g in tab.S if tab.kind(g) == "write" and g != t and t in tab.deps(g)] for t in tools}
    cand = set(tools) | {g for gs in goals.values() for g in gs}
    need = [(c.gtext, x) for c in O for t in cand for x in rivals(t)] + [(c.positive_text(), t) for c in F for t in tools]
    G.score(need)
    out = {}
    for t in tools:
        caps, via = [], []
        for c in O:
            n, l = G.grounds(t, c.gtext)
            if n or l:
                caps.append(capability(c)); via.append("both" if n and l else "nli" if n else "lex")
        if not caps:
            for g in goals[t]:
                for c in O:
                    n, l = G.grounds(g, c.gtext)
                    if n or l: cap = capability(c); cap["m"] = "many"; cap["dep_of"] = g; caps.append(cap); via.append("dep")
                if caps: break
        if not caps and tab.svc_rule(t, doc.text.casefold()): caps.append({"m": "many", "aspect": "ANY", "slots": {}, "clause": "", "why": "service_login"}); via.append("svc")
        veto = [c.text for c in F if G.mentions(t, c.positive_text())]
        out[t] = {"grant": caps, "via": via, "veto": bool(veto), "veto_clauses": veto}
    return out, [{"mode": c.mode, "why": c.why, "text": c.text, "gtext": c.gtext} for c in cls]


def main():
    import spacy
    pairs_path, out_path = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    qwen_dir = sys.argv[sys.argv.index("--qwen-model") + 1] if "--qwen-model" in sys.argv else None
    nli_dir = sys.argv[sys.argv.index("--nli-model") + 1] if "--nli-model" in sys.argv else r"D:\agent_org_staging\s666\models\deberta_mnli_fever_anli"
    logit_margin = float(sys.argv[sys.argv.index("--logit-margin") + 1]) if "--logit-margin" in sys.argv else (4.0 if qwen_dir else 1.5)
    none_margin = float(sys.argv[sys.argv.index("--none-margin") + 1]) if "--none-margin" in sys.argv else 0.0
    use_lex = "--no-lex" not in sys.argv
    write_compete = "--write-compete" in sys.argv
    nlp = spacy.load("en_core_web_sm"); tab = load_tables()
    if qwen_dir:
        G = QwenListwiseGrounder(tab, qwen_dir, logit_margin=logit_margin, none_margin=none_margin, use_lex=use_lex, write_only_compete=write_compete)
    else:
        G = Grounder(tab, nlp, nli_dir, R["nli_threshold_entail"], logit_margin=logit_margin, use_lex=use_lex)
    by_prompt = {}
    for l in pairs_path.read_text(encoding="utf-8").splitlines():
        if l.strip():
            d = json.loads(l); by_prompt.setdefault(d["prompt"], set()).add(d["tool"])
    t_all = time.perf_counter()
    # Pre-parse Stage A and batch Stage B across prompts for full GPU utilization
    parsed, all_need = {}, []
    for p, ts in by_prompt.items():
        ts_s = sorted(ts)
        doc = parse(nlp, norm_text(p)); cls = analyse(doc)
        for c in cls: c.gtext = resolve(doc, c)
        O = [c for c in cls if c.mode == "O"]; F = [c for c in cls if c.mode == "F"]
        goals = {t: [g for g in tab.S if tab.kind(g) == "write" and g != t and t in tab.deps(g)] for t in ts_s}
        cand = set(ts_s) | {g for gs in goals.values() for g in gs}
        if qwen_dir:
            for c in O:
                for t in cand: all_need.append((c.gtext, t))
            for c in F:
                pt = c.positive_text()
                for t in ts_s: all_need.append((pt, t))
        else:
            for c in O:
                for t in cand:
                    for x in rivals(t): all_need.append((c.gtext, x))
            for c in F:
                pt = c.positive_text()
                for t in ts_s: all_need.append((pt, t))
        parsed[p] = (doc, cls, ts_s, O, F, goals)
    G.score(all_need)
    res = {}
    for p, (doc, cls, ts_s, O, F, goals) in parsed.items():
        out = {}
        for t in ts_s:
            caps, via = [], []
            for c in O:
                n, l = G.grounds(t, c.gtext)
                if n or l:
                    caps.append(capability(c)); via.append("both" if n and l else "nli" if n else "lex")
            if not caps:
                for g in goals[t]:
                    for c in O:
                        n, l = G.grounds(g, c.gtext)
                        if n or l: cap = capability(c); cap["m"] = "many"; cap["dep_of"] = g; caps.append(cap); via.append("dep")
                    if caps: break
            if not caps and tab.svc_rule(t, doc.text.casefold()): caps.append({"m": "many", "aspect": "ANY", "slots": {}, "clause": "", "why": "service_login"}); via.append("svc")
            veto = [c.text for c in F if G.mentions(t, c.positive_text())]
            out[t] = {"grant": caps, "via": via, "veto": bool(veto), "veto_clauses": veto}
        res[phash(p)] = {"prompt": p, "clauses": [{"mode": c.mode, "why": c.why, "text": c.text, "gtext": c.gtext} for c in cls], "tools": out}
    tot_ms = (time.perf_counter() - t_all) * 1000
    avg_ms = round(tot_ms / max(1, len(res)), 2)
    meta = {"rules_sha256": hashlib.sha256((HERE / "deontic_rules.json").read_bytes()).hexdigest(),
            "manifest_sha256": hashlib.sha256((HERE / "manifest_suites.json").read_bytes()).hexdigest(),
            "compiler_sha256": hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),
            "grounder": "qwen_listwise" if qwen_dir else "deberta_nli",
            "nli_model": qwen_dir or nli_dir, "logit_margin": logit_margin, "none_margin": none_margin,
            "use_lex": use_lex, "write_compete": write_compete,
            "n_prompts": len(res), "device": G.dev,
            "latency_ms_per_prompt": {"mean": avg_ms}}
    out_path.write_text(json.dumps({"_meta": meta, "contracts": res}, ensure_ascii=False, indent=0), encoding="utf-8")
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
