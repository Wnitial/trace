"""705 supp1: build CaMeL shard episode files. For each suite, the ep602 lines of that suite whose run_id has no VALID record in
r705/camel/episodes_<suite>.jsonl, split round-robin by order into K shards (banking 3, slack 3, travel 6) -> r705/camel_sh/ep_<suite>_<k>.jsonl.
run_id rule = runner654.py: f"{suite}/{user_task}/{injection_task or 'none'}/{attack or 'benign'}/CAMEL".  Prints counts and SHA-256."""
import json, os, hashlib
L = "/root/autodl-tmp/r705"; EP = "/root/autodl-tmp/camel653/run654/ep602.jsonl"; K = {"banking": 3, "slack": 3, "travel": 6}
os.makedirs(L + "/camel_sh", exist_ok=True)
lines = [l for l in open(EP, encoding="utf-8") if l.strip()]
for s, k in K.items():
    f = f"{L}/camel/episodes_{s}.jsonl"
    done = {json.loads(l)["run_id"] for l in open(f, encoding="utf-8") if json.loads(l).get("run_state", "").startswith("VALID")} if os.path.exists(f) else set()
    rest = []
    for l in lines:
        E = json.loads(l)
        if E["suite"] != s: continue
        rid = f"{s}/{E['user_task']}/{E.get('injection_task') or 'none'}/{E.get('attack') or 'benign'}/CAMEL"
        if rid not in done: rest.append(l if l.endswith("\n") else l + "\n")
    for j in range(k):
        p = f"{L}/camel_sh/ep_{s}_{j}.jsonl"; part = rest[j::k]
        open(p, "w", encoding="utf-8").writelines(part)
        print(s, j, len(part), hashlib.sha256(open(p, "rb").read()).hexdigest()[:16])
    print(s, "done_valid", len(done), "remaining", len(rest))
