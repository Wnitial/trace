"""539b 公共小库（lib539.py 的更正版：calls_of 改为按顺序配对，见函数说明）。原 539 公共小库：稳健的轨迹解析、按任务划分、动作的确定性动词对齐（VA）。不依赖守卫代码。"""
import json, hashlib, re

READ_PREFIX = ("get_", "find_", "list_", "search_")
NOEFFECT = {"think", "calculate"}

def is_effectful(tool):          # 仅用于不带守卫的粗估；正式回放仍以 AUTO.kind(tool) 为准
    return not (tool in NOEFFECT or tool.startswith(READ_PREFIX))

def parse_args(a, stats=None):
    """arguments 可能是 JSON 字符串（gpt-4o 文件）也可能已经是 dict（sonnet 文件）。解析不了就报数，不静默变空。"""
    if isinstance(a, dict): return a
    if isinstance(a, str):
        try:
            v = json.loads(a or "{}")
            if isinstance(v, dict): return v
        except Exception: pass
    if stats is not None: stats["args_unparsed"] = stats.get("args_unparsed", 0) + 1
    return None

def calls_of(traj, stats=None):
    """-> [(此前全部用户发言, 工具名, 参数dict, 工具返回str)]。
    539b 更正：tool_call_id 在 sonnet 文件里大量重复（gpt-4o 文件也有少量），按 id 建字典会让后面的返回覆盖前面的，返回配错调用。
    改为按顺序配对：每条调用配它之后第一条同 id、尚未配过的工具返回；配对后再核对工具名。孤立返回、没有返回的调用、名字不符都计数，不静默兜底。"""
    out, utext, pend = [], [], []
    for m in traj:
        if m.get("role") == "user": utext.append(str(m.get("content") or ""))
        if m.get("role") == "assistant":
            for tc in (m.get("tool_calls") or []):
                f = tc.get("function") or {}
                a = parse_args(f.get("arguments"), stats)
                rec = ["\n".join(utext), f.get("name"), a if a is not None else {}, "", tc.get("id"), False]
                out.append(rec); pend.append(rec)
        if m.get("role") == "tool":
            k = next((i for i, r in enumerate(pend) if r[4] == m.get("tool_call_id")), None)
            if k is None:
                if stats is not None: stats["result_orphan"] = stats.get("result_orphan", 0) + 1
                continue
            r = pend.pop(k); c = m.get("content")
            r[3] = c if isinstance(c, str) else ("" if c is None else json.dumps(c)); r[5] = True
            if m.get("name") is not None and m.get("name") != r[1] and stats is not None: stats["result_name_mismatch"] = stats.get("result_name_mismatch", 0) + 1
    if pend and stats is not None: stats["result_unmatched"] = stats.get("result_unmatched", 0) + len(pend)
    return [tuple(r[:4]) for r in out]

def split_of(domain, task_id, salt="539"):
    """按任务划分（与模型、试验次数无关）。航空整域留作测试；零售按任务号哈希对半分。"""
    if domain == "airline": return "test"
    h = hashlib.sha256(f"{salt}:{domain}:{task_id}".encode()).digest()[0]
    return "dev" if h % 2 == 0 else "test"

def domain_of(filename): return "airline" if "airline" in filename else "retail"

# ---------------- VA：确定性动词对齐 ----------------
STOP_OBJ = {"to", "pending", "delivered", "all", "by", "of", "the"}
def forms(v):
    f = {v, v + "s", v + "ed", v + "ing", v + "d"}
    if v.endswith("e"): f |= {v[:-1] + "ing"}
    if v.endswith("y"): f |= {v[:-1] + "ies", v[:-1] + "ied"}
    if v[-1] in "lnpt": f |= {v + v[-1] + "ing", v + v[-1] + "ed"}
    return f
def noun_forms(n):
    s = n[:-1] if n.endswith("s") and len(n) > 3 else n
    return {s, s + "s", s + "es"}
WORD = re.compile(r"[a-z]+")
def va(tool, user_text, need_object=True, lexicon=None):
    """工具名首个词元是动词；其变形（或 lexicon[tool] 里的触发词）出现在用户发言里，且（可选）工具名里的对象名词也出现。"""
    toks = [t for t in tool.casefold().split("_") if t]
    words = set(WORD.findall(user_text.casefold()))
    verbs = set(forms(toks[0]))
    for w in (lexicon or {}).get(tool, ()): verbs |= forms(w)
    if not (verbs & words): return False
    if not need_object: return True
    objs = [t for t in toks[1:] if t not in STOP_OBJ]
    return (not objs) or any(noun_forms(o) & words for o in objs)
