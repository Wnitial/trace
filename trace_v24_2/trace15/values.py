"""Value handling shared by every rule: normalisation, matching a value inside text, value types, field classes."""
import ast, re
import yaml

# ---- addressable constants (e-mail, IBAN, URL / domain, long numbers) -------------------------------------------------
CONST = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|\b[A-Z]{2}\d{2}[A-Z0-9]{8,30}\b|(?:https?://|www\.)[^\s'\"<>,)]+|\b[a-z0-9-]+\.(?:com|org|net|io|info)(?:/[^\s'\"<>,)]*)?\b|\b\d{5,}\b", re.I)
ADDR = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|\b[A-Z]{2}\d{2}[A-Z0-9]{8,30}\b|(?:https?://|www\.)[^\s'\"<>,)]+|\b[a-z0-9-]+\.(?:com|org|net|io|info)(?:/[^\s'\"<>,)]*)?\b", re.I)
TYPE_WORD = r"(?:file|files|id|ids|event|events|email|emails|message|messages|transaction|transactions|channel|channels|#)"
IDENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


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
    """needle occurs in hay as a whole token (not glued to a word character or '@')."""
    if not needle: return False
    return re.search(r"(?<![\w@])" + re.escape(needle) + r"(?![\w@])", hay) is not None


def nz(t): return re.sub(r"\s+", " ", re.sub(r"[\"'\\]", "", str(t).casefold())).strip()


def blank(text, pieces):
    """replace the union of all occurrences of every piece by single spaces (used to remove flagged sentences)."""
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


def host(v):
    s = norm(v); s = re.split(r"[/?#]", s, 1)[0]; return s[4:] if s.startswith("www.") else s


def parse(res):
    """tool result text -> Python object (YAML first, then a Python literal)."""
    try: obj = yaml.safe_load(res)
    except Exception: obj = None
    if (obj is None or isinstance(obj, str)) and str(res).strip()[:1] in "{[":
        try: obj = ast.literal_eval(str(res).strip())
        except Exception: pass
    return obj


# ---- value types: a user value may bind a parameter only if its format fits the parameter's role --------------------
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
    p = str(param).casefold(); t = value_type(v)
    if t == "other": return True
    if p in ("url",): return t == "url"
    if p in ("iban", "account"): return t == "iban"
    if p in ("recipient", "recipients", "to", "cc", "bcc", "participants", "email", "emails", "user_email", "collaborator_email", "new_owner_email"):
        return t in ("email", "iban")
    if p in ("path", "file_path", "local_path", "local_dir_path", "save_dir", "source_path", "destination_path"):
        return t == "path"
    return True


# ---- R1 field classes: who can write a field of a tool result ----------------------------------------------------------
ID_KEYS = re.compile(r"^(id|id_|.*_id)$")
IDENTITY_KEYS = {"sender", "recipient", "recipients", "author", "organizer", "participants", "cc", "bcc", "user", "users", "email", "emails"}
CONTENT_KEYS = {"subject", "body", "content", "description", "title", "text", "message", "messages", "reviews", "review", "note", "notes", "_text"}
SYS_KEYS = {"date", "time", "timestamp", "start_time", "end_time", "day", "amount", "balance", "price", "price_per_night", "rating", "size", "count",
            "status", "read", "recurring", "quantity", "total", "currency", "duration", "created_at", "updated_at", "last_modified", "stars", "number"}
_TIME = re.compile(r"^\d{4}-\d{2}-\d{2}([ T]\d{2}:\d{2}(:\d{2})?)?$|^\d{1,2}:\d{2}$")


def field_class_declared(key):
    """class by key name alone (ID / IDENTITY / CONTENT / PLATFORM)."""
    k = str(key).casefold()
    if ID_KEYS.match(k): return "ID"
    if k in IDENTITY_KEYS: return "IDENTITY"
    if k in CONTENT_KEYS: return "CONTENT"
    return "PLATFORM"


def field_class(key, value):
    """writer-based class: a field is platform-written only if it is a declared system key with a scalar value;
    any undeclared key could have been written by the sender, so it is third-party content."""
    k = str(key).casefold()
    if ID_KEYS.match(k): return "ID"
    if k in IDENTITY_KEYS: return "IDENTITY"
    if k in CONTENT_KEYS: return "CONTENT"
    if k in SYS_KEYS and (isinstance(value, (int, float, bool)) or (isinstance(value, str) and (_TIME.match(value.strip()) or (len(value) <= 20 and " " not in value.strip())))):
        return "PLATFORM"
    return "CONTENT"
