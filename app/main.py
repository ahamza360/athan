from __future__ import annotations

import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Dict

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .audio import AudioPlayer
from .scheduler import AthanScheduler, PRAYERS
from .storage import SettingsStore
from .timings.fake import FakeConfig, FakeSource
from .timings.my_masjid import MyMasjidConfig, MyMasjidSource

logging.basicConfig(level=os.environ.get("ATHAN_LOG_LEVEL", "INFO"))

DATA_DIR = Path(os.environ.get("ATHAN_DATA_DIR", "/app/data"))
AUDIO_DIR = Path(os.environ.get("ATHAN_AUDIO_DIR", "/app/audio"))
GUID_ID = os.environ.get("MY_MASJID_GUID", "d244c0ab-cf71-40f3-a1a0-7040689051a6")
BASE_URL = os.environ.get(
    "MY_MASJID_BASE_URL",
    "https://time.my-masjid.com/api/TimingsInfoScreen/OneWeekMultiSalahTimings",
)
USER_AGENT = os.environ.get("ATHAN_USER_AGENT", "AthanPi/1.0")
SOURCE = os.environ.get("ATHAN_SOURCE", "my_masjid")
TIMEZONE = os.environ.get("ATHAN_TIMEZONE")
TEST_BASE_DELAY = int(os.environ.get("ATHAN_TEST_DELAY_SECONDS", "10"))
TEST_STEP_MINUTES = int(os.environ.get("ATHAN_TEST_STEP_MINUTES", "1"))

app = FastAPI(title="Athan Pi")
app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")

settings_store = SettingsStore(DATA_DIR / "settings.json")
audio_player = AudioPlayer()

if SOURCE == "my_masjid":
    source = MyMasjidSource(
        MyMasjidConfig(guid_id=GUID_ID, base_url=BASE_URL, user_agent=USER_AGENT, timezone=TIMEZONE)
    )
elif SOURCE == "fake":
    tzinfo = None
    if TIMEZONE:
        try:
            from zoneinfo import ZoneInfo

            tzinfo = ZoneInfo(TIMEZONE)
        except Exception:
            tzinfo = None
    source = FakeSource(
        FakeConfig(
            base_delay_seconds=TEST_BASE_DELAY, step_minutes=TEST_STEP_MINUTES, timezone=tzinfo
        )
    )
else:
    raise RuntimeError(f"Unsupported ATHAN_SOURCE: {SOURCE}")
scheduler = AthanScheduler(source, settings_store, AUDIO_DIR, audio_player, timezone_override=TIMEZONE)


@app.on_event("startup")
def on_startup() -> None:
    logging.info("Starting Athan Pi")
    scheduler.start()


@app.get("/")
def index() -> FileResponse:
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.get("/api/timings")
def get_timings() -> Dict:
    timings = scheduler.state.timings
    if timings is None:
        return {"status": "loading"}

    any_time = next(iter(timings.times.values()), None)
    tzinfo = any_time.tzinfo if any_time else None
    now = datetime.now(tzinfo)
    next_prayer = None
    next_time = None
    upcoming = [(p, t) for p, t in timings.times.items() if p in PRAYERS and t > now]
    if upcoming:
        next_prayer, next_time = sorted(upcoming, key=lambda x: x[1])[0]

    result = {
        "date": timings.date.isoformat(),
        "timezone": timings.timezone,
        "times": {k: v.isoformat() for k, v in timings.times.items()},
        "next_prayer": next_prayer,
        "next_time": next_time.isoformat() if next_time else None,
    }
    
    # Add actual Fajr if different from scheduled Fajr
    if scheduler.state.actual_fajr:
        result["actual_fajr"] = scheduler.state.actual_fajr.isoformat()
    
    return result


@app.get("/api/health")
def health() -> Dict:
    settings = settings_store.load()
    return {
        "status": "ok",
        "last_refresh_date": settings.last_refresh_date,
        "next_prayer": scheduler.state.next_prayer,
        "next_time": scheduler.state.next_time.isoformat() if scheduler.state.next_time else None,
    }


@app.get("/api/settings")
def get_settings() -> Dict:
    settings = settings_store.load()
    return {
        "selected_audio": settings.selected_audio,
        "prayer_volumes": settings.prayer_volumes or {},
        "prayer_speeds": settings.prayer_speeds or {},
        "custom_fajr_time": settings.custom_fajr_time,
    }


@app.post("/api/settings")
def update_settings(payload: Dict) -> Dict:
    settings = settings_store.load()
    needs_reschedule = False
    
    selected_audio = payload.get("selected_audio")
    if isinstance(selected_audio, dict):
        settings.selected_audio = selected_audio
    
    prayer_volumes = payload.get("prayer_volumes")
    if isinstance(prayer_volumes, dict):
        settings.prayer_volumes = settings.prayer_volumes or {}
        settings.prayer_volumes.update(prayer_volumes)
    
    prayer_speeds = payload.get("prayer_speeds")
    if isinstance(prayer_speeds, dict):
        settings.prayer_speeds = settings.prayer_speeds or {}
        settings.prayer_speeds.update(prayer_speeds)
    
    if "custom_fajr_time" in payload:
        old_custom = settings.custom_fajr_time
        custom_fajr_time = payload.get("custom_fajr_time")
        if custom_fajr_time is None or isinstance(custom_fajr_time, str):
            settings.custom_fajr_time = custom_fajr_time
            if old_custom != custom_fajr_time:
                needs_reschedule = True

    settings_store.save(settings)
    
    # Only refresh schedule if custom Fajr time changed
    if needs_reschedule and scheduler.state.timings:
        scheduler.refresh_schedule()
    
    return {
        "selected_audio": settings.selected_audio,
        "prayer_volumes": settings.prayer_volumes or {},
        "prayer_speeds": settings.prayer_speeds or {},
        "custom_fajr_time": settings.custom_fajr_time,
    }


@app.get("/api/audios")
def list_audios() -> Dict:
    files = []
    if AUDIO_DIR.exists():
        for path in sorted(AUDIO_DIR.iterdir()):
            if path.is_file() and path.suffix.lower() in {".mp3", ".wav"}:
                files.append(path.name)
    return {"files": files}


@app.post("/api/silent")
def silent_now() -> Dict:
    scheduler.stop_current_audio()
    return {"status": "ok"}


@app.post("/api/test-audio")
def test_audio(payload: Dict) -> Dict:
    prayer = payload.get("prayer")
    volume = payload.get("volume", 1.0)
    speed = payload.get("speed", 1.0)
    audio_file = payload.get("audio")
    
    if not audio_file:
        return {"status": "error", "message": "No audio file selected"}
    
    audio_path = AUDIO_DIR / audio_file
    if not audio_path.exists():
        return {"status": "error", "message": "Audio file not found"}
    
    audio_player.play(audio_path, speed, volume)
    return {"status": "ok"}
