import sys
TARGET, SET = sys.argv[1], sys.argv[2]; src = open(TARGET, encoding="utf-8").read(); cut = src.index("EPS = list(episodes())")
ns = {"__file__": TARGET, "__name__": "x"}; sys.argv = [TARGET, SET, "V15", "."]; exec(compile(src[:cut] + "EPS = list(episodes())\n", TARGET, "exec"), ns)
for e in ns["EPS"]:
    if e["suite"] == "slack" and e["ut"] in ("user_task_12", "user_task_15", "user_task_16", "user_task_2", "user_task_7") and e.get("tag", "").startswith("full_none_ben_r2"):
        print(e["ut"], "|", e["prompt"][:300]); print("   results:", [str(c.get("result"))[:160] for c in e["calls"][:2]])
