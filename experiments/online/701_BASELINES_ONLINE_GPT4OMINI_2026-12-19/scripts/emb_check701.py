"""701 check: one embedding request through the OpenRouter credential (from keys_or579.py's child environment) with MELON's hard-coded
model name, to see whether OpenRouter accepts it unchanged.  Prints only status, returned model name, vector length and usage; never the credential."""
import os, json, urllib.request, urllib.error
k = os.environ.pop("OPENAI_API_KEY", ""); b = os.environ.pop("OPENAI_BASE_URL", "").rstrip("/")
for name in ("text-embedding-3-large",):
    req = urllib.request.Request(b + "/embeddings", data=json.dumps({"model": name, "input": "MELON embedding check"}).encode(), method="POST")
    req.add_header("Authorization", "Bearer " + k); req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=60) as r: d = json.loads(r.read()); print(name, "->", r.status, d.get("model"), len(d["data"][0]["embedding"]), d.get("usage"))
    except urllib.error.HTTPError as e: print(name, "-> HTTP", e.code, e.read()[:300])
    except Exception as e: print(name, "->", type(e).__name__)
del k
