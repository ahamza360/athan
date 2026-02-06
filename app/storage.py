import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Dict

DEFAULT_AUDIO = {
    "Fajr": "fajr.mp3",
    "Dhuhr": "dhuhr.mp3",
    "Asr": "asr.mp3",
    "Maghrib": "maghrib.mp3",
    "Isha": "isha.mp3",
}


@dataclass
class Settings:
    selected_audio: Dict[str, str]
    last_refresh_date: str | None = None
    prayer_volumes: Dict[str, float] | None = None
    prayer_speeds: Dict[str, float] | None = None
    custom_fajr_time: str | None = None


class SettingsStore:
    def __init__(self, path: Path):
        self.path = path

    def load(self) -> Settings:
        if not self.path.exists():
            return Settings(selected_audio=DEFAULT_AUDIO.copy())
        with self.path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return Settings(
            selected_audio=data.get("selected_audio") or DEFAULT_AUDIO.copy(),
            last_refresh_date=data.get("last_refresh_date"),
            prayer_volumes=data.get("prayer_volumes"),
            prayer_speeds=data.get("prayer_speeds"),
            custom_fajr_time=data.get("custom_fajr_time"),
        )

    def save(self, settings: Settings) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8") as f:
            json.dump(asdict(settings), f, indent=2, sort_keys=True)
