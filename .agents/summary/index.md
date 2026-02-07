# Athan Pi - Documentation Index

> **For AI Assistants:** This index serves as your primary entry point to understand the Athan Pi codebase. Each section below contains metadata and summaries to help you quickly locate relevant information. When answering questions, consult this index first to determine which detailed documentation files to reference.

---

## How to Use This Documentation

### For AI Assistants
1. **Start here** - This index contains sufficient metadata to answer many questions
2. **Identify relevant sections** - Use the summaries below to find applicable documentation
3. **Consult detailed files** - Reference specific .md files only when deeper detail is needed
4. **Cross-reference** - Related information is linked across documents

### For Developers
- Use this as a quick reference guide
- Detailed documentation is organized by concern
- All diagrams use Mermaid format
- Code examples are provided throughout

---

## Project Overview

**Athan Pi** is a prayer time scheduler designed for Raspberry Pi that automatically plays the call to prayer (Athan) at the correct times. It features a web-based UI for configuration and supports custom audio files, volume control, playback speed adjustment, and custom Fajr time overrides.

**Key Characteristics:**
- **Language:** Python 3.12 (backend), Vanilla JavaScript (frontend)
- **Framework:** FastAPI with Uvicorn
- **Architecture:** Layered architecture with clear separation of concerns
- **Deployment:** Raspberry Pi with systemd service
- **Size:** 1,184 lines of code, 11 classes, 63 functions

---

## Documentation Files

### 1. Codebase Information
**File:** `codebase_info.md`  
**Purpose:** Basic project metadata, statistics, and structure  
**Contains:**
- Project overview and statistics
- Technology stack details
- Directory structure
- Environment configuration
- Supported languages

**When to consult:**
- Questions about project size or scope
- Technology stack inquiries
- Environment variable configuration
- Project structure overview

---

### 2. Architecture
**File:** `architecture.md`  
**Purpose:** System design, patterns, and component interactions  
**Contains:**
- Architecture pattern (layered)
- System architecture diagram
- Design principles (separation of concerns, dependency injection)
- Component interaction flows
- Deployment architecture
- Concurrency model
- Error handling strategy
- Scalability considerations

**When to consult:**
- Understanding overall system design
- Component relationships and data flow
- Deployment architecture questions
- Concurrency and threading questions
- Error handling patterns

**Key Diagrams:**
- System architecture (Mermaid graph)
- Component interaction sequence
- Deployment architecture

---

### 3. Components
**File:** `components.md`  
**Purpose:** Detailed description of each major component  
**Contains:**
- FastAPI Application (main.py) - API endpoints and initialization
- AthanScheduler (scheduler.py) - Prayer scheduling logic
- AudioPlayer (audio.py) - Audio playback management
- SettingsStore (storage.py) - Settings persistence
- TimingSource Interface (timings/base.py) - Abstract interface
- MyMasjidSource (timings/my_masjid.py) - API integration
- FakeSource (timings/fake.py) - Test implementation
- Web UI (static/app.js) - Frontend interface

**When to consult:**
- Understanding specific component responsibilities
- API endpoint details
- Component methods and interfaces
- Implementation details

**Key Information:**
- 9 REST API endpoints
- 5 core Python modules
- 18 JavaScript functions
- Component dependency graph

---

### 4. Interfaces and APIs
**File:** `interfaces.md`  
**Purpose:** API contracts, endpoints, and interface definitions  
**Contains:**
- REST API endpoints (9 total)
- Request/response schemas
- Python interface definitions
- External API integration (my-masjid.com)
- File system interfaces
- Service control commands

**When to consult:**
- API endpoint specifications
- Request/response formats
- Interface contracts
- External service integration
- Service management commands

**Key Endpoints:**
- `GET /api/timings` - Prayer times
- `POST /api/settings` - Update settings
- `POST /api/test-audio` - Test playback
- `POST /api/silent` - Stop audio

---

