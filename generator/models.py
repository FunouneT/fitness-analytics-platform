from dataclasses import dataclass
from datetime import datetime

# Справочник fact_reading из стар схемы
@dataclass(frozen=True, slots=True)
class FitnessReading:
    user_id: int
    timestamp: datetime
    heart_rate: int
    workout_id: int
    calories: int
    steps: int
    sleeping: bool

# Справочник dim_user из стар схемы
@dataclass(frozen=True, slots=True)
class User:
    user_id: int
    name: str
    gender: str
    height: int
    weight: int