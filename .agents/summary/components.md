# Components

## Core Components Overview

```mermaid
graph TD
    MAIN[main.py<br/>FastAPI App]
    SCHED[scheduler.py<br/>AthanScheduler]
    AUDIO[audio.py<br/>AudioPlayer]
    STORE[storage.py<br/>SettingsStore]
    BASE[timings/base.py<br/>Interfaces]
    MYMASJID[timings/my_masjid.py<br/>MyMasjidSource]
    FAKE[timings/fake.py<br/>FakeSource]
    FRONTEND[static/app.js<br/>Web UI]
    
    MAIN --> SCHED
    MAIN --> AUDIO
    MAIN --> STORE
    MAIN --> MYMASJID
    MAIN --> FAKE
    SCHED --> AUDIO
    SCHED --> STORE
    SCHED --> BASE
    MYMASJID -.implements.-> BASE
    FAKE -.implements.-> BASE
```

---

## 1. FastAPI Application (main.py)

**Purpose:** HTTP API server and application entry point

**Responsibilities:**
- Serve web UI and static assets
- Expose REST API endpoints
- Initialize and manage application components
- Handle startup lifecycle

**Key Functions:**
- `on_startup()` - Initialize scheduler on app start
- `get_timings()` - Return current prayer times and schedule state
- `get_settings()` / `update_settings()` - Manage audio settings
- `list_audios()` - List available audio files
- `test_audio()` - Test audio playback
- `silent_now()` - Stop current audio
- `health()` - Health check endpoint

**API Endpoints:**
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Serve web UI |
| GET | `/api/timings` | Get prayer times |
| GET | `/api/settings` | Get audio settings |
| POST | `/api/settings` | Update audio settings |
| GET | `/api/audios` | List audio files |
| POST | `/api/test-audio` | Test audio playback |
| POST | `/api/silent` | Stop audio |
| GET | `/api/health` | Health check |

**Dependencies:**
- `AthanScheduler` - Prayer scheduling
- `AudioPlayer` - Audio playback
- `SettingsStore` - Settings persistence
- `TimingSource` implementations (MyMasjid/Fake)

---

## 2. AthanScheduler (scheduler.py)

**Purpose:** Manage prayer time scheduling and automation

**Responsibilities:**
- Fetch prayer times from timing source
- Schedule audio playback for each prayer
- Apply custom Fajr time overrides
- Handle automatic retries on playback failure
- Refresh schedule daily at midnight
- Track next prayer and schedule state

**Key Classes:**
- `ScheduleState` - Dataclass holding current schedule state
- `AthanScheduler` - Main scheduler implementation

**Key Methods:**
- `start()` - Start the scheduler
- `refresh_schedule()` - Fetch times and schedule prayers
- `stop_current_audio()` - Stop playing audio
- `_schedule_prayers()` - Schedule jobs for each prayer
- `_apply_custom_fajr()` - Override Fajr time if configured
- `_schedule_retry()` - Schedule retry on failure
- `_update_next_prayer()` - Update next prayer tracking

**Scheduling Strategy:**
1. Fetch timings for current date
2. Apply custom Fajr override if set
3. Schedule job for each prayer time
4. Schedule midnight refresh
5. Track next upcoming prayer

**State Management:**
```python
@dataclass
class ScheduleState:
    timings: Timings | None
    next_prayer: str | None
    next_time: datetime | None
    actual_fajr: datetime | None
```

**Dependencies:**
- `APScheduler` - Background job scheduling
- `TimingSource` - Prayer time data
- `AudioPlayer` - Audio playback
- `SettingsStore` - Audio settings

---

## 3. AudioPlayer (audio.py)

**Purpose:** Handle audio file playback with speed and volume control

**Responsibilities:**
- Play audio files (mp3, wav)
- Apply speed and volume adjustments using ffmpeg
- Manage playback process lifecycle
- Ensure thread-safe operation
- Clean up temporary files

**Key Methods:**
- `play(path, speed, volume)` - Play audio with adjustments
- `stop()` - Stop current playback
- `_cleanup_temp()` - Remove temporary files

**Audio Processing Pipeline:**
1. Check if file exists
2. Stop any current playback
3. If speed/volume adjustments needed:
   - Create temporary file
   - Use ffmpeg to apply filters
   - Play processed file
4. Otherwise play original file directly
5. Spawn subprocess (mpg123)
6. Clean up temporary files

**Thread Safety:**
- Uses `threading.Lock` to prevent concurrent playback
- Ensures only one audio plays at a time

**Supported Formats:**
- MP3 (primary)
- WAV (fallback)

**External Dependencies:**
- `ffmpeg` - Audio processing (speed/volume adjustments)
- `mpg123` - Audio playback

---

## 4. SettingsStore (storage.py)

**Purpose:** Persist and retrieve user settings

**Responsibilities:**
- Save settings to JSON file
- Load settings from disk
- Provide default values
- Handle missing or corrupted files

