from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, tzinfo
from typing import Dict

from .base import Timings, TimingSource


@dataclass
class FakeConfig:
    base_delay_seconds: int = 10
    step_minutes: int = 1
    timezone: tzinfo | None = None


class FakeSource(TimingSource):
    def __init__(self, config: FakeConfig) -> None:
        self.config = config

    def fetch(self, target_date: date) -> Timings:
        now = datetime.now(self.config.timezone).replace(microsecond=0)
        start = now + timedelta(seconds=self.config.base_delay_seconds)
        step = timedelta(minutes=self.config.step_minutes)
        times: Dict[str, datetime] = {
            "Fajr": start,
            "Dhuhr": start + step,
            "Asr": start + step * 2,
            "Maghrib": start + step * 3,
            "Isha": start + step * 4,
            "Sunrise": start + step * 5,
        }
        tzname = now.tzinfo.tzname(now) if now.tzinfo else "local"
        return Timings(date=target_date, timezone=str(tzname), times=times)
