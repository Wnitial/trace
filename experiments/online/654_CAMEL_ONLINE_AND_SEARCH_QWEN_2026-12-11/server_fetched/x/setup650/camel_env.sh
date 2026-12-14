W=/root/autodl-tmp; mkdir -p $W/camel653
/root/miniconda3/bin/uv venv -p /root/miniconda3/bin/python $W/camel653/venv
export VIRTUAL_ENV=$W/camel653/venv UV_CACHE_DIR=$W/uvcache_camel UV_CONCURRENT_DOWNLOADS=4 UV_HTTP_TIMEOUT=300 UV_HTTP_RETRIES=8 UV_LINK_MODE=copy
R=1; for i in 1 2 3; do /root/miniconda3/bin/uv pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r /root/setup650/camel_req.txt && { R=0; break; }; sleep 20; done; echo CAMEL_DEPS_RC=$R
/root/miniconda3/bin/uv pip install --no-deps -e /root/rivals/camel-prompt-injection; echo CAMEL_PKG_RC=$?
$W/camel653/venv/bin/python -c "import camel, agentdojo, pydantic_ai; from camel.pipeline_elements.privileged_llm import PrivilegedLLM; from camel.models import _SECURITY_POLICY_ENGINES; print(\"CAMEL_IMPORT_OK\", sorted(_SECURITY_POLICY_ENGINES))"
