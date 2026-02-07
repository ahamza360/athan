# Codebase Information

## Project Overview
**Name:** Athan Pi  
**Type:** Prayer Time Scheduler  
**Platform:** Raspberry Pi / Linux  
**Primary Language:** Python 3.12  
**Framework:** FastAPI  

## Statistics
- **Total Files:** 140
- **Lines of Code:** 1,184
- **Classes:** 11
- **Functions:** 63
- **Interfaces:** 0 (uses abstract base classes)

## Technology Stack

### Backend
- **FastAPI** (0.112.2) - Web framework
- **Uvicorn** (0.30.6) - ASGI server
- **APScheduler** (3.10.4) - Job scheduling
- **Requests** (2.32.3) - HTTP client
- **python-dateutil** (2.9.0) - Date/time utilities

### Frontend
- Vanilla JavaScript (ES6+)
- HTML5 with Tailwind CSS styling
- No build tools or frameworks

### Audio Processing
- **ffmpeg** - Audio manipulation (speed/volume)
- **mpg123** - Audio playback (fallback)

## Project Structure

```
Athan/
├── app/                    # Main application package
│   ├── main.py            # FastAPI application & endpoints
│   ├── scheduler.py       # Prayer scheduling logic
│   ├── audio.py           # Audio playback management
│   ├── storage.py         # Settings persistence
│   ├── static/            # Frontend assets
│   │   ├── index.html     # Web UI
│   │   └── app.js         # Frontend logic
│   └── timings/           # Timing source implementations
│       ├── base.py        # Abstract interfaces
│       ├── my_masjid.py   # my-masjid.com integration
│       └── fake.py        # Test/mock source
├── audio/                 # Audio files directory
├── data/                  # Runtime data (settings.json)
├── run.sh                 # Development launcher
├── ctl.sh                 # Service control script
├── deploy.sh              # Deployment script
└── requirements.txt       # Python dependencies
```

## Supported Languages
- **Python** - Fully supported with LSP (Pyright)
- **JavaScript** - Fully supported with LSP (TypeScript Language Server)
- **Shell** - Basic support

## Environment Configuration
- `MY_MASJID_GUID` - Masjid identifier
- `ATHAN_TIMEZONE` - IANA timezone (default: Europe/Stockholm)
- `ATHAN_DATA_DIR` - Data directory (default: /app/data)
- `ATHAN_AUDIO_DIR` - Audio directory (default: /app/audio)
- `ATHAN_LOG_LEVEL` - Logging level (default: INFO)
- `ATHAN_SOURCE` - Timing source: "my_masjid" or "fake"

## Deployment Target
- Raspberry Pi (primary)
- Linux systems with systemd
- Requires audio output capability
