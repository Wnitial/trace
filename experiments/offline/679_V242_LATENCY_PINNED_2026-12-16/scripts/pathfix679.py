"""Desktop/EWDS was renamed to Desktop/ESWA on 2026-12-13: pathfix660 plus the official SPILLWAY source folder; the 611 script runs unchanged."""
import runpy, sys
sys.path.insert(0, r"C:/Users/USER/Desktop/ESWA/04_code_untrusted/spillway/src")
sys.path.insert(0, r"C:/Users/USER/Desktop/ESWA/04_code_untrusted/ROPE/agentlab/src")
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
