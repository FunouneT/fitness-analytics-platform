import random
from datetime import datetime
from dataclasses import dataclass
from abc import ABC, abstractmethod
from noise import pnoise1

@dataclass(frozen=True, slots=True)
class FitnessProfile:
    resting_hr: float
    rest_multiplier: float
    workout_multiplier: float
    preferred_workout_type_id: int
    preferred_type_adherence: float

@dataclass(frozen=True, slots=True)
class ReadingContext:
    at: datetime
    hr: int
    workout_id: int

def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))

class MetricSampler(ABC):
    @abstractmethod
    def sample(self, context: ReadingContext, rng: random.Random) -> int: ...


class HeartRateSampler(MetricSampler):

    def __init__(self, profile: FitnessProfile) -> None:
        self._profile = profile

    def sample(self, ctx: ReadingContext, rng: random.Random) -> int:
        raw = pnoise1(ctx.at.timestamp() * 0.05, octaves=2, repeat=1024, base=42)
        #hr_rest = rng.randint(60, 80)
        return int(self._profile.resting_hr + raw * self._profile.rest_multiplier if raw <= 0 else
                   self._profile.resting_hr + raw * self._profile.workout_multiplier)


class WorkoutSampler(MetricSampler):
    def __init__(self, profile: FitnessProfile) -> None:
        self._profile = profile

    # Временная заглушка с упрощённой логикой
    def sample(self, ctx: ReadingContext, rng: random.Random) -> int:
        if ctx.hr >= self._profile.resting_hr + 10:
            return self._profile.preferred_workout_type_id
        return 0


class CaloriesSampler(MetricSampler):
    def __init__(self, profile: FitnessProfile) -> None:
        self._profile = profile

    # Временная заглушка с упрощённой логикой
    def sample(self, ctx: ReadingContext, rng: random.Random) -> int:
        return int(ctx.hr / 100)


class StepsSampler(MetricSampler):
    def __init__(self, profile: FitnessProfile) -> None:
        self._profile = profile

    # Временная заглушка с упрощённой логикой
    def sample(self, ctx: ReadingContext, rng: random.Random) -> int:
        return 50