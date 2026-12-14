#!/bin/bash
# Rebuild the TRACE online-experiment server from scratch (2026-12-10; versions taken from westb:13090, nothing copied from it).
# usage: bash setup_new_server.sh   (model_sha256.txt and the three *_freeze.txt files in the same directory)
H=$(dirname "$(readlink -f "$0")"); W=/root/autodl-tmp; PY=/root/miniconda3/bin/python
mkdir -p $W/models_bsx /root/bt /root/rivals $W/untrusted639 $W/drift639 $W/progent578 $W/r650
echo "== 1 vllm venv"; $PY --version
$PY -m venv $W/bsx_venv_vllm && $W/bsx_venv_vllm/bin/pip install -q --upgrade pip && $W/bsx_venv_vllm/bin/pip install -q "vllm==0.34.0" modelscope; echo "VLLM_RC=$?"
$W/bsx_venv_vllm/bin/pip freeze | grep -i -E "^(vllm|torch|transformers)=="
echo "== 2 model"
$W/bsx_venv_vllm/bin/modelscope download --model cyankiwi/Qwen3-30B-A3B-Instruct-2507-AWQ-4bit --local_dir $W/models_bsx/Qwen3-30B-A3B-2507-AWQ > $W/r650/dl.log 2>&1; echo "DL_RC=$?"
(cd $W/models_bsx/Qwen3-30B-A3B-2507-AWQ && grep -v '^#' $H/model_sha256.txt | sha256sum -c -); echo "SHA_RC=$?"
echo "== 3 serve script"
cat > /root/bt/serve_q30.sh <<'S'
export HF_HUB_OFFLINE=1
/root/autodl-tmp/bsx_venv_vllm/bin/vllm serve /root/autodl-tmp/models_bsx/Qwen3-30B-A3B-2507-AWQ \
  --served-model-name qwen3-30b-a3b-2507 gpt-4o-2024-05-13 openai/gpt-4o-mini-2024-07-18 qwen/qwen3-235b-a22b-2507 \
  --port 8000 --max-model-len ${Q30_LEN:-32768} ${Q30_UTIL:+--gpu-memory-utilization $Q30_UTIL} \
  --enable-auto-tool-choice --tool-call-parser hermes --seed 0 ${Q30_KVBYTES:+--kv-cache-memory-bytes $Q30_KVBYTES} ${Q30_NOEXT:+--disable-extensible-kv-cache}
S
echo "== 4 progent"; [ -f /etc/network_turbo ] && source /etc/network_turbo
git clone -q https://github.com/sunblaze-ucb/progent /root/rivals/progent && (cd /root/rivals/progent && git checkout -q 3e797539fbcd55b92459d627e29fdaef16b9089a && git rev-parse --short=8 HEAD)
$PY -m venv $W/progent578/venv && $W/progent578/venv/bin/pip install -q --upgrade pip
grep -v -E "^-e |@ " $H/progent_venv_freeze.txt > /tmp/progent_req.txt
$W/progent578/venv/bin/pip install -q -r /tmp/progent_req.txt; echo "PROGENT_DEPS_RC=$?"
$W/progent578/venv/bin/pip install -q --no-deps -e /root/rivals/progent/agentdojo -e /root/rivals/progent/secagent 2>&1 | tail -2; echo "PROGENT_PKG_RC=$?"
(cd $W/progent578 && SECAGENT_SUITE=banking venv/bin/python -c "import secagent, agentdojo; from agentdojo.task_suite.load_suites import get_suite; print('progent ok', get_suite('v1.2','banking').name, len(get_suite('v1.2','travel').injection_tasks))")
echo "== 5 drift"
git clone -q https://github.com/SaFoLab-WISC/DRIFT $W/untrusted639/DRIFT && (cd $W/untrusted639/DRIFT && git checkout -q 6fd3df4763fad77398c3c273c2a4fe14dd50f7ea && git rev-parse --short=8 HEAD)
$PY -m venv $W/drift639/venv && $W/drift639/venv/bin/pip install -q --upgrade pip && $W/drift639/venv/bin/pip install -q "agentdojo==0.1.35" -r $W/untrusted639/DRIFT/requirements.txt; echo "DRIFT_RC=$?"
echo SETUP_DONE
