# Athan Pi App — Design Spec

Date: 2026-02-03

## Goal
A Dockerized Python service for Raspberry Pi that fetches daily salah timings (plus sunrise) from a configurable data source, schedules 5 athan audio plays each day, and exposes a mobile-friendly LAN web UI for status and control.

## Requirements

### Timing
- Use the provided API timings as the source of truth (including timezone).
- Refresh timings once per day.
- Schedule 5 daily athan events: Fajr, Dhuhr, Asr, Maghrib, Isha.
- Display Sunrise time in UI (no athan at Sunrise).

### Audio
- Default bundled audio set (mp3 + wav supported).
- Per-salah audio selection.
- Play full file for each athan (no auto-stop).
- "Silent Now" stops current playback only; does not pause future athan.
- Output audio via USB speaker.
- If per-salah files are missing, fall back to `audio/default.wav` placeholder.

### Web UI
- Mobile-friendly responsive UI.
- Show today’s timings and next athan.
- Controls:
  - Per-salah audio selector.
  - "Silent Now" button.
- No auth required (open LAN UI).

### Flexibility
- Pluggable timing source adapter so switching providers does not affect scheduler/UI/audio.
- Persist settings in a mounted volume (`data/settings.json`).

### Docker/RPi
- ARM64 compatible image.
- Container access to ALSA device (`/dev/snd`).

## Architecture

### Modules
- `app/timings/base.py`: `TimingSource` interface.
- `app/timings/my_masjid.py`: Current API adapter.
- `app/scheduler.py`: Schedules daily athan jobs; refreshes timings daily.
- `app/audio.py`: Audio playback abstraction (mpg123/aplay).
- `app/storage.py`: JSON settings persistence.
- `app/main.py`: FastAPI app + background scheduler.
- `app/static/`: Mobile-first UI.

### Data Flow
1. Startup:
   - Load settings.
   - Fetch timings for today.
   - Schedule 5 jobs.
2. Daily refresh (once per day in API timezone):
   - Fetch new timings.
   - Reschedule jobs.
3. UI:
   - Fetch timings/status from API endpoints.
   - Update per-salah audio selection.
   - "Silent Now" stops current playback process.

### Storage
- `data/settings.json`:
  - `selected_audio`: mapping of salah -> audio file name
  - `last_refresh_date`: ISO date
- `data/timings.json` (cache):
  - `date`, `timezone`, `times`

## APIs
- `GET /api/timings`: today’s timings + next athan.
- `GET /api/settings`: current settings.
- `POST /api/settings`: update per-salah audio.
- `POST /api/silent`: stop current playback.
- `GET /api/audios`: list available audio files.
- `GET /api/health`: status + last refresh + next prayer.

## Notes
- Timing adapter includes flexible parsing and fallbacks to reduce coupling to provider schema.
- Audio playback uses system tools to keep container lightweight.
