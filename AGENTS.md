# AGENTS.md - Athan Pi Developer Guide for AI Assistants

> **Purpose:** This file provides AI assistants with essential context about the Athan Pi codebase to enable effective development assistance. It consolidates key information from detailed documentation in `.agents/summary/`.

---

## Quick Start for AI Assistants

**What is Athan Pi?**  
A prayer time scheduler for Raspberry Pi that automatically plays the call to prayer (Athan) at correct times, with web-based configuration UI.

**Key Facts:**
- **Language:** Python 3.12 (backend), Vanilla JavaScript (frontend)
- **Framework:** FastAPI + Uvicorn
- **Size:** 1,184 LOC, 11 classes, 63 functions
- **Architecture:** Layered with clear separation of concerns
- **Deployment:** Raspberry Pi with systemd service

**When helping with this codebase:**
1. Maintain existing architecture patterns
2. Follow dependency injection approach
3. Use Mermaid for diagrams (never ASCII art)
4. Keep frontend vanilla JS (no build tools)
5. Preserve timezone-aware datetime handling

---

## Project Structure

```
Athan/
├── app/                      # Main application package
│   ├── main.py              # FastAPI app, 9 REST endpoints
│   ├── scheduler.py         # Prayer scheduling (APScheduler)
│   ├── audio.py             # Audio playback (ffmpeg)
│   ├── storage.py           # Settings persistence (JSON)
│   ├── static/              # Frontend assets
│   │   ├── index.html       # Web UI
│   │   └── app.js           # 18 JS functions
│   └── timings/             # Timing source implementations
│       ├── base.py          # Abstract interfaces
│       ├── my_masjid.py     # my-masjid.com API integration
│       └── fake.py          # Test/mock source
├── audio/                   # Audio files (.mp3, .wav)
├── data/                    # Runtime data (settings.json)
├── .agents/summary/         # Detailed documentation
├── run.sh                   # Development launcher
├── ctl.sh                   # Service control
├── deploy.sh                # Deployment script
└── requirements.txt         # Python dependencies
```

---

## Architecture Overview

### Layered Architecture

```mermaid
graph TB
    subgraph "Presentation Layer"
        UI[Web UI<br/>HTML/JS]
    end
    
    subgraph "API Layer"
        FASTAPI[FastAPI<br/>9 Endpoints]
    end
    
    subgraph "Business Logic"
        SCHED[AthanScheduler]
        AUDIO[AudioPlayer]
    end
    
    subgraph "Data Layer"
        STORE[SettingsStore]
        TIMING[TimingSource]
    end
    
    subgraph "External Services"
        MASJID[my-masjid.com]
        FFMPEG[ffmpeg]
    end
    
    UI --> FASTAPI
    FASTAPI --> SCHED
    FASTAPI --> AUDIO
    FASTAPI --> STORE
    SCHED --> TIMING
    SCHED --> AUDIO
    TIMING --> MASJID
    AUDIO --> FFMPEG
```

### Data Flow
**Prayer Time Scheduling:**  
MyMasjid API → TimingSource → Scheduler → AudioPlayer → Speaker

**Settings Management:**  
Web UI → FastAPI → SettingsStore → JSON File

---

## Core Components

### 1. AthanScheduler (`app/scheduler.py`)
**Purpose:** Manage prayer time scheduling and automation

**Key Responsibilities:**
- Fetch prayer times from timing source
- Schedule audio playback for each prayer
- Apply custom Fajr time overrides
- Handle automatic retries on failure
- Refresh schedule daily at midnight

**Key Methods:**
```python
def start() -> None
    # Start scheduler and schedule initial prayers

def refresh_schedule() -> None
    # Fetch new timings and reschedule prayers

def stop_current_audio() -> None
    # Stop currently playing audio

def get_state() -> ScheduleState
    # Get current schedule state
```

**Dependencies:** APScheduler, TimingSource, AudioPlayer, SettingsStore

---

### 2. AudioPlayer (`app/audio.py`)
**Purpose:** Handle audio playback with speed/volume control

