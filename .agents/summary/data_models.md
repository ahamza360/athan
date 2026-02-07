# Data Models

## Core Data Structures

### 1. Timings

**Location:** `app/timings/base.py`

**Purpose:** Represents prayer times for a specific date

```python
@dataclass
class Timings:
    date: date
    timezone: str
    times: Dict[str, datetime]
```

**Fields:**
- `date` - The date these times are for (Python `date` object)
- `timezone` - IANA timezone identifier (e.g., "Europe/Stockholm")
- `times` - Dictionary mapping prayer names to datetime objects

**Prayer Names:** Fajr, Dhuhr, Asr, Maghrib, Isha

**Example:**
```python
Timings(
    date=date(2026, 2, 7),
    timezone="Europe/Stockholm",
    times={
        "Fajr": datetime(2026, 2, 7, 5, 30, tzinfo=ZoneInfo("Europe/Stockholm")),
        "Dhuhr": datetime(2026, 2, 7, 12, 15, tzinfo=ZoneInfo("Europe/Stockholm")),
        "Asr": datetime(2026, 2, 7, 14, 45, tzinfo=ZoneInfo("Europe/Stockholm")),
        "Maghrib": datetime(2026, 2, 7, 17, 30, tzinfo=ZoneInfo("Europe/Stockholm")),
        "Isha": datetime(2026, 2, 7, 19, 0, tzinfo=ZoneInfo("Europe/Stockholm"))
    }
)
```

---

### 2. Settings

**Location:** `app/storage.py`

**Purpose:** User-configurable audio and scheduling settings

```python
@dataclass
class Settings:
    selected_audio: Dict[str, str]
    last_refresh_date: str | None = None
    prayer_volumes: Dict[str, float] | None = None
    prayer_speeds: Dict[str, float] | None = None
    custom_fajr_time: str | None = None
```

**Fields:**
- `selected_audio` - Maps prayer name to audio filename
- `last_refresh_date` - ISO date string of last schedule refresh
- `prayer_volumes` - Maps prayer name to volume multiplier (0.0-2.0)
- `prayer_speeds` - Maps prayer name to playback speed (0.5-2.0)
- `custom_fajr_time` - Custom Fajr time in HH:MM format (overrides fetched time)

**Default Values:**
```python
DEFAULT_AUDIO = {
    "Fajr": "fajr.mp3",
    "Dhuhr": "dhuhr.mp3",
    "Asr": "asr.mp3",
    "Maghrib": "maghrib.mp3",
    "Isha": "isha.mp3",
}
```

**Persistence:** Saved to `data/settings.json` as JSON

**Example:**
```python
Settings(
    selected_audio={
        "Fajr": "fajr.mp3",
        "Dhuhr": "athan.mp3",
        "Asr": "athan.mp3",
        "Maghrib": "athan.mp3",
        "Isha": "athan.mp3"
    },
    last_refresh_date="2026-02-07",
    prayer_volumes={
        "Fajr": 0.8,
        "Dhuhr": 1.0,
        "Asr": 1.0,
        "Maghrib": 1.2,
        "Isha": 1.0
    },
    prayer_speeds={
        "Fajr": 0.9,
        "Dhuhr": 1.0,
        "Asr": 1.0,
        "Maghrib": 1.0,
        "Isha": 1.0
    },
    custom_fajr_time="05:45"
)
```

---

### 3. ScheduleState

**Location:** `app/scheduler.py`

**Purpose:** Current state of the prayer scheduler

```python
@dataclass
class ScheduleState:
    timings: Timings | None = None
    next_prayer: str | None = None
    next_time: datetime | None = None
    actual_fajr: datetime | None = None
```

**Fields:**
- `timings` - Current prayer times (None if not yet loaded)
- `next_prayer` - Name of next upcoming prayer
- `next_time` - Datetime of next prayer
- `actual_fajr` - Original Fajr time before custom override (for display)

**Usage:** Returned by `AthanScheduler.get_state()` and exposed via `/api/timings`

**Example:**
```python
ScheduleState(
    timings=Timings(...),
    next_prayer="Dhuhr",
    next_time=datetime(2026, 2, 7, 12, 15, tzinfo=ZoneInfo("Europe/Stockholm")),
    actual_fajr=datetime(2026, 2, 7, 5, 30, tzinfo=ZoneInfo("Europe/Stockholm"))
)
```

---

### 4. MyMasjidConfig

**Location:** `app/timings/my_masjid.py`

**Purpose:** Configuration for my-masjid.com API integration

