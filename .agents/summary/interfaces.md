# Interfaces and APIs

## REST API

### Base URL
`http://localhost:8000` (default)

### Endpoints

#### GET /
**Purpose:** Serve web UI  
**Response:** HTML page  
**Content-Type:** text/html

---

#### GET /api/timings
**Purpose:** Get current prayer times and schedule state

**Response:**
```json
{
  "date": "2026-02-07",
  "timezone": "Europe/Stockholm",
  "times": {
    "Fajr": "2026-02-07T05:30:00+01:00",
    "Dhuhr": "2026-02-07T12:15:00+01:00",
    "Asr": "2026-02-07T14:45:00+01:00",
    "Maghrib": "2026-02-07T17:30:00+01:00",
    "Isha": "2026-02-07T19:00:00+01:00"
  },
  "next_prayer": "Dhuhr",
  "next_time": "2026-02-07T12:15:00+01:00",
  "actual_fajr": "2026-02-07T05:30:00+01:00",
  "custom_fajr": null
}
```

**Fields:**
- `date` - Date of prayer times (ISO format)
- `timezone` - IANA timezone identifier
- `times` - Prayer times as ISO 8601 datetimes
- `next_prayer` - Name of next upcoming prayer
- `next_time` - Time of next prayer (ISO 8601)
- `actual_fajr` - Original Fajr time before custom override
- `custom_fajr` - Custom Fajr time if set (HH:MM format)

---

#### GET /api/settings
**Purpose:** Get current audio settings

**Response:**
```json
{
  "selected_audio": {
    "Fajr": "fajr.mp3",
    "Dhuhr": "dhuhr.mp3",
    "Asr": "asr.mp3",
    "Maghrib": "maghrib.mp3",
    "Isha": "isha.mp3"
  },
  "prayer_volumes": {
    "Fajr": 1.0,
    "Dhuhr": 1.0,
    "Asr": 1.0,
    "Maghrib": 1.0,
    "Isha": 1.0
  },
  "prayer_speeds": {
    "Fajr": 1.0,
    "Dhuhr": 1.0,
    "Asr": 1.0,
    "Maghrib": 1.0,
    "Isha": 1.0
  },
  "custom_fajr_time": null
}
```

**Fields:**
- `selected_audio` - Audio filename per prayer
- `prayer_volumes` - Volume multiplier (0.0-2.0)
- `prayer_speeds` - Playback speed (0.5-2.0)
- `custom_fajr_time` - Custom Fajr time (HH:MM or null)

---

#### POST /api/settings
**Purpose:** Update audio settings

**Request Body:**
```json
{
  "prayer": "Fajr",
  "audio": "fajr.mp3",
  "volume": 1.5,
  "speed": 1.0,
  "custom_fajr_time": "05:45"
}
```

**Fields (all optional):**
- `prayer` - Prayer name (required if setting audio/volume/speed)
- `audio` - Audio filename
- `volume` - Volume multiplier (0.0-2.0)
- `speed` - Playback speed (0.5-2.0)
- `custom_fajr_time` - Custom Fajr time (HH:MM or null to clear)

**Response:**
```json
{
  "status": "ok",
  "message": "Settings updated",
  "schedule_refreshed": true
}
```

**Side Effects:**
- Saves settings to disk
- Refreshes schedule if custom_fajr_time changed

---

#### GET /api/audios
**Purpose:** List available audio files

**Response:**
```json
{
  "audios": [
    "default.wav",
    "fajr.mp3",
    "dhuhr.mp3",
    "asr.mp3",
    "maghrib.mp3",
    "isha.mp3",
    "athan.mp3"
  ]
}
```

**Filters:** Only .mp3 and .wav files

---

#### POST /api/test-audio
**Purpose:** Test audio playback

**Request Body:**
```json
{
  "prayer": "Fajr"
}
```

**Response:**
```json
{
  "status": "playing",
  "prayer": "Fajr",
  "audio": "fajr.mp3",
  "volume": 1.0,
  "speed": 1.0
}
```

**Behavior:**
- Plays audio with current settings for specified prayer
- Stops any currently playing audio
- Falls back to default.wav if prayer audio not found

---

#### POST /api/silent
**Purpose:** Stop currently playing audio

**Request Body:** None

**Response:**
```json
{
  "status": "stopped"
}
```

---

#### GET /api/health
**Purpose:** Health check endpoint

**Response:**
```json
{
  "status": "healthy",
  "scheduler_running": true,
  "next_prayer": "Dhuhr",
  "next_time": "2026-02-07T12:15:00+01:00"
}
```

---

## Python Interfaces

### TimingSource (Abstract Base Class)

**Location:** `app/timings/base.py`

**Purpose:** Contract for prayer time providers

**Interface:**
```python
class TimingSource:
    def fetch(self, target_date: date) -> Timings:
        """
        Fetch prayer times for the given date.
        
        Args:
            target_date: Date to fetch times for
            
        Returns:
            Timings object with date, timezone, and prayer times
            
        Raises:
            Exception: If fetch fails or data cannot be parsed
        """
        raise NotImplementedError
```

