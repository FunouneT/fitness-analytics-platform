from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True, slots=True)
class FitnessReading:
    user_id: int
    timestamp: datetime
    heart_rate: int
    workout_id: int
    calories: int
    steps: int
    sleeping: bool

@dataclass(frozen=True, slots=True)
class User:
    user_id: int
    name: str
    gender: str
    height: int
    weight: int