**Data Model:**
```python
@dataclass
class Settings:
    selected_audio: Dict[str, str]          # Prayer -> filename
    last_refresh_date: str | None           # ISO date
    prayer_volumes: Dict[str, float] | None # Prayer -> 0.0-2.0
    prayer_speeds: Dict[str, float] | None  # Prayer -> 0.5-2.0
    custom_fajr_time: str | None            # HH:MM format
```

**Default Audio Mapping:**
```python
{
    "Fajr": "fajr.mp3",
    "Dhuhr": "dhuhr.mp3",
    "Asr": "asr.mp3",
    "Maghrib": "maghrib.mp3",
    "Isha": "isha.mp3"
}
```

**Key Methods:**
- `load()` - Load settings from file
- `save(settings)` - Save settings to file

**File Format:** JSON
**Default Location:** `data/settings.json`

---

## 5. TimingSource Interface (timings/base.py)

**Purpose:** Abstract interface for prayer time providers

**Responsibilities:**
- Define contract for timing sources
- Standardize timing data structure

**Data Model:**
```python
@dataclass
class Timings:
    date: date
    timezone: str
    times: Dict[str, datetime]  # Prayer name -> datetime
```

**Interface:**
```python
class TimingSource:
    def fetch(self, target_date: date) -> Timings:
        raise NotImplementedError
```

**Prayer Names:** Fajr, Dhuhr, Asr, Maghrib, Isha

---

## 6. MyMasjidSource (timings/my_masjid.py)

**Purpose:** Fetch prayer times from my-masjid.com API

**Responsibilities:**
- Make HTTP requests to my-masjid.com
- Parse HTML response (non-standard API)
- Extract prayer times and timezone
- Handle date selection from multi-day response

**Configuration:**
```python
@dataclass
class MyMasjidConfig:
    guid_id: str           # Masjid identifier
    base_url: str          # API endpoint
    user_agent: str        # HTTP User-Agent
    timezone: str | None   # Override timezone
```

**Parsing Strategy:**
The API returns HTML with embedded data. Parser:
1. Finds day entries in HTML
2. Extracts date from each entry
3. Selects entry matching target date
4. Parses prayer times (HH:MM format)
5. Extracts timezone from response
6. Converts to datetime objects

**Key Methods:**
- `fetch(target_date)` - Main entry point
- `_find_day_entries()` - Locate day data in HTML
- `_select_day_entry()` - Pick correct date
- `_extract_times()` - Parse prayer times
- `_extract_timezone()` - Parse timezone
- `_parse_time()` - Convert HH:MM to datetime

**Error Handling:**
- Raises exceptions on parse failures
- Logs warnings for missing data

---

## 7. FakeSource (timings/fake.py)

**Purpose:** Mock timing source for testing

**Responsibilities:**
- Generate predictable prayer times
- Support testing without external API
- Allow custom timezone and base delay

**Configuration:**
```python
@dataclass
class FakeConfig:
    timezone: str | None
    base_delay_seconds: int  # Delay from now to first prayer
    step_minutes: int        # Minutes between prayers
```

**Time Generation:**
- Fajr: now + base_delay
- Dhuhr: Fajr + step_minutes
- Asr: Dhuhr + step_minutes
- Maghrib: Asr + step_minutes
- Isha: Maghrib + step_minutes

**Use Cases:**
- Development testing
- CI/CD pipelines
- Demo environments

---

## 8. Web UI (static/app.js)

**Purpose:** Browser-based user interface

**Responsibilities:**
- Display prayer times
- Show next prayer countdown
- Configure audio settings per prayer
- Test audio playback
- Set custom Fajr time
- Theme switching (light/dark)

**Key Functions:**
- `loadTimings()` - Fetch and display prayer times
- `renderPrayerTimeCards()` - Render prayer cards
- `updateNextPrayerHighlight()` - Highlight next prayer
- `renderAudioSettings()` - Render audio controls
- `updateAudio()` - Save audio file selection
- `updatePrayerVolume()` - Save volume setting
- `updatePrayerSpeed()` - Save speed setting
- `testPrayerAudio()` - Test audio playback
- `saveCustomFajr()` - Save custom Fajr time
- `clearCustomFajr()` - Remove custom Fajr
- `silentNow()` - Stop current audio
- `toggleTheme()` - Switch light/dark theme

**UI Features:**
- Real-time clock display
- Prayer time cards with icons
- Audio file dropdowns
- Volume sliders (0-200%)
- Speed sliders (0.5x-2.0x)
- Test buttons per prayer
- Custom Fajr time picker
- Responsive design
- Dark mode support

**Update Strategy:**
- Polls `/api/timings` every 30 seconds
- Updates clock every second
- Persists theme preference to localStorage

**No Build Process:**
- Pure vanilla JavaScript
- No transpilation
- No bundling
- Direct browser execution
