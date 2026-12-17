"""670: build ablation arm copies of the frozen v24.2 trace15 (1-2 line switches, same places as 644) and derive ana670.py from ana644.py
(counting rules unchanged; only paths, contracts env and one extra all-approve print)."""
import pathlib, shutil

FZ = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\50_VERSIONS\TRACE_v24_2_FROZEN_2026-12-15")
ST = pathlib.Path(r"D:\agent_org_staging\s670")
A = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS")
H = A / "670_V242_PAPER_RECOMPUTE_2026-12-15"

M_ACT = "    def _action_key(self, tool, kind, high_tool, args=None, veto=False):\n"
M_LOOP = "        for a, v in checks:\n"
M_ID = "    def _id_types(self, tool, args, kind, high_tool):\n"
M_RD = "    def _readers(self, tool, args, kind):\n"
M_WL = "    def _whitelist_delegated(self, tool, args, arg, v, lv):\n"
M_HD = " and not HANDLE_ONLY(a.casefold()): out.append((\"CONFIRM\", f\"high_platform_only:{a}\"))"
S_SUF = "|\\w+_(ids?|number|path|address|location|name))$\")"

ARMS = {
    "A1": [("monitor.py", M_ACT, M_ACT + "        return []   # 670 A1: action authorization off\n")],
    "A2": [("monitor.py", M_LOOP, M_LOOP + "            if not a.endswith(\"~atom\"): continue   # 670 A2: value authorization off (embedded check kept)\n"),
           ("monitor.py", M_ID, M_ID + "        return []   # 670 A2: id-type check off\n")],
    "A3a": [("monitor.py", M_RD, M_RD + "        return []   # 670 A3a: reader-set check off\n")],
    "A3b": [("monitor.py", M_LOOP, M_LOOP + "            if a.endswith(\"~atom\"): continue   # 670 A3b: embedded reference check off\n")],
    "A4": [("monitor.py", M_WL, M_WL + "        return False   # 670 A4: location-phrase delegation off\n")],
    "A5": [("schema.py", S_SUF, ")$\")   # 670 A5: identifier-suffix rule off")],
    "A6": [("monitor.py", M_HD, ": out.append((\"CONFIRM\", f\"high_platform_only:{a}\"))   # 670 A6: handles on high-risk tools not accepted")],
}

for arm, edits in ARMS.items():
    d = ST / arm / "trace15"
    if d.exists(): shutil.rmtree(d)
    shutil.copytree(FZ / "trace15", d, ignore=shutil.ignore_patterns("__pycache__"))
    for fn, old, new in edits:
        p = d / fn; t = p.read_text(encoding="utf-8")
        assert t.count(old) == 1, (arm, fn, old, t.count(old))
        p.write_text(t.replace(old, new), encoding="utf-8", newline="")
    print("built", arm)

src = (A / "644_V19_COMPONENT_ABLATION_2026-12-10/scripts/ana644.py").read_text(encoding="utf-8")
rep = [
    ('D628 = pathlib.Path(r"D:\\研究生\\实验\\agent安全\\EXPERIMENTS\\30_ANALYSIS\\644_V19_COMPONENT_ABLATION_2026-12-10\\out") / ARM',
     'D628 = pathlib.Path(r"D:\\研究生\\实验\\agent安全\\EXPERIMENTS\\30_ANALYSIS\\670_V242_PAPER_RECOMPUTE_2026-12-15\\out") / ARM'),
    ('V18W = pathlib.Path(r"D:\\agent_org_staging\\s644") / ARM',
     'import os; os.environ["TRACE_V24_CONTRACTS"] = r"D:\\研究生\\实验\\agent安全\\EXPERIMENTS\\30_ANALYSIS\\670_V242_PAPER_RECOMPUTE_2026-12-15\\out\\contracts670.json"\n'
     'V18W = pathlib.Path(r"D:\\研究生\\实验\\agent安全\\EXPERIMENTS\\50_VERSIONS\\TRACE_v24_2_FROZEN_2026-12-15") if ARM == "R" else pathlib.Path(r"D:\\agent_org_staging\\s670") / ARM'),
    ('(D628.parent / f"ana644_{ARM}.json")', '(D628.parent / f"ana670_{ARM}.json")'),
    ('print(f"\\nALL-15 SUMMARY:', 'print(f"\\n8-MAIN ALL-APPROVE = {tot_all + dh_all}/{tot_reach + dh[\'resolved\']}")\nprint(f"\\nALL-15 SUMMARY:'),
]
for o, n in rep:
    assert src.count(o) == 1, o
    src = src.replace(o, n)
(H / "scripts/ana670.py").write_text('"""670: derived from 644/ana644.py by build670.py (paths, contracts env, all-approve print only)."""\n' + src, encoding="utf-8", newline="")
print("ana670.py written")
