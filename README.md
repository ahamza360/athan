# Athan Pi

Python-based athan scheduler for Raspberry Pi running in Docker.

## Quick Start
1. Place audio files in `audio/` (mp3 or wav). Suggested names:
   - `fajr.mp3`, `dhuhr.mp3`, `asr.mp3`, `maghrib.mp3`, `isha.mp3`
   - If missing, the app will use `audio/default.wav` as a fallback.
   - `audio/long_test.wav` is included for testing the Silent Now button.
2. Build and run:

```bash
docker compose up --build
```

3. Open the UI from your LAN:

```text
http://<raspberrypi-ip>:8000
```

## Configuration
- `MY_MASJID_GUID`: set in `docker-compose.yml`.
- `MY_MASJID_BASE_URL`: override provider URL if needed.
- `ATHAN_SOURCE`: timing source adapter (currently `my_masjid`).
- `ATHAN_TIMEZONE`: optional IANA timezone override if the API does not provide one.
- Data persists in `data/settings.json`.

## Health
- `GET /api/health` returns status, last refresh date, and next prayer.

## Test Mode
Use the fake timing source to schedule athan at current time + short intervals.

```bash
./run_test.sh
```

Environment overrides:
- `ATHAN_TEST_DELAY_SECONDS` (default 10)
- `ATHAN_TEST_STEP_MINUTES` (default 1)

## Notes
- The timing source is pluggable. If the API schema changes, update `app/timings/my_masjid.py` or add a new adapter.
