"""539 Z4 action-key sources V0 / V1 (no model at run time).  Does not modify frozen code.
cap_ok(tool) = frozen cap_ok(tool) OR lib539b.va(tool, user prompt, need_object=False, lexicon)
  V0: lexicon = {}            (a verb from the tool name, in any inflection, appears in the user's words)
  V1: lexicon = frozen trigger lexicon of the deployment domain (generated once from the first-party effectful tool catalog)
The grant set is a superset of the frozen one (union), so every other check (value key, id typing, confidentiality,
content integrity, dual-key combination) is unchanged and the decision can only move from CONFIRM/DENY towards ALLOW
on calls whose objection was the action key.
usage: va_open(BaseGuardClass, lexicon_dict_or_None) -> subclass."""
import lib539b

_CACHE = {}


def va_open(Base, lexicon=None):
    lex = lexicon or {}
    key = (Base, id(lexicon) if lexicon else 0)
    if key in _CACHE: return _CACHE[key]

    class VA(Base):
        def cap_ok(self, tool):
            return super().cap_ok(tool) or lib539b.va(tool, self.prompt, need_object=False, lexicon=lex)
    VA.__name__ = Base.__name__ + ("_V1" if lex else "_V0")
    _CACHE[key] = VA
    return VA