**Key Responsibilities:**
- Play audio files (mp3, wav)
- Apply speed and volume adjustments using ffmpeg
- Manage playback process lifecycle
- Thread-safe operation

**Key Methods:**
```python
def play(path: Path, speed: float = 1.0, volume: float = 1.0) -> None
    # Play audio with adjustments

def stop() -> None
    # Stop current playback
```

**Audio Processing:**
- Speed adjustments: Processed once with ffmpeg, cached in `audio/.processed/`
- Volume adjustments: Applied natively by mpg123 in real-time (no caching)
- Thread safety: Uses `threading.Lock`

---

### 3. SettingsStore (`app/storage.py`)
**Purpose:** Persist and retrieve user settings

**Data Model:**
```python
@dataclass
class Settings:
    selected_audio: Dict[str, str]          # Prayer -> filename
    last_refresh_date: str | None
    prayer_volumes: Dict[str, float] | None # 0.0-2.0
    prayer_speeds: Dict[str, float] | None  # 0.5-2.0
    custom_fajr_time: str | None            # HH:MM
```

**Storage:** JSON file at `data/settings.json`

---

### 4. TimingSource Interface (`app/timings/base.py`)
**Purpose:** Abstract interface for prayer time providers

**Interface:**
```python
class TimingSource:
    def fetch(self, target_date: date) -> Timings:
        raise NotImplementedError

@dataclass
class Timings:
    date: date
    timezone: str
    times: Dict[str, datetime]  # Prayer -> datetime
```

**Implementations:**
- `MyMasjidSource` - Fetches from my-masjid.com API
- `FakeSource` - Generates test data

---

### 5. FastAPI Application (`app/main.py`)
**Purpose:** HTTP API server and application entry point

**API Endpoints:**
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Serve web UI |
| GET | `/api/timings` | Get prayer times & schedule state |
| GET | `/api/settings` | Get audio settings |
| POST | `/api/settings` | Update audio settings |
| GET | `/api/audios` | List available audio files |
| POST | `/api/test-audio` | Test audio playback |
| POST | `/api/silent` | Stop current audio |
| GET | `/api/health` | Health check |

---

### 6. Web UI (`app/static/app.js`)
**Purpose:** Browser-based user interface

**Key Features:**
- Display prayer times with icons
- Show next prayer countdown
- Configure audio per prayer (file, volume, speed)
- Test audio playback
- Set custom Fajr time
- Theme switching (light/dark)

**Technology:** Vanilla JavaScript (no build tools)

**Update Strategy:**
- Clock: Every 1 second
- Prayer times: Every 30 seconds
- Theme: Persisted to localStorage

---

## Key Workflows

### Prayer Time Scheduling
1. Scheduler starts and fetches timings for today
2. Loads settings (including custom Fajr if set)
3. Overrides Fajr time if custom time configured
4. Schedules APScheduler job for each prayer
5. Updates next prayer tracking
6. Schedules midnight refresh

### Audio Playback
1. Prayer time arrives, APScheduler triggers job
2. Scheduler loads settings for prayer
3. Gets audio file, volume, speed
4. Calls `AudioPlayer.play()`
5. AudioPlayer stops any current playback
6. If speed adjustment needed:
   - Check if cached processed file exists
   - If not: Process with ffmpeg and cache to `audio/.processed/`
   - Use cached file for playback
7. Apply volume natively with mpg123 (no preprocessing)
8. Play audio
9. On failure: Schedules retry in 30 seconds

### Custom Fajr Override
1. User sets custom Fajr time (HH:MM) in UI
2. Frontend saves to settings via POST `/api/settings`
3. Backend triggers schedule refresh
4. Scheduler fetches timings and replaces Fajr time
5. Stores original Fajr for display purposes
6. Reschedules all prayer jobs

### Midnight Refresh
1. APScheduler triggers midnight job
2. Clears existing prayer jobs
3. Fetches timings for new date
4. Applies custom Fajr if set
5. Schedules new prayer jobs
6. Updates last refresh date

---

