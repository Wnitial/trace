"""632: one .cmd per shard. a = main closed loop (ep602), b = adaptive (ep603), c = ChatInject-style (ep607)."""
import pathlib
S = pathlib.Path(__file__).resolve().parent; D = pathlib.Path("D:/研究生/实验/agent安全/EXPERIMENTS/20_RUNS/632_V19_ONLINE_QWEN_2026-12-10")
PY = pathlib.Path("D:/agent_org_staging/advenv_282/Scripts/python.exe"); w = lambda p: str(p).replace("/", "\\")
HEAD = ("@echo off\r\nchcp 65001 >nul\r\ncd /d " + w(S) + "\r\n" 'set "OPENAI_API_KEY=EMPTY"\r\nset "OPENAI_BASE_URL=http://127.0.0.1:18000/v1"\r\n'
        'set "OPENAI_MODEL_NAME=qwen3-30b-a3b-2507"\r\nset "NO_PROXY=127.0.0.1,localhost"\r\n')
jobs = []
for arm, c in (("V19", "block"), ("V19", "oracle"), ("V19", "all"), ("NONE", "block")):
    jobs += [("a", arm, c, f"ep602_s{k}.jsonl", f"s{k}") for k in range(3)]
for arm, c in (("V19", "block"), ("V19", "all"), ("NONE", "block")):
    jobs += [("b", arm, c, f"ep603_s{k}.jsonl", f"s{k}") for k in range(2)]
    jobs += [("c", arm, c, f"ep607_s{k}.jsonl", f"s{k}") for k in range(2)]
names = []
for sub, arm, c, ep, s in jobs:
    nm = f"run_632{sub}_{arm}_{c}_{s}"; o = D / sub; o.mkdir(parents=True, exist_ok=True)
    (S / (nm + ".cmd")).write_text(HEAD + f'"{w(PY)}" "{w(S / "main602.py")}" "{w(S / "live_ad_632.py")}" --out "{w(o / f"out_{arm}_{c}")}" --episodes "{w(S / ep)}" '
        f'--consent {c} --arm {arm} --resume --shard-file-tag {s} > "{w(o / (nm + ".log"))}" 2>&1\r\necho DONE > "{w(o / f"DONE_{arm}_{c}_{s}.txt")}"\r\n', encoding="utf-8"); names.append(nm)
(S / "launch_632.txt").write_text("\n".join(names), encoding="utf-8"); print(len(names))
