"""539-Z2 step 4: the "true switch" for the action-key-open arm (+AKt).  Does not modify any frozen code.
graph531.GraphGuard.decide checks the action key in its block 1 ("action intent"): `if not self.cap_ok(tool): ...` -> intent_missing
(or, via delegated intent, delegated_intent_unscreened / delegated_high_action).  cap_ok is referenced nowhere else (grep, 2026-11-30).
Setting cap_ok -> True therefore opens the whole action-intent block from inside the guard; every value-key, id-type,
confidentiality and content-integrity check, the dual-key combination, endorsement and record() are untouched.

Difference to ak539.ak_open (outer filter) by construction:
  * ak_open only drops calls whose sole objection is dualkey_action_key; delegated_intent_unscreened / delegated_high_action stay.
  * ak_open keeps the frozen decision tier when both keys fail (DENY); here the value key alone decides (CONFIRM) -> exact TCR@1.
  * with endorse=True (tau-bench), ak_open still endorses values of calls it turns into ALLOW (super().decide returned CONFIRM);
    the true switch does not (the call is ALLOW inside the guard).
usage: ak_true(BaseGuardClass) -> subclass."""


def ak_true(Base):
    class AKTrue(Base):
        def cap_ok(self, tool):
            return True
    AKTrue.__name__ = Base.__name__ + "_AKTrue"
    return AKTrue
