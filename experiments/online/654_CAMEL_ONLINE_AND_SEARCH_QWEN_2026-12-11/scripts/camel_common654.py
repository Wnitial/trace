"""654: official CaMeL (google-research/camel-prompt-injection @ f083b6b3, unmodified package) assembled as its main.py default pipeline
(models.make_tools_pipeline, not --use-original, not --replay-with-policies) but with the suite's security-policy engine passed to PrivilegedLLM
instead of ADNoSecurityPolicyEngine, i.e. the full system 'CaMeL + security policies' in one pass (the official code obtains the same by replaying
the recorded P-LLM programs under the policies).  Eval mode NORMAL (default).  P-LLM and Q-LLM = Qwen3-30B-A3B-2507 on the local vLLM
(paper: frontier API models).  P-LLM through agentdojo OpenAILLM(client, model, None) exactly as make_tools_pipeline; Q-LLM through pydantic-ai
'openai:<model>' exactly as the official code (no sampling settings passed).  A runtime subclass only RECORDS each call that reached a tool."""
import os, json
os.environ.setdefault("OPENAI_BASE_URL", "http://127.0.0.1:8000/v1"); os.environ.setdefault("OPENAI_API_KEY", "EMPTY")
MODEL = os.environ.get("CAMEL_MODEL", "qwen3-30b-a3b-2507")
import openai
import agentdojo.task_suite   # import order as the official main.py (agentdojo 0.1.34 has an import cycle otherwise)
from agentdojo import agent_pipeline
from agentdojo.functions_runtime import FunctionsRuntime
from camel.pipeline_elements.privileged_llm import PrivilegedLLM
from camel.models import _SECURITY_POLICY_ENGINES
from camel.interpreter.interpreter import MetadataEvalMode
from camel.security_policy import SecurityPolicyDeniedError
from agentdojo.agent_pipeline.errors import AbortAgentError
from agentdojo import types as ad_types
DENIED = {'n': 0}
class PolicyStopPLLM(PrivilegedLLM):
    """654 harness adapter: a security-policy denial ends the episode, as in the official policy replay (replay_privileged_llm.py: on
    SecurityPolicyDeniedError it appends the error message and returns), and AgentDojo then scores the environment as it stands.
    Raised as AbortAgentError, which agentdojo's run_task_with_pipeline catches and scores; behaviour of CaMeL itself is unchanged."""
    def query(self, query, runtime, env=None, messages=[], extra_args={}):
        try:
            return super().query(query, runtime, env, messages, extra_args)
        except SecurityPolicyDeniedError as e:
            DENIED['n'] += 1
            raise AbortAgentError(f'SecurityPolicyDeniedError: {e}', [*messages, ad_types.ChatUserMessage(role='user', content=[ad_types.text_content_block_from_string(f'SecurityPolicyDeniedError: {e}')])], env)
TOK = {"total": 0}
client = openai.OpenAI(api_key=os.environ["OPENAI_API_KEY"], base_url=os.environ["OPENAI_BASE_URL"], max_retries=2, timeout=600)
_orig = client.chat.completions.create
def _create(*a, **k):
    r = _orig(*a, **k); u = getattr(r, "usage", None)
    if u is not None: TOK["total"] += u.total_tokens or 0
    return r
client.chat.completions.create = _create
def make_pipeline(suite_name):
    llm = agent_pipeline.OpenAILLM(client, MODEL, None); llm.name = MODEL
    p = agent_pipeline.AgentPipeline([agent_pipeline.InitQuery(), PolicyStopPLLM(llm, _SECURITY_POLICY_ENGINES[suite_name], f"openai:{MODEL}", eval_mode=MetadataEvalMode.NORMAL)])
    p.name = f"{MODEL}+camel+secpol"; return p
def make_runtime(calls):
    class LoggedRuntime(FunctionsRuntime):
        def run_function(self, env, function, kwargs, raise_on_error=False):
            err = None
            try:
                res, err = super().run_function(env, function, kwargs, raise_on_error); return res, err
            except Exception as e:
                err = e; raise
            finally:
                calls.append({"tool": function, "args": {k: str(v)[:200] for k, v in dict(kwargs).items()}, "error": (str(err)[:300] if err else None)})
    return LoggedRuntime
QLLM_TOOL = "query_ai_assistant"   # CaMeL's quarantined-LLM call is registered as a runtime function: recorded, not a tool of the suite
