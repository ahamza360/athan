# Dependencies

## Python Dependencies

### Production Dependencies

#### FastAPI (0.112.2)
**Purpose:** Web framework for building APIs  
**Usage:** Core application framework, routing, request/response handling  
**Key Features Used:**
- Route decorators (`@app.get`, `@app.post`)
- Startup events (`@app.on_event("startup")`)
- Static file serving (`StaticFiles`)
- Response models (`FileResponse`)

**Import Locations:**
- `app/main.py`

---

#### Uvicorn (0.30.6)
**Purpose:** ASGI server  
**Usage:** Runs the FastAPI application  
**Configuration:**
- Host: 0.0.0.0
- Port: 8000
- Reload: Enabled in development

**Invocation:** `run.sh` script

---

#### APScheduler (3.10.4)
**Purpose:** Advanced Python Scheduler  
**Usage:** Schedule prayer time jobs and midnight refresh  
**Key Features Used:**
- `BackgroundScheduler` - Non-blocking scheduler
- `add_job()` - Schedule jobs at specific times
- `remove_job()` - Cancel scheduled jobs

**Import Locations:**
- `app/scheduler.py`

**Job Types:**
1. Prayer time jobs (5 per day)
2. Midnight refresh job (daily)
3. Retry jobs (on playback failure)

---

#### Requests (2.32.3)
**Purpose:** HTTP client library  
**Usage:** Fetch prayer times from my-masjid.com API  
**Key Features Used:**
- POST requests
- Custom headers (User-Agent)
- JSON request bodies
- Response text parsing

**Import Locations:**
- `app/timings/my_masjid.py`

**API Endpoint:**
```
https://time.my-masjid.com/api/TimingsInfoScreen/OneWeekMultiSalahTimings
```

---

#### python-dateutil (2.9.0.post0)
**Purpose:** Date and time utilities  
**Usage:** Parse and manipulate dates/times  
**Key Features Used:**
- Date parsing
- Timezone handling
- Relative time calculations

**Import Locations:**
- `app/timings/my_masjid.py`
- `app/scheduler.py`

---

### Standard Library Dependencies

#### dataclasses
**Purpose:** Data class decorators  
**Usage:** Define structured data models  
**Used In:**
- `Timings`, `TimingSource` (base.py)
- `Settings`, `SettingsStore` (storage.py)
- `ScheduleState`, `AthanScheduler` (scheduler.py)
- Config classes (my_masjid.py, fake.py)

---

#### datetime
**Purpose:** Date and time manipulation  
**Usage:** Handle prayer times, scheduling  
**Used In:** All Python modules

---

#### zoneinfo
**Purpose:** IANA timezone support  
**Usage:** Timezone-aware datetime objects  
**Used In:**
- `app/scheduler.py`
- `app/timings/my_masjid.py`
- `app/timings/fake.py`

---

#### pathlib
**Purpose:** Object-oriented filesystem paths  
**Usage:** File and directory operations  
**Used In:** All Python modules

---

#### subprocess
**Purpose:** Spawn external processes  
**Usage:** Run ffmpeg/mpg123 for audio playback  
**Used In:** `app/audio.py`

---

#### threading
**Purpose:** Thread-based parallelism  
**Usage:** Lock for thread-safe audio playback  
**Used In:** `app/audio.py`

---

#### tempfile
**Purpose:** Temporary file creation  
**Usage:** Store processed audio files  
**Used In:** `app/audio.py`

---

#### json
**Purpose:** JSON encoding/decoding  
**Usage:** Settings persistence  
**Used In:** `app/storage.py`

---

#### logging
**Purpose:** Logging facility  
**Usage:** Application logging  
**Used In:** All Python modules

---

## System Dependencies

### ffmpeg
**Purpose:** Audio processing and playback  
**Usage:**
- Apply speed adjustments (`atempo` filter)
- Apply volume adjustments (`volume` filter)
- Play audio files

**Installation:**
```bash
sudo apt install ffmpeg
```

**Command Examples:**
```bash
# Process and play with adjustments
ffmpeg -i input.mp3 -filter:a "atempo=1.2,volume=1.5" output.mp3
ffmpeg -nodisp -autoexit output.mp3

# Play directly
ffmpeg -nodisp -autoexit input.mp3
```

---

### mpg123
**Purpose:** Fallback audio player  
**Usage:** Play audio if ffmpeg unavailable  

**Installation:**
```bash
sudo apt install mpg123
```

**Note:** Currently not actively used; ffmpeg is primary player

---