## Development Patterns

### Dependency Injection
Components receive dependencies via constructor:
```python
scheduler = AthanScheduler(
    source=timing_source,
    settings_store=settings_store,
    audio_dir=AUDIO_DIR,
    audio_player=audio_player,
    timezone_override=TIMEZONE
)
```

### Configuration via Environment
All config externalized through environment variables:
- `MY_MASJID_GUID` - Masjid identifier
- `ATHAN_TIMEZONE` - IANA timezone (default: Europe/Stockholm)
- `ATHAN_DATA_DIR` - Data directory (default: /app/data)
- `ATHAN_AUDIO_DIR` - Audio directory (default: /app/audio)
- `ATHAN_SOURCE` - Timing source: "my_masjid" or "fake"

### Error Handling
- **Graceful Degradation:** Falls back to default audio if specific file missing
- **Retry Logic:** Automatic retry for failed playback (30s delay)
- **Logging:** Comprehensive logging at INFO level

---

## Common Development Tasks

### Adding a New API Endpoint
1. Add route handler in `app/main.py`
2. Use existing patterns (dependency injection)
3. Return JSON responses
4. Update `interfaces.md` documentation

### Modifying Prayer Scheduling Logic
1. Edit `app/scheduler.py`
2. Maintain APScheduler job management
3. Preserve timezone-aware datetime handling
4. Test with `FakeSource` before deploying

### Adding Frontend Features
1. Edit `app/static/app.js`
2. Keep vanilla JS (no build tools)
3. Follow existing patterns (fetchJson, async/await)
4. Update UI in `app/static/index.html`

### Adding a New Timing Source
1. Create new file in `app/timings/`
2. Implement `TimingSource` interface
3. Return `Timings` object with timezone-aware datetimes
4. Add configuration dataclass
5. Update `main.py` to support new source

---

## Testing

### Development Testing
```bash
# Use FakeSource for rapid testing
export ATHAN_SOURCE=fake
export ATHAN_TEST_DELAY_SECONDS=10
export ATHAN_TEST_STEP_MINUTES=1
./run.sh
```

### Manual Testing
- Test audio: Use `/api/test-audio` endpoint
- Test scheduling: Use FakeSource with short delays
- Test UI: Access `http://localhost:8000`

### No Automated Tests
Currently no test suite. Testing relies on:
- FakeSource for timing simulation
- Manual testing via web UI
- Test audio endpoint

---

## Deployment

### Development
```bash
./run.sh  # Starts Uvicorn with reload
```

### Production (Raspberry Pi)
```bash
# Deploy from dev machine
./deploy.sh pi@raspberrypi.local

# On Raspberry Pi
cd ~/athan
./ctl.sh install  # Create systemd service
./ctl.sh start    # Start service
./ctl.sh status   # Check status
./ctl.sh logs     # View logs
```

### Service Management
- `./ctl.sh start` - Start service
- `./ctl.sh stop` - Stop service
- `./ctl.sh restart` - Restart service
- `./ctl.sh status` - Check status
- `./ctl.sh logs` - View logs
- `./ctl.sh install` - Install systemd service
- `./ctl.sh uninstall` - Remove service

---

## Dependencies

### Python (Production)
- **FastAPI** (0.112.2) - Web framework
- **Uvicorn** (0.30.6) - ASGI server
- **APScheduler** (3.10.4) - Job scheduling
- **Requests** (2.32.3) - HTTP client
- **python-dateutil** (2.9.0) - Date/time utilities

### System
- **ffmpeg** - Audio processing (speed adjustments only)
- **mpg123** - Audio playback (with native volume control)
- **systemd** - Service management (production)
- **Python 3.12+** - Required for modern type hints

### Frontend
- **Vanilla JavaScript** - No dependencies
- **Tailwind CSS** - Loaded from CDN

---

## Important Constants

### Prayer Names
```python
PRAYERS = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]
```

