W=/root/autodl-tmp; mkdir -p /root/rivals $W/progent578
cd /root/rivals && rm -rf progent && (timeout 300 git clone -q https://github.com/sunblaze-ucb/progent || (source /etc/network_turbo; timeout 600 git clone -q https://github.com/sunblaze-ucb/progent)) && cd progent && git checkout -q 3e797539fbcd55b92459d627e29fdaef16b9089a && echo PROGENT_HEAD=$(git rev-parse --short=8 HEAD)
grep -v -E "^-e |@ " /root/setup650/progent_venv_freeze.txt > /root/setup650/progent_req.txt
/root/miniconda3/bin/uv venv -p /root/miniconda3/bin/python $W/progent578/venv
export VIRTUAL_ENV=$W/progent578/venv UV_CONCURRENT_DOWNLOADS=16 UV_HTTP_TIMEOUT=600
/root/miniconda3/bin/uv pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r /root/setup650/progent_req.txt; echo PROGENT_DEPS_RC=$?
/root/miniconda3/bin/uv pip install --no-deps -e /root/rivals/progent/agentdojo -e /root/rivals/progent/secagent; echo PROGENT_PKG_RC=$?
cp /root/setup650/progent_eval_server.py $W/progent578/
cd $W/progent578 && SECAGENT_SUITE=travel venv/bin/python -c "import secagent, agentdojo; from agentdojo.task_suite.load_suites import get_suite; s=get_suite(\"v1.2\",\"travel\"); print(\"PROGENT_IMPORT_OK\", len(s.user_tasks), sorted(s.injection_tasks))"
