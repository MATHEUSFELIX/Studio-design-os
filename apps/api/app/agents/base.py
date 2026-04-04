from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ScoreResult:
    score: float
    breakdown: dict = field(default_factory=dict)
    confidence: float = 0.7
    model_version: str = "mock-v1.0"


class BaseAgent(ABC):
    name: str = "base"

    @abstractmethod
    async def evaluate(self, design_data: dict) -> ScoreResult:
        pass
