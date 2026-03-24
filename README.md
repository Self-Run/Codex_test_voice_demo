# Codex_test_voice_demo

这是一个从零开始学习 Codex + GitHub 的实践仓库，目标是逐步实现一个**嵌入式软硬件一体系统**（类似小机器人/智能摆件）。

## 当前仓库已落地内容（v0.1）

- `backend/`：FastAPI 原型服务，提供设备心跳、情绪推理（mock）、语音训练任务（mock）、语音合成（mock）接口。
- `edge/`：设备侧最小 agent，可周期性上报心跳并读取状态。
- `frontend/`：简易状态看板页面，展示后端健康状态与设备列表。
- `ml/`：机器学习模块接口规划说明。
- `infra/`：Docker Compose 启动后端示例。

## 目录结构

```text
.
├── backend
│   ├── app
│   │   ├── __init__.py
│   │   ├── main.py
│   │   └── schemas.py
│   └── requirements.txt
├── edge
│   ├── device_agent.py
│   └── requirements.txt
├── frontend
│   └── index.html
├── infra
│   └── docker-compose.yml
└── ml
    └── README.md
```

## 快速启动

### 1) 启动后端

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2) 运行设备模拟 agent（可选）

```bash
cd edge
pip install -r requirements.txt
python device_agent.py --device-id demo-device-01 --server http://127.0.0.1:8000
```

### 3) 打开前端看板

直接用浏览器打开 `frontend/index.html`。

> 默认请求后端地址 `http://127.0.0.1:8000`。

## API（MVP 原型）

- `GET /health`：健康检查。
- `POST /v1/device/heartbeat`：设备心跳上报。
- `GET /v1/state`：查看所有设备状态。
- `GET /v1/state/{device_id}`：查看单设备状态。
- `POST /v1/emotion/infer`：情绪识别（mock 融合）。
- `POST /v1/voice/tasks`：创建语音训练任务（mock）。
- `GET /v1/voice/tasks/{task_id}`：查询训练任务状态。
- `POST /v1/voice/synthesize`：语音合成（mock，返回音频 URI）。

## 最终目标（MVP -> V1）

系统需要具备三大能力：

1. **情绪观测与反馈**
   - 通过摄像头（表情/姿态）与麦克风（语音语调）识别用户当前情绪。
   - 根据情绪结果驱动设备做出反馈（语音回复、灯光变化、动作或提示音）。

2. **人声学习后端**
   - 提供后端接口供用户上传音频样本。
   - 训练并管理语音模型（说话人音色迁移或 TTS 语音克隆）。
   - 将训练后的模型应用到设备端音响，输出指定文本内容。

3. **状态可视化前端**
   - 提供 Web 控制台查看设备在线状态、情绪识别结果、系统健康度。
   - 支持查看最近事件、训练任务状态、模型版本与当前激活模型。

---

## 建议的总体架构

```text
[Camera/Mic/Speaker + Edge Device]
        | (MQTT/WebSocket/HTTP)
        v
[Device Gateway]
        |
        +--> [Emotion Service]
        |        - CV inference (face/expression)
        |        - Audio emotion inference
        |        - Multimodal fusion
        |
        +--> [Voice Training Service]
        |        - Dataset ingest
        |        - Training jobs + queue
        |        - Model registry
        |
        +--> [TTS/Voice Inference Service]
        |        - Text -> target voice audio
        |
        +--> [State API]
                 - Device status
                 - Emotion timeline
                 - Model/task management

[Web Frontend Dashboard] <--> [State API]
```

---

## 分阶段里程碑

### Milestone 0：仓库基础建设
- [x] 定义目录结构（`edge/`, `backend/`, `frontend/`, `ml/`, `infra/`）。
- [ ] 约定 API 规范（OpenAPI）与事件格式（JSON schema）。
- [ ] 搭建最小 CI（lint + test）。

### Milestone 1：可跑通链路（无训练）
- [x] 设备上传音视频片段（当前已完成设备状态上报链路，音视频流待接入）。
- [x] 后端返回情绪标签（目前是 mock 模型）。
- [x] 前端展示实时状态与情绪。

### Milestone 2：语音训练闭环
- [x] 上传音频 -> 训练任务 -> 生成模型（当前完成任务创建与状态查询原型）。
- [x] 输入文本 -> 用指定模型生成语音 -> 设备播放（当前已完成合成接口原型，设备播放待接入）。

## 下一步（建议立即执行）

1. 把后端内存态存储迁移到 PostgreSQL + Redis。
2. 将 `emotion/infer` 与 `voice/*` 从 mock 替换为真实模型服务。
3. 增加 WebSocket 推送与前端图表页面（情绪时间线、任务进度）。
4. 在 edge 端接入真实摄像头/麦克风采集链路与本地缓存。