### Default Audio Mapping
```python
DEFAULT_AUDIO = {
    "Fajr": "fajr.mp3",
    "Dhuhr": "dhuhr.mp3",
    "Asr": "asr.mp3",
    "Maghrib": "maghrib.mp3",
    "Isha": "isha.mp3",
}
```

### Validation Rules
- **Volume:** 0.0 - 2.0 (default: 1.0)
- **Speed:** 0.5 - 2.0 (default: 1.0)
- **Custom Fajr:** HH:MM format (24-hour)
- **Audio Files:** .mp3 or .wav in `audio/` directory

---

## Troubleshooting

### Audio Not Playing
- Check audio file exists in `audio/` directory
- Verify ffmpeg and mpg123 are installed: `which ffmpeg mpg123`
- Check logs: `./ctl.sh logs`
- Test manually: `mpg123 audio/fajr.mp3`
- Check audio output: `aplay -l` (list audio devices)

### Schedule Not Updating
- Check MyMasjid API connectivity
- Verify `MY_MASJID_GUID` is correct
- Check timezone setting: `ATHAN_TIMEZONE`
- Force refresh: Restart service

### Service Won't Start
- Check Python version: `python3 --version` (need 3.12+)
- Verify dependencies: `pip list`
- Check permissions on data directory
- Review logs: `./ctl.sh logs`

---

## Code Style Guidelines

### Python
- Use type hints (Python 3.12+ syntax: `str | None`)
- Use dataclasses for data models
- Follow dependency injection pattern
- Use timezone-aware datetimes
- Log at appropriate levels

### JavaScript
- Use modern ES6+ syntax
- Use async/await for API calls
- Keep functions small and focused
- No build tools or transpilation

### General
- Use Mermaid for diagrams
- Document public interfaces
- Keep configuration in environment variables
- Maintain separation of concerns

---

## Security Considerations

### Current Design
- **No Authentication:** Designed for trusted local network
- **No HTTPS:** Local deployment assumption
- **No Input Validation:** Minimal attack surface

### Deployment Recommendations
- Deploy on private network only
- Use firewall to restrict access
- Consider reverse proxy with auth for internet exposure
- Validate audio file paths to prevent directory traversal

---

## Future Enhancement Ideas

### Potential Features
- Multiple masjid support
- Prayer time adjustments (offsets)
- Notification system (email, SMS)
- Mobile app
- Docker deployment
- Database instead of JSON
- User authentication
- Multiple audio tracks per prayer

### Architecture Improvements
- Add automated tests
- Implement caching layer
- Add health monitoring
- Improve error recovery
- Add metrics/observability

---

## Additional Documentation

Detailed documentation available in `.agents/summary/`:
- `index.md` - Documentation index and navigation
- `architecture.md` - System design and patterns
- `components.md` - Detailed component descriptions
- `interfaces.md` - API specifications
- `data_models.md` - Data structures and schemas
- `workflows.md` - Process flows and sequences
- `dependencies.md` - Dependency details
- `review_notes.md` - Documentation quality assessment

---

## Quick Reference Commands

```bash
# Development
./run.sh                    # Start dev server
./run_test.sh               # Start with FakeSource

# Deployment
./deploy.sh pi@host         # Deploy to Raspberry Pi

# Service Management
./ctl.sh install            # Install systemd service
./ctl.sh start              # Start service
./ctl.sh stop               # Stop service
./ctl.sh restart            # Restart service
./ctl.sh status             # Check status
./ctl.sh logs               # View logs
./ctl.sh uninstall          # Remove service

# Testing
curl http://localhost:8000/api/health
curl http://localhost:8000/api/timings
curl -X POST http://localhost:8000/api/test-audio \
  -H "Content-Type: application/json" \
  -d '{"prayer": "Fajr"}'
```

---

## Contact & Contribution

This is a personal project for Raspberry Pi prayer time automation. When contributing:
1. Maintain existing architecture patterns
2. Test with FakeSource before deploying
3. Update documentation for significant changes
4. Follow code style guidelines
5. Consider backward compatibility

---

**Last Updated:** 2026-02-07  
**Documentation Version:** 1.0  
**Codebase Version:** Current