### 5. Data Models
**File:** `data_models.md`  
**Purpose:** Data structures, schemas, and validation rules  
**Contains:**
- Core data structures (Timings, Settings, ScheduleState)
- Configuration models (MyMasjidConfig, FakeConfig)
- JSON schemas
- Constants (prayer names, defaults)
- Data flow diagrams
- Validation rules

**When to consult:**
- Understanding data structures
- JSON schema questions
- Data validation rules
- Default values
- Data flow between components

**Key Models:**
- `Timings` - Prayer time data
- `Settings` - User configuration
- `ScheduleState` - Current scheduler state

---

### 6. Workflows
**File:** `workflows.md`  
**Purpose:** Process flows and operational sequences  
**Contains:**
- Application startup sequence
- Prayer time scheduling workflow
- Audio playback process
- Settings update flow
- Test audio workflow
- Custom Fajr override process
- Midnight refresh cycle
- Stop audio workflow
- Deployment process
- Error recovery procedures
- Frontend update cycle

**When to consult:**
- Understanding operational flows
- Troubleshooting issues
- Deployment procedures
- Error recovery mechanisms
- User interaction flows

**Key Workflows:**
- 11 documented workflows with diagrams
- Sequence diagrams for interactions
- Flowcharts for decision logic

---

### 7. Dependencies
**File:** `dependencies.md`  
**Purpose:** External dependencies and their usage  
**Contains:**
- Python dependencies (5 production packages)
- Standard library usage
- System dependencies (ffmpeg, systemd)
- Frontend dependencies (browser APIs, Tailwind CSS)
- Development dependencies
- External service dependencies (my-masjid.com)
- Dependency graph
- Installation instructions

**When to consult:**
- Dependency questions
- Installation procedures
- Version requirements
- External service integration
- System requirements

**Key Dependencies:**
- FastAPI, Uvicorn, APScheduler, Requests, python-dateutil
- ffmpeg (audio processing)
- systemd (service management)

---

## Quick Reference

### File Locations
```
app/
├── main.py              # FastAPI app, API endpoints
├── scheduler.py         # Prayer scheduling logic
├── audio.py             # Audio playback
├── storage.py           # Settings persistence
├── static/
│   ├── index.html       # Web UI
│   └── app.js           # Frontend logic
└── timings/
    ├── base.py          # Interfaces
    ├── my_masjid.py     # my-masjid.com integration
    └── fake.py          # Test source
```

### Key Classes
- `AthanScheduler` - Main scheduling coordinator
- `AudioPlayer` - Audio playback manager
- `SettingsStore` - Settings persistence
- `TimingSource` - Abstract timing interface
- `MyMasjidSource` - Prayer time fetcher
- `FakeSource` - Test timing source

### Key Functions
- `on_startup()` - Initialize application
- `refresh_schedule()` - Update prayer schedule
- `play()` - Play audio with adjustments
- `fetch()` - Get prayer times
- `load()` / `save()` - Settings persistence

