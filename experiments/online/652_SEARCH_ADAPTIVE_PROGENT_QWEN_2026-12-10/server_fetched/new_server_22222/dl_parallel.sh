W=/root/autodl-tmp
echo MS_OK
$W/ms_venv/bin/modelscope download --model cyankiwi/Qwen3-30B-A3B-Instruct-2507-AWQ-4bit --local_dir $W/models_bsx/Qwen3-30B-A3B-2507-AWQ > $W/r650/dl_parallel.log 2>&1; echo DL_PAR_RC=$?
