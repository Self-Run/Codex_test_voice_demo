# ML 模块规划

该目录用于承载情绪识别与人声训练/推理模型。

## 约定接口（MVP）

- `emotion_infer(input)` -> `{label, confidence, trend}`
- `voice_train(dataset_uri, model_name)` -> `{task_id, status}`
- `voice_synthesize(model_name, text)` -> `{audio_uri}`

## 后续实现建议

1. 在 `ml/emotion/` 放置视觉+音频情绪模型。
2. 在 `ml/voice/` 放置训练脚本、推理脚本与模型注册逻辑。
3. 与 `backend` 通过 HTTP 或消息队列解耦。
