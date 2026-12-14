# 639 补充 1（运行前，写定预登记约 3 分钟后）

预登记写"vLLM 默认温度 1.0"有误。查 vLLM 启动日志：服务按模型的 `generation_config.json` 设默认采样 temperature 0.7、top_k 20、top_p 0.8。DRIFT 客户端不传温度，因此 DRIFT 臂实际用这组默认值；其余设计、预测、判据不变。