```python
@dataclass
class MyMasjidConfig:
    guid_id: str
    base_url: str
    user_agent: str
    timezone: str | None
```

**Fields:**
- `guid_id` - Unique identifier for the masjid
- `base_url` - API endpoint URL
- `user_agent` - HTTP User-Agent header value
- `timezone` - Optional timezone override (uses API response if None)

**Example:**
```python
MyMasjidConfig(
    guid_id="d244c0ab-cf71-40f3-a1a0-7040689051a6",
    base_url="https://time.my-masjid.com/api/TimingsInfoScreen/OneWeekMultiSalahTimings",
    user_agent="AthanPi/1.0",
    timezone="Europe/Stockholm"
)
```

---

### 5. FakeConfig

**Location:** `app/timings/fake.py`

**Purpose:** Configuration for test timing source

```python
@dataclass
class FakeConfig:
    timezone: str | None
    base_delay_seconds: int
    step_minutes: int
```

**Fields:**
- `timezone` - Timezone for generated times (uses system default if None)
- `base_delay_seconds` - Seconds from now to first prayer (Fajr)
- `step_minutes` - Minutes between each prayer

**Example:**
```python
FakeConfig(
    timezone="Europe/Stockholm",
    base_delay_seconds=10,
    step_minutes=1
)
```

**Generated Times:**
- Fajr: now + base_delay_seconds
- Dhuhr: Fajr + step_minutes
- Asr: Dhuhr + step_minutes
- Maghrib: Asr + step_minutes
- Isha: Maghrib + step_minutes

---

## JSON Schemas

### Settings File (data/settings.json)

```json
{
  "selected_audio": {
    "Fajr": "fajr.mp3",
    "Dhuhr": "dhuhr.mp3",
    "Asr": "asr.mp3",
    "Maghrib": "maghrib.mp3",
    "Isha": "isha.mp3"
  },
  "last_refresh_date": "2026-02-07",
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

**Schema:**
```typescript
{
  selected_audio: Record<PrayerName, string>,
  last_refresh_date?: string,  // ISO date
  prayer_volumes?: Record<PrayerName, number>,  // 0.0-2.0
  prayer_speeds?: Record<PrayerName, number>,   // 0.5-2.0
  custom_fajr_time?: string | null  // HH:MM format
}

type PrayerName = "Fajr" | "Dhuhr" | "Asr" | "Maghrib" | "Isha"
```

---

## Constants

### Prayer Names
**Location:** `app/scheduler.py`

```python
PRAYERS = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"]
```

**Order:** Chronological order throughout the day

---

### Default Audio Mapping
**Location:** `app/storage.py`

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

### Display Prayer Names (Frontend)
**Location:** `app/static/app.js`

```javascript
const PRAYERS = ["Fajr", "Dhuhr", "Asr", "Maghrib", "Isha"];
const DISPLAY_PRAYERS = ["Fajr", "Sunrise", "Dhuhr", "Asr", "Maghrib", "Isha"];
```

**Note:** Frontend includes "Sunrise" for display, but it's not a scheduled prayer

---

## Data Flow

```mermaid
graph LR
    API[MyMasjid API] -->|HTML| Parser[MyMasjidSource]
    Parser -->|Timings| Scheduler[AthanScheduler]
    Settings[settings.json] -->|Settings| Store[SettingsStore]
    Store -->|Settings| Scheduler
    Scheduler -->|ScheduleState| API_Endpoint[/api/timings]
    API_Endpoint -->|JSON| Frontend[Web UI]
    Frontend -->|Update Settings| API_Settings[/api/settings]
    API_Settings -->|Settings| Store
    Store -->|Save| Settings
```

---

## Validation Rules

### Volume
- **Type:** float
- **Range:** 0.0 - 2.0
- **Default:** 1.0
- **Meaning:** Multiplier for audio volume

### Speed
- **Type:** float
- **Range:** 0.5 - 2.0
- **Default:** 1.0
- **Meaning:** Playback speed multiplier

### Custom Fajr Time
- **Type:** string or null
- **Format:** HH:MM (24-hour)
- **Example:** "05:45"
- **Validation:** Must be valid time format

### Audio Filename
- **Type:** string
- **Extensions:** .mp3, .wav
- **Location:** Must exist in audio/ directory
- **Fallback:** default.wav if specified file not found

### Prayer Names
- **Valid Values:** Fajr, Dhuhr, Asr, Maghrib, Isha
- **Case Sensitive:** Yes
- **Required:** All five prayers must be present in settings
