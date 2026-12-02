from datetime import datetime
import random

from generator.generation.metrics import FitnessProfile, HeartRateSampler, ReadingContext, CaloriesSampler, \
    StepsSampler, WorkoutSampler
from generator.models import FitnessReading, User

# Определяет по сгенерированным метрикам, спит пользователь или нет
class _IsSleeping:
    def __init__(self, profile: FitnessProfile) -> None:
        self._profile = profile

    # Временная заглушка с упрощённой логикой
    def pick(self,
             ctx: ReadingContext,
             steps: int,
             ) -> bool:
        return steps == 0 and ctx.hr <= self._profile.resting_hr

# Генератор метрик
class FitnessReadingGenerator:
    def __init__(
        self,
        user: User,
        profile: FitnessProfile,
        rng: random.Random,
        started_at: datetime,
    ) -> None:
        self._user = user
        self._rng = rng
        self._hr = HeartRateSampler(profile, started_at)
        self._workout_id = WorkoutSampler(profile)
        self._calories = CaloriesSampler(profile)
        self._steps = StepsSampler(profile)
        self._is_sleeping = _IsSleeping(profile)

    @property
    def user(self) -> User:
        return self._user

    def generate(self, at: datetime) -> FitnessReading:

        rng = self._rng
        ctx = ReadingContext(at=at, hr=0, workout_id=0)
        hr = self._hr.sample(ctx, rng)
        # hr = self._apply_hr_anomaly

        ctx = ReadingContext(at=at, hr=hr, workout_id=0)
        workout_id = self._workout_id.sample(ctx, rng)
        # anomaly???

        ctx = ReadingContext(at=at, hr=hr, workout_id=workout_id)
        calories = self._calories.sample(ctx, rng)
        steps = self._steps.sample(ctx, rng)
        # anomaly???

        sleeping = self._is_sleeping.pick(
            ctx, steps
        )
        # anomaly???

        return FitnessReading(
            user_id=self._user.user_id,
            timestamp=at,
            heart_rate=hr,
            workout_id=workout_id,
            calories=calories,
            steps=steps,
            sleeping=sleeping
        )