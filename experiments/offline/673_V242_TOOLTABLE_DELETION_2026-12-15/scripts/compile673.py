"""Run the frozen v24.2 compiler with the tool table of one deletion config. usage: compile673.py <config dir> <pairs> <out> <args...>"""
import importlib.util, pathlib, sys
C = r"D:\研究生\实验\agent安全\EXPERIMENTS\50_VERSIONS\TRACE_v24_2_FROZEN_2026-12-15\compiler\compile_v24.py"
cfg = sys.argv[1]; sys.dont_write_bytecode = True
s = importlib.util.spec_from_file_location("compile_v24", C); m = importlib.util.module_from_spec(s); sys.modules["compile_v24"] = m; s.loader.exec_module(m)
m.V23 = pathlib.Path(cfg); sys.argv = [C] + sys.argv[2:]
print("table entries", len(m.load_tables().S), flush=True)
m.main()