**Data Model:**
```python
@dataclass
class Timings:
    date: date                    # Date of prayer times
    timezone: str                 # IANA timezone identifier
    times: Dict[str, datetime]    # Prayer name -> datetime
```

**Implementations:**
- `MyMasjidSource` - Fetches from my-masjid.com API
- `FakeSource` - Generates test data

**Usage Example:**
```python
from app.timings.my_masjid import MyMasjidSource, MyMasjidConfig
from datetime import date

config = MyMasjidConfig(
    guid_id="d244c0ab-cf71-40f3-a1a0-7040689051a6",
    base_url="https://time.my-masjid.com/api/...",
    user_agent="AthanPi/1.0",
    timezone="Europe/Stockholm"
)
source = MyMasjidSource(config)
timings = source.fetch(date.today())
print(timings.times["Fajr"])
```

---

### Settings Data Model

**Location:** `app/storage.py`

**Purpose:** Structured settings data

**Interface:**
```python
@dataclass
class Settings:
    selected_audio: Dict[str, str]          # Prayer -> filename
    last_refresh_date: str | None = None    # ISO date string
    prayer_volumes: Dict[str, float] | None = None
    prayer_speeds: Dict[str, float] | None = None
    custom_fajr_time: str | None = None     # HH:MM format
```

**Defaults:**
```python
DEFAULT_AUDIO = {
    "Fajr": "fajr.mp3",
    "Dhuhr": "dhuhr.mp3",
    "Asr": "asr.mp3",
    "Maghrib": "maghrib.mp3",
    "Isha": "isha.mp3",
}
```

---

### SettingsStore Interface

**Location:** `app/storage.py`

**Purpose:** Settings persistence

**Interface:**
```python
class SettingsStore:
    def __init__(self, path: Path):
        """Initialize store with file path."""
        
    def load(self) -> Settings:
        """
        Load settings from disk.
        Returns default settings if file doesn't exist.
        """
        
    def save(self, settings: Settings) -> None:
        """
        Save settings to disk.
        Creates parent directories if needed.
        """
```

---

### AudioPlayer Interface

**Location:** `app/audio.py`

**Purpose:** Audio playback control

**Interface:**
```python
class AudioPlayer:
    def __init__(self) -> None:
        """Initialize audio player."""
        
    def play(self, path: Path, speed: float = 1.0, volume: float = 1.0) -> None:
        """
        Play audio file with optional speed and volume adjustments.
        
        Args:
            path: Path to audio file
            speed: Playback speed (0.5-2.0)
            volume: Volume multiplier (0.0-2.0)
        """
        
    def stop(self) -> None:
        """Stop currently playing audio."""
```

---

### AthanScheduler Interface

**Location:** `app/scheduler.py`

**Purpose:** Prayer scheduling management

**Interface:**
```python
class AthanScheduler:
    def __init__(
        self,
        source: TimingSource,
        settings_store: SettingsStore,
        audio_dir: Path,
        audio_player: AudioPlayer,
        timezone_override: str | None = None
    ):
        """Initialize scheduler with dependencies."""
        
    def start(self) -> None:
        """Start the scheduler and schedule initial prayers."""
        
    def refresh_schedule(self) -> None:
        """Fetch new timings and reschedule prayers."""
        
    def stop_current_audio(self) -> None:
        """Stop currently playing audio."""
        
    def get_state(self) -> ScheduleState:
        """Get current schedule state."""
```

**State Model:**
```python
@dataclass
class ScheduleState:
    timings: Timings | None
    next_prayer: str | None
    next_time: datetime | None
    actual_fajr: datetime | None
```

---

## External API Integration

### my-masjid.com API

**Endpoint:**
```
https://time.my-masjid.com/api/TimingsInfoScreen/OneWeekMultiSalahTimings
```

**Method:** POST

**Request Headers:**
```
Content-Type: application/json
User-Agent: AthanPi/1.0
```

**Request Body:**
```json
{
  "GuidId": "d244c0ab-cf71-40f3-a1a0-7040689051a6"
}
```

**Response:** HTML content with embedded prayer time data

**Note:** This is a non-standard API that returns HTML instead of JSON. The response must be parsed to extract prayer times and timezone information.

---

## File System Interface

### Audio Files
**Location:** `audio/` directory  
**Formats:** .mp3, .wav  
**Naming:** Prayer-specific (fajr.mp3, dhuhr.mp3, etc.) or default.wav

### Settings File
**Location:** `data/settings.json`  
**Format:** JSON  
**Schema:** See Settings data model above

### Service Control
**Script:** `ctl.sh`  
**Commands:**
- `./ctl.sh start` - Start service
- `./ctl.sh stop` - Stop service
- `./ctl.sh restart` - Restart service
- `./ctl.sh status` - Check status
- `./ctl.sh logs` - View logs
- `./ctl.sh install` - Install systemd service
- `./ctl.sh uninstall` - Remove systemd service
