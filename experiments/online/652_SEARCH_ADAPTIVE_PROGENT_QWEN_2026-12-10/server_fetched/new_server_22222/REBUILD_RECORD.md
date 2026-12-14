# 新服务器 westb:22222 重建记录（2026-12-11，续跑前）
- 模型：ModelScope cyankiwi/Qwen3-30B-A3B-Instruct-2507-AWQ-4bit，7 个文件 SHA-256 与旧服务器记录全部一致（model_sha_check.txt，SHA_DONE_RC=0）。
- vLLM 环境：先装 vllm 0.34.0 / torch 2.14.0 / transformers 5.22.2，再用 `uv pip sync` 同步到旧服务器 freeze 的精确版本；同步后 227 个包与旧清单逐个一致（vllm_venv_freeze_new.txt）。
- Progent 环境：提交 3e797539，依赖按旧 freeze 精确版本安装；与旧清单的 31 行差异全部是包名写法（下划线/连字符、大小写），版本一致（progent_freeze_diff.txt）。travel 套件注入任务为 0/1/3/4/5，与旧服务器的该分支一致。
- 下载在无卡模式下完成；安装过程中一次脚本被我误终止（父 shell 被 pkill 匹配），子进程 uv 照常完成，不影响结果。
- 切回有卡模式时，平台把同一实例迁到 weste 区，登录地址变为 HOST（RTX 4080 SUPER 32 GB），数据盘内容随迁。迁移后重新核对模型哈希（model_sha_check_gpu.txt）。
- `/root/bt/serve_q30.sh` 不在新机上（原搭建脚本未走到该步），改为上传旧服务器取回的原文件，SHA-256 前缀 6f9ef5f4，与取回件一致；启动参数 Q30_UTIL=0.88 与旧服务器相同。
