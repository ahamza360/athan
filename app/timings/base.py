from dataclasses import dataclass
from datetime import date, datetime
from typing import Dict


@dataclass
class Timings:
    date: date
    timezone: str
    times: Dict[str, datetime]


class TimingSource:
    def fetch(self, target_date: date) -> Timings:
        raise NotImplementedError