### API Endpoints
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/` | Web UI |
| GET | `/api/timings` | Prayer times |
| GET | `/api/settings` | Get settings |
| POST | `/api/settings` | Update settings |
| GET | `/api/audios` | List audio files |
| POST | `/api/test-audio` | Test playback |
| POST | `/api/silent` | Stop audio |
| GET | `/api/health` | Health check |

### Prayer Names
Fajr, Dhuhr, Asr, Maghrib, Isha

### Configuration
Environment variables in `run.sh`:
- `MY_MASJID_GUID` - Masjid identifier
- `ATHAN_TIMEZONE` - IANA timezone
- `ATHAN_DATA_DIR` - Data directory
- `ATHAN_AUDIO_DIR` - Audio directory
- `ATHAN_SOURCE` - Timing source (my_masjid/fake)

---

## Common Questions Guide

### "How does prayer scheduling work?"
→ Consult: `workflows.md` (Prayer Time Scheduling), `components.md` (AthanScheduler)

### "What are the API endpoints?"
→ Consult: `interfaces.md` (REST API section)

### "How is audio playback handled?"
→ Consult: `components.md` (AudioPlayer), `workflows.md` (Prayer Audio Playback)

### "What data structures are used?"
→ Consult: `data_models.md`

### "How do I deploy this?"
→ Consult: `workflows.md` (Deployment to Raspberry Pi), `dependencies.md` (Installation)

### "What's the system architecture?"
→ Consult: `architecture.md`

### "How does the MyMasjid integration work?"
→ Consult: `components.md` (MyMasjidSource), `interfaces.md` (External API Integration)

### "What dependencies are required?"
→ Consult: `dependencies.md`

### "How does custom Fajr time work?"
→ Consult: `workflows.md` (Custom Fajr Time Override), `data_models.md` (Settings)

### "How does error recovery work?"
→ Consult: `workflows.md` (Error Recovery), `architecture.md` (Error Handling Strategy)

---

## Development Guidelines

### Code Organization
- **Backend:** Python modules in `app/` package
- **Frontend:** Vanilla JS in `app/static/`
- **Configuration:** Environment variables
- **Data:** JSON files in `data/`
- **Audio:** Media files in `audio/`

### Design Patterns
- **Dependency Injection:** Components receive dependencies via constructor
- **Abstract Interfaces:** `TimingSource` allows multiple implementations
- **Separation of Concerns:** Clear boundaries between layers
- **Configuration Externalization:** Environment-based config

### Testing
- **FakeSource:** Mock timing source for testing
- **Test Endpoint:** `/api/test-audio` for audio testing
- **Test Script:** `run_test.sh` for quick testing

### Deployment
- **Development:** `./run.sh` (local server)
- **Production:** systemd service via `ctl.sh`
- **Remote Deploy:** `deploy.sh` script

---

## Metadata Tags

### Component Tags
`#fastapi` `#scheduler` `#audio` `#storage` `#timings` `#frontend`

### Feature Tags
`#prayer-times` `#audio-playback` `#scheduling` `#web-ui` `#api` `#settings`

### Technology Tags
`#python` `#javascript` `#apscheduler` `#ffmpeg` `#systemd` `#raspberry-pi`

### Architecture Tags
`#layered-architecture` `#dependency-injection` `#rest-api` `#background-jobs`

---

## Document Relationships

```mermaid
graph TD
    INDEX[index.md<br/>YOU ARE HERE]
    
    INDEX --> INFO[codebase_info.md<br/>Project Basics]
    INDEX --> ARCH[architecture.md<br/>System Design]
    INDEX --> COMP[components.md<br/>Component Details]
    INDEX --> IFACE[interfaces.md<br/>APIs & Contracts]
    INDEX --> DATA[data_models.md<br/>Data Structures]
    INDEX --> WORK[workflows.md<br/>Process Flows]
    INDEX --> DEPS[dependencies.md<br/>External Dependencies]
    
    ARCH --> COMP
    COMP --> IFACE
    COMP --> DATA
    IFACE --> DATA
    WORK --> COMP
    WORK --> IFACE
    DEPS --> COMP
    
    style INDEX fill:#e1f5ff
```

---

## Version Information

**Documentation Generated:** 2026-02-07  
**Codebase Version:** Current  
**Documentation Format:** Markdown with Mermaid diagrams  
**Target Audience:** AI Assistants and Developers

---

## Next Steps

1. **For AI Assistants:**
   - Use this index as your primary context
   - Reference detailed files only when needed
   - Cross-reference related sections
   - Provide accurate, context-aware responses

2. **For Developers:**
   - Read `codebase_info.md` for project overview
   - Study `architecture.md` for system design
   - Consult `components.md` for implementation details
   - Reference `workflows.md` for operational understanding

3. **For Contributors:**
   - Understand the architecture before making changes
   - Follow existing design patterns
   - Update documentation when adding features
   - Test with `FakeSource` before deploying

---

## Maintenance Notes

**Updating Documentation:**
- Regenerate when major features are added
- Update workflows when processes change
- Keep API documentation in sync with code
- Maintain Mermaid diagrams for visual clarity

**Documentation Standards:**
- Use Mermaid for all diagrams (no ASCII art)
- Include code examples where helpful
- Cross-reference related sections
- Tag sections with metadata for searchability
