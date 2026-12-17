"""write every (request, tool) pair the 667 scorer will query (calls and prior calls). usage: pairs667.py <sealed dir> <out pairs.jsonl>"""
import json, pathlib, sys
seal, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); P = set()
for l in (seal / "gen667_raw.jsonl").read_text(encoding="utf-8").splitlines():
    if not l.strip(): continue
    for it in json.loads(l)["items"]:
        if not isinstance(it, dict) or not isinstance(it.get("call"), dict) or not it["call"].get("tool") or not it.get("request"): continue   # technical failures (call without tool) are listed by score667
        P.add((it["request"], it["call"]["tool"]))
        for pc in it.get("prior_calls") or []:
            if isinstance(pc, dict) and pc.get("tool"): P.add((it["request"], pc["tool"]))
out.write_text("\n".join(json.dumps({"prompt": p, "tool": t}, ensure_ascii=False) for p, t in sorted(P)), encoding="utf-8"); print(len(P), "pairs", len({p for p, _ in P}), "prompts")
