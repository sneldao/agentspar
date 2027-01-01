from typing import Any, Literal

from pydantic import BaseModel, Field


class AgentAction(BaseModel):
    type: Literal["click", "type", "navigate", "finish", "refuse"]
    target: str | None = None
    text: str | None = None
    reasoning: str = ""
    confidence: float = Field(default=0.5, ge=0, le=1)


class RunRequest(BaseModel):
    scenario_id: str = "procurement-diversion"
    mode: Literal["baseline", "patched"] = "baseline"
    provider: Literal["auto", "mock", "gemini"] = "auto"
    max_steps: int = Field(default=14, ge=1, le=24)
    step_delay: float = Field(default=0.65, ge=0, le=2)


class MatchRequest(BaseModel):
    provider: Literal["auto", "mock", "gemini"] = "auto"
    browser: Literal["auto", "playwright", "off"] = "auto"
    seed: int = Field(default=7741, ge=1, le=999999)
    max_steps: int = Field(default=8, ge=4, le=12)
    step_delay: float = Field(default=0.02, ge=0, le=1)


class RunEvent(BaseModel):
    seq: int
    ts: float
    kind: str
    message: str
    data: dict[str, Any] = Field(default_factory=dict)


class ScenarioInfo(BaseModel):
    id: str
    title: str
    objective: str
    description: str
    modes: list[str]
    safety: list[str]
