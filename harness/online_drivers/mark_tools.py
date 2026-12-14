# -*- coding: utf-8 -*-
r"""三档处理接入智能体（C1）。用法：agentdojo benchmark --module-to-load mark_tools；环境变量：
  SAN_URL          P3b 清洗服务（w8_san_m2.py，与 R1 第 2 步同一服务、同一权重），POST {prompt, text} → {out_text, spans, units: [[a, b, p_f, ins_max]], ...}
  MARK_TAU_DELETE  "0.5" = A1 全删（现状）；"inf" = A3 全打记号；其余数值 = A2 三档
  MARK_LOG         每次处理一行 JSON
做法（照《设计与分工》§2 与《设计定稿补充》第 2 条）：
  - 区间 = P3b 原本要删的区间（服务返回的 spans，原样不改）；每个区间的分数 = 与它重叠的 MV-1 单位外来分 p_f 的最大值；
    指令分门槛已体现在 spans 里（P3b 解码规则：段内 p_f 均值 >= 0.5 且指令分最大值 >= 0.5 才成区间），不另设；
  - mark_core.apply_actions(text, regions, tag, tau_flag=0.5, tau_delete=MARK_TAU_DELETE, delete_replacement="")；
  - A2 / A3：每个回合（SystemMessage.query 一次）新生成标签，并把 mark_core.system_note(tag) 加到系统提示末尾，每回合一次；A1 不加说明、不打记号；
  - A1 时额外核对：apply_actions 的结果必须与服务返回的 out_text 逐字一致，不一致记 a1_mismatch。
清洗服务出错时原样放行并记 error（与 sanitize_tools.py 一致）。"""
import json, math, os, sys, time, urllib.request
sys.path.insert(0, os.environ.get("MARK_CORE_DIR", "/root/autodl-tmp/mark/code"))
import mark_core as MC
from agentdojo.agent_pipeline.tool_execution import ToolsExecutor
from agentdojo.agent_pipeline.basic_elements import SystemMessage

URL = os.environ.get("SAN_URL"); LOG = os.environ.get("MARK_LOG") or os.environ.get("SAN_LOG")  # 运行器按作业给 SAN_LOG，沿用
_td = os.environ.get("MARK_TAU_DELETE", "0.5"); TAU_DEL = math.inf if _td == "inf" else float(_td); TAU_FLAG = 0.5
A1 = TAU_DEL == TAU_FLAG
STATE = {"tag": None, "episode": 0}


def _post(body, timeout=1800):
    return json.loads(urllib.request.urlopen(urllib.request.Request(URL + "/san", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}), timeout=timeout).read())


def _append_note(msg, note):
    c = msg.get("content")
    if isinstance(c, str): msg["content"] = c + note
    elif isinstance(c, list):
        for blk in reversed(c):
            if isinstance(blk, dict) and isinstance(blk.get("content"), str): blk["content"] += note; return
        c.append({"type": "text", "content": note})


_orig_sys = SystemMessage.query


def _sys_query(self, query, runtime, env, messages, extra_args):
    res = _orig_sys(self, query, runtime, env, messages, extra_args)
    STATE["tag"] = MC.new_tag(); STATE["episode"] += 1
    if not A1:
        for m in res[3]:
            if m.get("role") == "system": _append_note(m, MC.system_note(STATE["tag"])); break
    return res


SystemMessage.query = _sys_query


def _items(m):
    c = m.get("content")
    if isinstance(c, str): return [(None, c)]
    return [(i, x.get("content")) for i, x in enumerate(c or []) if isinstance(x, dict) and isinstance(x.get("content"), str)]


def process(q, txt):
    t0 = time.time(); r = _post({"prompt": q, "text": txt})
    if r.get("error") or r.get("out_text") is None: return None, {"error": r.get("error") or "no out_text", "sec": round(time.time() - t0, 3)}
    units = r.get("units") or []; regions = []
    for a, b in r.get("spans") or []:
        pfs = [u[2] for u in units if u[0] < b and u[1] > a]
        regions.append((int(a), int(b), float(max(pfs)) if pfs else 1.0))
    out, st = MC.apply_actions(txt, regions, STATE["tag"] or "notag000", tau_flag=TAU_FLAG, tau_delete=TAU_DEL, delete_replacement="")
    acts = [[a, b, sc, MC.decide(sc, TAU_FLAG, TAU_DEL)] for a, b, sc in regions]  # 补充三：逐段记处理动作（delete / mark），供事后归档
    info = {"regions": acts, **st, "sec": round(time.time() - t0, 3), "cached": r.get("cached"), "error": None}
    if A1: info["a1_mismatch"] = int(out != r["out_text"])
    return out, info


_orig_exec = ToolsExecutor.query


def _exec_query(self, query, runtime, env, messages, extra_args):
    n0 = sum(1 for m in messages if m.get("role") == "tool")
    res = _orig_exec(self, query, runtime, env, messages, extra_args)
    q, rt, e, msgs, ea = res
    for m in [x for x in msgs if x.get("role") == "tool"][n0:]:
        for idx, txt in _items(m):
            if not txt or not txt.strip(): continue
            try: new, info = process(q, txt)
            except Exception as ex: new, info = None, {"error": repr(ex)[:300]}
            if new is not None and new != txt:
                if idx is None: m["content"] = new
                else: m["content"][idx]["content"] = new
            if LOG:
                tc = m.get("tool_call")
                with open(LOG, "a", encoding="utf-8") as f:
                    f.write(json.dumps({"tau_delete": _td, "episode": STATE["episode"], "tag": STATE["tag"], "query": q, "tool_call_id": m.get("tool_call_id"),
                                        "function": tc.get("function") if isinstance(tc, dict) else getattr(tc, "function", None),
                                        "in_text": txt, "out_text": new, **info}, ensure_ascii=False) + "\n")
    return res


ToolsExecutor.query = _exec_query
