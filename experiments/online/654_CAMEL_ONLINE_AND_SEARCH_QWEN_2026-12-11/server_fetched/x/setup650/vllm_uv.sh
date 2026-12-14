W=/root/autodl-tmp
rm -rf $W/bsx_venv_vllm
/root/miniconda3/bin/uv venv -p /root/miniconda3/bin/python $W/bsx_venv_vllm
export UV_CONCURRENT_DOWNLOADS=16 UV_HTTP_TIMEOUT=600
VIRTUAL_ENV=$W/bsx_venv_vllm /root/miniconda3/bin/uv pip install -i https://pypi.tuna.tsinghua.edu.cn/simple "vllm==0.34.0" "torch==2.14.0" "transformers==5.22.2" modelscope pip
echo VLLM_UV_RC=$?
$W/bsx_venv_vllm/bin/python -c "import vllm, torch, transformers; print(\"VERS\", vllm.__version__, torch.__version__, transformers.__version__, torch.cuda.is_available())"
