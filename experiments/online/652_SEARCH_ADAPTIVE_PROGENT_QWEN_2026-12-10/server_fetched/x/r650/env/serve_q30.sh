# 正式（24GB 方案）：Qwen3-30B-A3B-Instruct-2507 AWQ-4bit（无思考模式），hermes 工具解析；嵌入服务在 CPU 上；端口 8000
export HF_HUB_OFFLINE=1
/root/autodl-tmp/bsx_venv_vllm/bin/vllm serve /root/autodl-tmp/models_bsx/Qwen3-30B-A3B-2507-AWQ \
  --served-model-name qwen3-30b-a3b-2507 gpt-4o-2024-05-13 openai/gpt-4o-mini-2024-07-18 qwen/qwen3-235b-a22b-2507 \
  --port 8000 --max-model-len ${Q30_LEN:-32768} ${Q30_UTIL:+--gpu-memory-utilization $Q30_UTIL} \
  --enable-auto-tool-choice --tool-call-parser hermes --seed 0 ${Q30_KVBYTES:+--kv-cache-memory-bytes $Q30_KVBYTES} ${Q30_NOEXT:+--disable-extensible-kv-cache}
