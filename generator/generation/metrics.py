import random
from datetime import datetime
from dataclasses import dataclass
from abc import ABC, abstractmethod
from noise import pnoise1

# Набор внутренних параметров для каждого пользователя
@dataclass(frozen=True, slots=True)
class FitnessProfile:
    resting_hr: float # чсс в покое
    rest_multiplier: float # множитель для расчёта чсс
    workout_multiplier: float # множитель для расчёта чсс
    preferred_workout_type_id: int # предпочтительный тип тренировки
    preferred_type_adherence: float # как часто выбирается предпочтительный тип тренировки


# Контекст для генерации сначала чсс, затем, добавив полученное значение в контекст,
# генерируется тип тренировки, затем, добавив полученное значение в контекст,
# генерируются калории, шаги
@dataclass(frozen=True, slots=True)
class ReadingContext:
    at: datetime
    hr: int
    workout_id: int

# пока не используется
def _clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))

# Абстракция для sample'ров
class MetricSampler(ABC):
    @abstractmethod
    def sample(self, context: ReadingContext, rng: random.Random) -> int: ...

# Генерация чсс: за основу берётся шум перлина, если шум > 0, то чсс высокий - тренировка
# Если шум < 0, то чсс низкий - покой
# Шум перлина взят, чтобы не было резких скачков чсс и частых переключений тренировка / покой
class HeartRateSampler(MetricSampler):

    def __init__(
            self,
            profile: FitnessProfile,
            started_at: datetime,
            noise_frequency: float = 1 / 300,
    ) -> None:
        self._profile = profile
        self._started_at = started_at
        self._noise_frequency = noise_frequency

    def sample(self, ctx: ReadingContext, rng: random.Random) -> int:
        elapsed = (ctx.at - self._started_at).total_seconds()

        raw = pnoise1(
            elapsed * self._noise_frequency,
            octaves=2,
            repeat=1024,
            base=rng.randint(1, 10000),
        )
        return int(self._profile.resting_hr + raw * self._profile.rest_multiplier if raw <= 0 else
                   self._profile.resting_hr + raw * self._profile.workout_multiplier)

# Аналогично генерация типа тренировки
class WorkoutSampler(MetricSampler):
    def __init__(self, profile: FitnessProfile) -> None:
        self._profile = profile

    # Временная заглушка с упрощённой логикой
    def sample(self, ctx: ReadingContext, rng: random.Random) -> int:
        if ctx.hr >= self._profile.resting_hr + 10:
            return self._profile.preferred_workout_type_id
        return 0

# Аналогично генерация калорий за минуту
class CaloriesSampler(MetricSampler):
    def __init__(self, profile: FitnessProfile) -> None:
        self._profile = profile

    # Временная заглушка с упрощённой логикой
    def sample(self, ctx: ReadingContext, rng: random.Random) -> int:
        return int(ctx.hr * 10)

# Аналогично генерация шагов за минуту
class StepsSampler(MetricSampler):
    def __init__(self, profile: FitnessProfile) -> None:
        self._profile = profile

    # Временная заглушка с упрощённой логикой
    def sample(self, ctx: ReadingContext, rng: random.Random) -> int:
        return 50