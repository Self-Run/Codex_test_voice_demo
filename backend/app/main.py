from __future__ import annotations

import uuid
from datetime import datetime
from typing import Dict

from fastapi import FastAPI, HTTPException

from .schemas import (
    DeviceHeartbeat,
    DeviceList,
    DeviceState,
    EmotionInferRequest,
    EmotionLabel,
    EmotionResult,
    VoiceSynthesizeRequest,
    VoiceSynthesizeResponse,
    VoiceTrainTask,
    VoiceTrainTaskCreate,
)

app = FastAPI(title="Embedded Emotion Voice Backend", version="0.1.0")

DEVICE_STATES: Dict[str, DeviceState] = {}
VOICE_TASKS: Dict[str, VoiceTrainTask] = {}


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "backend"}


@app.post("/v1/device/heartbeat", response_model=DeviceState)
def device_heartbeat(payload: DeviceHeartbeat) -> DeviceState:
    current = DEVICE_STATES.get(payload.device_id)
    state = DeviceState(
        device_id=payload.device_id,
        status=payload.status,
        last_seen=payload.timestamp,
        temperature_c=payload.temperature_c,
        cpu_percent=payload.cpu_percent,
        firmware_version=payload.firmware_version,
        latest_emotion=current.latest_emotion if current else None,
    )
    DEVICE_STATES[payload.device_id] = state
    return state


@app.get("/v1/state", response_model=DeviceList)
def list_state() -> DeviceList:
    return DeviceList(items=list(DEVICE_STATES.values()))


@app.get("/v1/state/{device_id}", response_model=DeviceState)
def get_state(device_id: str) -> DeviceState:
    state = DEVICE_STATES.get(device_id)
    if not state:
        raise HTTPException(status_code=404, detail="device not found")
    return state


@app.post("/v1/emotion/infer", response_model=EmotionResult)
def infer_emotion(payload: EmotionInferRequest) -> EmotionResult:
    if payload.device_id not in DEVICE_STATES:
        raise HTTPException(status_code=404, detail="device not found")

    # 简单融合策略：视觉优先，其次语音，默认 neutral
    selected = payload.visual_hint or payload.audio_hint or EmotionLabel.neutral

    confidence_map = {
        EmotionLabel.happy: 0.86,
        EmotionLabel.sad: 0.79,
        EmotionLabel.neutral: 0.70,
        EmotionLabel.angry: 0.83,
        EmotionLabel.surprised: 0.81,
    }
    result = EmotionResult(
        label=selected,
        confidence=confidence_map[selected],
        trend="stable",
        timestamp=datetime.utcnow(),
    )

    state = DEVICE_STATES[payload.device_id]
    state.latest_emotion = result
    state.last_seen = datetime.utcnow()
    DEVICE_STATES[payload.device_id] = state
    return result


@app.post("/v1/voice/tasks", response_model=VoiceTrainTask)
def create_voice_task(payload: VoiceTrainTaskCreate) -> VoiceTrainTask:
    now = datetime.utcnow()
    task = VoiceTrainTask(
        task_id=str(uuid.uuid4()),
        user_id=payload.user_id,
        dataset_uri=payload.dataset_uri,
        model_name=payload.model_name,
        status="queued",
        created_at=now,
        updated_at=now,
    )
    VOICE_TASKS[task.task_id] = task
    return task


@app.get("/v1/voice/tasks/{task_id}", response_model=VoiceTrainTask)
def get_voice_task(task_id: str) -> VoiceTrainTask:
    task = VOICE_TASKS.get(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="task not found")
    return task


@app.post("/v1/voice/synthesize", response_model=VoiceSynthesizeResponse)
def synthesize_voice(payload: VoiceSynthesizeRequest) -> VoiceSynthesizeResponse:
    safe_name = payload.model_name.replace(" ", "_")
    fake_uri = f"s3://voice-output/{safe_name}/{uuid.uuid4()}.wav"
    return VoiceSynthesizeResponse(
        model_name=payload.model_name,
        text=payload.text,
        audio_uri=fake_uri,
    )
