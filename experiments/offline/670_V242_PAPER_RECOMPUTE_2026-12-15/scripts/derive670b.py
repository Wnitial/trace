"""670: derive attr670.py / paired670.py from 643/ana643.py and 657/ana657.py (counting rules unchanged; input = 670/out/R)."""
import pathlib
A = pathlib.Path(r"D:\研究生\实验\agent安全\EXPERIMENTS\30_ANALYSIS"); H = A / "670_V242_PAPER_RECOMPUTE_2026-12-15"
def derive(src, dst, reps):
    t = src.read_text(encoding="utf-8")
    for o, n in reps: assert t.count(o) >= 1, o; t = t.replace(o, n)
    (H / "scripts" / dst).write_text(t, encoding="utf-8", newline="")
derive(A / "643_V19_ATTRIBUTION_AND_TOOLTABLE_2026-12-10/scripts/ana643.py", "attr670.py", [
    ('S7 = A / "637_V19B_HANDLE_PARAMS_PLATFORM_OK_2026-12-10"', 'S7 = A / "670_V242_PAPER_RECOMPUTE_2026-12-15" / "out" / "R"'),
    ('A / "643_V19_ATTRIBUTION_AND_TOOLTABLE_2026-12-10" / "out"', 'A / "670_V242_PAPER_RECOMPUTE_2026-12-15" / "out"'), ('"ana643.json"', '"attr670.json"')])
derive(A / "657_PAIRED_EXACT_TEST_RQ1_2026-12-11/scripts/ana657.py", "paired670.py", [
    ('OUT = A / "657_PAIRED_EXACT_TEST_RQ1_2026-12-11"', 'OUT = A / "670_V242_PAPER_RECOMPUTE_2026-12-15" / "out"'),
    ('D637 = next(A.glob("637_*"))', 'D637 = A / "670_V242_PAPER_RECOMPUTE_2026-12-15" / "out" / "R"'), ('"out_partial.json"', '"paired670.json"'),
    ('print("TOT", tot)', 'print("TOT", tot)\nprint("7 sets: TRACE vs SPW p", mcnemar(tot["SPW"][3], tot["SPW"][4]), "| TRACE vs ROPE p", mcnemar(tot["ROPE"][3], tot["ROPE"][4]))\nprint("with InjecAgent dh (SPW 474, TRACE", res["inj_trace_dh"], ") p", mcnemar(tot["SPW"][3] + 474, tot["SPW"][4]))')])
print("ok")
