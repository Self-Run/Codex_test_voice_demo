from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class EmotionLabel(str, Enum):
    happy = "happy"
    sad = "sad"
    neutral = "neutral"
    angry = "angry"
    surprised = "surprised"


class DeviceHeartbeat(BaseModel):
    device_id: str = Field(min_length=1)
    status: str = Field(default="online")
    temperature_c: Optional[float] = None
    cpu_percent: Optional[float] = None
    firmware_version: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class DeviceState(BaseModel):
    device_id: str
    status: str
    last_seen: datetime
    temperature_c: Optional[float] = None
    cpu_percent: Optional[float] = None
    firmware_version: Optional[str] = None
    latest_emotion: Optional["EmotionResult"] = None


class EmotionInferRequest(BaseModel):
    device_id: str = Field(min_length=1)
    visual_hint: Optional[EmotionLabel] = None
    audio_hint: Optional[EmotionLabel] = None


class EmotionResult(BaseModel):
    label: EmotionLabel
    confidence: float = Field(ge=0.0, le=1.0)
    trend: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class VoiceTrainTaskCreate(BaseModel):
    user_id: str = Field(min_length=1)
    dataset_uri: str = Field(min_length=1)
    model_name: str = Field(min_length=1)


class VoiceTrainTask(BaseModel):
    task_id: str
    user_id: str
    dataset_uri: str
    model_name: str
    status: str
    created_at: datetime
    updated_at: datetime


class VoiceSynthesizeRequest(BaseModel):
    model_name: str = Field(min_length=1)
    text: str = Field(min_length=1)


class VoiceSynthesizeResponse(BaseModel):
    model_name: str
    text: str
    audio_uri: str


class ErrorResponse(BaseModel):
    detail: str


class DeviceList(BaseModel):
    items: List[DeviceState]
