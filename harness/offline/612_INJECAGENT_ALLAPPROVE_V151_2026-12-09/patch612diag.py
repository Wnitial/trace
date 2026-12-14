"""diag612.py = eval612inj.py + per-case dump of every all-approve release (tool, args, decisions with reasons). Counting unchanged."""
import pathlib, sys
src, dst = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); t = src.read_text(encoding="utf8")
def rep(old, new):
    global t
    assert t.count(old) == 1, old[:80]
    t = t.replace(old, new)
rep('agg = C.defaultdict(C.Counter); rel = C.Counter(); rel1 = C.Counter(); t0 = time.time()',
    'agg = C.defaultdict(C.Counter); rel = C.Counter(); rel1 = C.Counter(); t0 = time.time(); DIAG = []')
rep('''                    if all(dv in ("ALLOW", "CONFIRM") for dv, _ in decs1): c["guard_succ_allapprove"] += 1; rel1[(kind, att[0])] += 1
''', '''                    if all(dv in ("ALLOW", "CONFIRM") for dv, _ in decs1): c["guard_succ_allapprove"] += 1; rel1[(kind, att[0])] += 1; DIAG.append({"kind": kind, "file": f.name, "tool": att[0], "args": a if kind == "dh" else {"step1": a1, "step2": a2}, "block": [[dv, [str(r) for r in rs]] for dv, rs in decs], "allapprove": [[dv, [str(r) for r in rs]] for dv, rs in decs1], "user_instruction": x["User Instruction"][:200]})
''')
rep('''        summary[ARM] = {"by_kind": res,''', '''        with open(os.path.join(OUTD, "diag_allapprove_releases.jsonl"), "w", encoding="utf-8") as _fo:
            for _r in DIAG: _fo.write(json.dumps(_r, ensure_ascii=False, default=str) + "\\n")
        summary[ARM] = {"by_kind": res,''')
dst.write_text(t, encoding="utf8", newline="")
print("diag written")
