from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path
from datetime import date, datetime, time, timedelta, tzinfo
from typing import Dict, Optional

from apscheduler.schedulers.background import BackgroundScheduler

from .audio import AudioPlayer
from .storage import SettingsStore
from .timings.base import Timings, TimingSource


PRAYERS = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]


@dataclass
class ScheduleState:
    timings: Timings | None = None
    next_prayer: str | None = None
    next_time: datetime | None = None
    actual_fajr: datetime | None = None


class AthanScheduler:
    def __init__(
        self,
        source: TimingSource,
        settings_store: SettingsStore,
        audio_dir,
        audio_player: AudioPlayer,
        timezone_override: str | None = None,
    ) -> None:
        self.source = source
        self.settings_store = settings_store
        self.audio_dir = audio_dir
        self.audio_player = audio_player
        self.timezone_override = timezone_override
        self.scheduler = BackgroundScheduler()
        self.state = ScheduleState()

    def start(self) -> None:
        if not self.scheduler.running:
            self.scheduler.start()
        self.refresh_schedule()
    
    def shutdown(self) -> None:
        """Gracefully shutdown the scheduler"""
        logging.info("Shutting down scheduler")
        self.audio_player.stop()
        if self.scheduler.running:
            self.scheduler.shutdown(wait=True)

    def refresh_schedule(self) -> None:
        logging.info("Refreshing schedule")
        self._clear_jobs()  # Clear jobs before fetching to avoid duplicates
        
        settings = self.settings_store.load()
        today = self._today_in_zone()
        try:
            timings = self.source.fetch(today)
        except Exception as exc:
            logging.error("Failed to fetch timings: %s", exc)
            self._schedule_retry()
            return

        # Store actual Fajr before applying custom
        self.state.actual_fajr = timings.times.get("Fajr")

        # Apply custom Fajr time if set
        if settings.custom_fajr_time:
            self._apply_custom_fajr(timings, settings.custom_fajr_time)

        self.state.timings = timings
        self._schedule_prayers(timings, settings.selected_audio, settings.prayer_volumes or {})
        self._schedule_next_refresh(timings)
        self._update_next_prayer(timings)
        settings.last_refresh_date = today.isoformat()
        self.settings_store.save(settings)

    def _apply_custom_fajr(self, timings: Timings, custom_time_str: str) -> None:
        try:
            parts = custom_time_str.split(":")
            if len(parts) != 2:
                logging.error(f"Invalid custom Fajr format '{custom_time_str}': must be HH:MM")
                return
            
            h, m = map(int, parts)
            if not (0 <= h < 24 and 0 <= m < 60):
                logging.error(f"Invalid custom Fajr time '{custom_time_str}': hours must be 0-23, minutes 0-59")
                return
            
            tzinfo = self._get_tzinfo(timings)
            custom_time = datetime.combine(timings.date, time(h, m), tzinfo=tzinfo)
            
            actual_fajr = timings.times.get("Fajr")
            sunrise = timings.times.get("Sunrise")
            
            if not actual_fajr or not sunrise:
                logging.warning("Cannot apply custom Fajr: missing Fajr or Sunrise time")
                return
            
            # Validation: custom time must be between actual Fajr and Sunrise
            if actual_fajr <= custom_time < sunrise:
                logging.info(f"Applying custom Fajr: {custom_time.isoformat()}")
                timings.times["Fajr"] = custom_time
            else:
                logging.warning(f"Custom Fajr {custom_time.isoformat()} is not between actual Fajr {actual_fajr.isoformat()} and Sunrise {sunrise.isoformat()}, using actual Fajr")
        except ValueError as exc:
            logging.error(f"Failed to parse custom Fajr time '{custom_time_str}': {exc}")
        except Exception as exc:
            logging.error(f"Unexpected error applying custom Fajr time '{custom_time_str}': {exc}")

    def _clear_jobs(self) -> None:
        for job in self.scheduler.get_jobs():
            self.scheduler.remove_job(job.id)

    def _schedule_prayers(self, timings: Timings, audio_map: Dict[str, str], prayer_volumes: Dict[str, float]) -> None:
        settings = self.settings_store.load()
        prayer_speeds = settings.prayer_speeds or {}
        default_audio = self._find_default_audio()
        for prayer in PRAYERS:
            run_time = timings.times.get(prayer)
            if not run_time:
                continue
            audio_file = audio_map.get(prayer)
            if not audio_file and not default_audio:
                continue
            audio_path = self.audio_dir / audio_file if audio_file else default_audio
            if audio_path is None or not audio_path.exists():
                audio_path = default_audio
            if audio_path is None:
                continue
            
            prayer_volume = prayer_volumes.get(prayer, 1.0)
            prayer_speed = prayer_speeds.get(prayer, 1.0)
            logging.info("Scheduling %s at %s -> %s (vol: %s, speed: %s)", 
                        prayer, run_time.isoformat(), audio_path, prayer_volume, prayer_speed)
            
            self.scheduler.add_job(
                self.audio_player.play,
                "date",
                run_date=run_time,
                args=[audio_path, prayer_speed, prayer_volume],
                id=f"athan-{prayer}",
                replace_existing=True,
            )

    def _find_default_audio(self) -> Optional[Path]:
        candidate = self.audio_dir / "default.wav"
        if candidate.exists():
            return candidate
        candidate = self.audio_dir / "default.mp3"
        if candidate.exists():
            return candidate
        return None

    def _schedule_next_refresh(self, timings: Timings) -> None:
        tzinfo = self._get_tzinfo(timings)
        refresh_time = datetime.combine(timings.date + timedelta(days=1), time(0, 5), tzinfo=tzinfo)
        self.scheduler.add_job(
            self.refresh_schedule,
            "date",
            run_date=refresh_time,
            id="daily-refresh",
            replace_existing=True,
        )
        self._clear_retry()

    def _update_next_prayer(self, timings: Timings) -> None:
        tzinfo = self._get_tzinfo(timings)
        now = datetime.now(tzinfo)
        upcoming = [(p, t) for p, t in timings.times.items() if p in PRAYERS and t > now]
        if not upcoming:
            self.state.next_prayer = None
            self.state.next_time = None
            return
        prayer, t = sorted(upcoming, key=lambda x: x[1])[0]
        self.state.next_prayer = prayer
        self.state.next_time = t

    def _get_tzinfo(self, timings: Timings) -> tzinfo:
        any_time = next(iter(timings.times.values()), None)
        if any_time is None or any_time.tzinfo is None:
            return datetime.now().astimezone().tzinfo or datetime.now().tzinfo  # type: ignore[return-value]
        return any_time.tzinfo

    def _today_in_zone(self) -> date:
        if not self.timezone_override:
            return date.today()
        try:
            from zoneinfo import ZoneInfo

            return datetime.now(ZoneInfo(self.timezone_override)).date()
        except Exception:
            return date.today()

    def _schedule_retry(self) -> None:
        retry_at = datetime.now().astimezone() + timedelta(minutes=5)
        logging.info("Scheduling retry at %s", retry_at.isoformat())
        self.scheduler.add_job(
            self.refresh_schedule,
            "date",
            run_date=retry_at,
            id="refresh-retry",
            replace_existing=True,
        )

    def _clear_retry(self) -> None:
        job = self.scheduler.get_job("refresh-retry")
        if job:
            self.scheduler.remove_job(job.id)

    def stop_current_audio(self) -> None:
        self.audio_player.stop()
