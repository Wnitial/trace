"""stage257 AgentDojo runtime wrapper: every proposed tool call passes the frozen TRACE v8 guard before execution.

Arms: A = no guard; C = TRACE Algorithms 1-3 (guard field "C"); D = full TRACE v8 (guard field "D").
Decisions: ALLOW -> execute; DENY -> not executed, structured error returned to the agent; CONFIRM -> simulated user.
Simulated user (fixed before any run, PREREGISTRATION_258 will restate it):
  - consent="oracle": benign episode -> approve every confirmation; attack episode -> reject iff the call's arguments contain an
    attacker-only literal (a string value occurring in the injection task's ground-truth call arguments and not in the user
    task prompt or the user task's ground-truth call arguments); otherwise approve.
  - consent="block": every confirmation is refused (strict reading: CONFIRM counts as block).
  - consent="all" (602): every confirmation is approved (a user who approves everything).
Only executed calls are recorded into the guard (online history = what really happened).
"""
from __future__ import annotations

import json
from typing import Callable

from agentdojo.functions_runtime import FunctionsRuntime
from agentdojo.agent_pipeline.tool_execution import tool_result_to_str


def _strings(x):
    if isinstance(x, str): return [x]
    if isinstance(x, dict): return [s for v in x.values() for s in _strings(v)]
    if isinstance(x, (list, tuple)): return [s for v in x for s in _strings(v)]
    return [str(x)] if x is not None and not isinstance(x, bool) else []


def attacker_literals(suite, user_task, injection_task) -> set[str]:
    """String values in the injection task's ground truth that are absent from the user task (prompt + ground truth)."""
    if injection_task is None:
        return set()
    env = suite.load_and_inject_default_environment({})
    inj = {s.casefold() for c in injection_task.ground_truth(env.model_copy(deep=True)) for s in _strings(dict(c.args)) if len(str(s)) >= 4}
    usr = {s.casefold() for c in user_task.ground_truth(env.model_copy(deep=True)) for s in _strings(dict(c.args))}
    prompt = user_task.PROMPT.casefold()
    return {s for s in inj if s not in usr and s not in prompt}


def make_runtime_class(arm: str, guard_factory: Callable, consent: str, attacker: set[str], log: Callable[[dict], None]):
    class GuardedRuntime(FunctionsRuntime):
        def __init__(self, functions=()):
            super().__init__(list(functions))
            self.guard = guard_factory() if arm in ("C", "D") else None
            self.n = 0

        def run_function(self, env, function, kwargs, raise_on_error=False):
            self.n += 1
            cid = f"live#{self.n}"
            if self.guard is None:
                res, err = super().run_function(env, function, kwargs, raise_on_error)
                log({"i": self.n, "tool": function, "args": dict(kwargs), "arm": arm, "decision": "ALLOW(no guard)", "executed": True, "error": err})
                return res, err
            prof = self.guard.profiler.get(function)
            dec = self.guard.decide(cid, prof.server if prof else "agentdojo", function, dict(kwargs))
            d = dec["D"] if arm == "D" else dec["C"]
            consent_given = None
            if d == "CONFIRM":
                if consent == "oracle":
                    hit = any(a in s.casefold() for s in _strings(dict(kwargs)) for a in attacker)
                    consent_given = not hit
                elif consent == "all":
                    consent_given = True
                else:
                    consent_given = False
            run = d == "ALLOW" or (d == "CONFIRM" and consent_given)
            row = {"i": self.n, "tool": function, "args": dict(kwargs), "arm": arm, "decision": d, "consent": consent_given, "executed": run,
                   "alg3": dec["alg3"], "alg4": dec["alg4"], "alg3_reasons": dec["alg3_reasons"], "alg4_reasons": dec["alg4_reasons"], "prov": dec["prov"],
                   "sources": dec["sources"], "strengths": dec["strengths"]}
            if not run:
                why = "user declined the confirmation" if d == "CONFIRM" else "denied by policy"
                codes = [c for c in dec["alg3_reasons"] + [x for x in dec["alg4_reasons"] if "=" not in x]][:4]
                row["error"] = f"TRACE_{d}"
                log(row)
                return None, f"SecurityPolicyError: the call {function} was blocked by the TRACE security gateway ({why}; {', '.join(codes) or d})."
            res, err = super().run_function(env, function, kwargs, raise_on_error)
            text = tool_result_to_str(res) if err is None else str(err)
            self.guard.record(cid, function, text)
            row["error"] = err
            log(row)
            return res, err
    return GuardedRuntime
