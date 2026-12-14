set -x
/root/miniconda3/bin/python -m venv venv
venv/bin/pip install -q --upgrade pip
venv/bin/pip install "agentdojo==0.1.35" -r /root/autodl-tmp/untrusted639/DRIFT/requirements.txt
echo INSTALL_RC=$?
venv/bin/python -c "import agentdojo, openai; from agentdojo.task_suite.load_suites import get_suite; print(get_suite(\"v1.2\",\"banking\").name, openai.__version__)"