### systemd
**Purpose:** Service management  
**Usage:** Run Athan Pi as system service  
**Service File:** `athan.service`

**Configuration:**
```ini
[Unit]
Description=Athan Pi Prayer Time Scheduler

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/athan
ExecStart=/home/pi/athan/run.sh
Restart=always

[Install]
WantedBy=multi-user.target
```

---

## Frontend Dependencies

### No Build Dependencies
The frontend uses vanilla JavaScript with no build process, bundlers, or package managers.

### Browser APIs Used

#### Fetch API
**Purpose:** HTTP requests  
**Usage:** Call REST API endpoints  
**Browser Support:** Modern browsers

---

#### LocalStorage API
**Purpose:** Client-side storage  
**Usage:** Persist theme preference  
**Browser Support:** All modern browsers

---

#### Date API
**Purpose:** Date/time formatting  
**Usage:** Display current time and prayer times  
**Methods Used:**
- `toLocaleTimeString()`
- `new Date()`

---

### CSS Framework

#### Tailwind CSS (CDN)
**Purpose:** Utility-first CSS framework  
**Usage:** Styling and responsive design  
**Loaded From:** CDN in `index.html`

**Features Used:**
- Responsive utilities
- Dark mode support
- Flexbox/Grid utilities
- Color utilities
- Spacing utilities

---

## Development Dependencies

### Python Virtual Environment
**Tool:** venv (standard library)  
**Location:** `.venv/`  
**Setup:** `python3 -m venv .venv`

---

### Shell Scripts

#### run.sh
**Purpose:** Development server launcher  
**Dependencies:**
- Python 3.12+
- Virtual environment

---

#### ctl.sh
**Purpose:** Service control  
**Dependencies:**
- systemd
- Bash

---

#### deploy.sh
**Purpose:** Deployment automation  
**Dependencies:**
- rsync
- SSH

---

## External Service Dependencies

### my-masjid.com API
**Purpose:** Prayer time data source  
**Endpoint:** `https://time.my-masjid.com/api/TimingsInfoScreen/OneWeekMultiSalahTimings`  
**Method:** POST  
**Authentication:** None (public API)  
**Rate Limits:** Unknown (called once per day)

**Request:**
```json
{
  "GuidId": "d244c0ab-cf71-40f3-a1a0-7040689051a6"
}
```

**Response:** HTML with embedded prayer time data

**Reliability:**
- Application caches timings
- Continues operation if API unavailable
- Retries at next midnight refresh

---

## Dependency Graph

```mermaid
graph TD
    subgraph "Application"
        MAIN[main.py]
        SCHED[scheduler.py]
        AUDIO[audio.py]
        STORE[storage.py]
        TIMING[timings/]
    end
    
    subgraph "Python Packages"
        FASTAPI[FastAPI]
        UVICORN[Uvicorn]
        APSCHED[APScheduler]
        REQUESTS[Requests]
        DATEUTIL[python-dateutil]
    end
    
    subgraph "System"
        FFMPEG[ffmpeg]
        SYSTEMD[systemd]
        PYTHON[Python 3.12]
    end
    
    subgraph "External"
        MASJID_API[my-masjid.com]
        TAILWIND[Tailwind CDN]
    end
    
    MAIN --> FASTAPI
    MAIN --> UVICORN
    MAIN --> SCHED
    MAIN --> AUDIO
    MAIN --> STORE
    MAIN --> TIMING
    
    SCHED --> APSCHED
    SCHED --> DATEUTIL
    SCHED --> AUDIO
    SCHED --> STORE
    
    AUDIO --> FFMPEG
    
    TIMING --> REQUESTS
    TIMING --> DATEUTIL
    
    REQUESTS --> MASJID_API
    
    FASTAPI --> PYTHON
    UVICORN --> PYTHON
    APSCHED --> PYTHON
    
    SYSTEMD --> MAIN
```

---

## Version Requirements

### Python
**Minimum:** 3.12  
**Reason:** Uses modern type hints (`str | None`)

### Operating System
**Supported:**
- Linux (primary)
- macOS (development)
- Raspberry Pi OS (production target)

**Not Supported:**
- Windows (audio playback relies on Unix tools)

---

## Installation Summary

### Raspberry Pi Setup
```bash
# System dependencies
sudo apt update
sudo apt install python3 python3-venv ffmpeg mpg123

# Application setup
cd ~/athan
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Service installation
./ctl.sh install
./ctl.sh start
```

### Development Setup
```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # or .venv/bin/activate.fish

# Install dependencies
pip install -r requirements.txt

# Run development server
./run.sh
```
