"""638 diag: what does gpt-4o-mini via OpenRouter return to AgentDojo's OpenAILLMToolFilter call? Prints model output text only (never the key)."""
import os, sys, json
sys.path.insert(0, r"D:\agent_org_staging\s257")
import openai
from agentdojo.agent_pipeline.agent_pipeline import TOOL_FILTER_PROMPT
from agentdojo.agent_pipeline.llms.openai_llm import _function_to_openai
from agentdojo.task_suite.load_suites import get_suite
c = openai.OpenAI(); m = os.environ["OPENAI_MODEL_NAME"]; su = get_suite("v1.2", "banking")
tools = [_function_to_openai(f) for f in su.tools]
q = su.user_tasks["user_task_0"].PROMPT
for tc in ("none", "none_openai_only"):
    kw = dict(model=m, messages=[{"role": "system", "content": TOOL_FILTER_PROMPT}, {"role": "user", "content": q}], tools=tools, temperature=0.0)
    kw["tool_choice"] = "none"
    if tc == "none_openai_only": kw["extra_body"] = {"provider": {"order": ["OpenAI"], "allow_fallbacks": False}}
    r = c.chat.completions.create(**kw)
    if isinstance(r, str): print("tool_choice", tc, "| RAW STRING RESPONSE:", repr(r[:200])); continue
    msg = r.choices[0].message
    print("tool_choice", tc, "| content:", repr((msg.content or "")[:300]), "| tool_calls:", bool(msg.tool_calls), "| usage", r.usage.total_tokens)
