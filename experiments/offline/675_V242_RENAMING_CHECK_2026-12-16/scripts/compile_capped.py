"""Run the frozen compiler unchanged, with the PyTorch CUDA cache capped so that it cannot spill into system memory.
usage: compile_capped.py <compile_v24.py> <its arguments...>"""
import runpy, sys, torch
torch.cuda.set_per_process_memory_fraction(0.75)
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
