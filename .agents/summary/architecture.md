# System Architecture

## Overview
Athan Pi is a prayer time scheduler built with a layered architecture separating concerns between timing sources, scheduling logic, audio playback, and user interface.

## Architecture Pattern
**Layered Architecture** with clear separation of concerns:
1. **Presentation Layer** - Web UI (HTML/JS)
2. **API Layer** - FastAPI REST endpoints
3. **Business Logic Layer** - Scheduler, audio player
4. **Data Access Layer** - Settings store, timing sources
5. **External Integration Layer** - my-masjid.com API

## System Architecture Diagram

```mermaid
graph TB
    subgraph "Frontend"
        UI[Web UI<br/>app.js]
    end
    
    subgraph "API Layer"
        API[FastAPI<br/>main.py]
    end
    
    subgraph "Business Logic"
        SCHED[AthanScheduler<br/>scheduler.py]
        AUDIO[AudioPlayer<br/>audio.py]
    end
    
    subgraph "Data Layer"
        STORE[SettingsStore<br/>storage.py]
        TIMING[TimingSource<br/>Interface]
    end
    
    subgraph "Implementations"
        MYMASJID[MyMasjidSource]
        FAKE[FakeSource]
    end
    
    subgraph "External"
        MASJID_API[my-masjid.com API]
        FFMPEG[ffmpeg - processing]
        MPG123[mpg123 - playback]
        FS[File System]
    end
    
    UI -->|HTTP| API
    API --> SCHED
    API --> STORE
    API --> AUDIO
    SCHED --> TIMING
    SCHED --> AUDIO
    SCHED --> STORE
    TIMING --> MYMASJID
    TIMING --> FAKE
    MYMASJID -->|HTTP| MASJID_API
    AUDIO -->|subprocess| FFMPEG
    STORE -->|JSON| FS
```

## Design Principles

### 1. Separation of Concerns
- **Timing Sources** are abstracted behind `TimingSource` interface
- **Audio playback** is isolated in `AudioPlayer` class
- **Settings persistence** is handled by dedicated `SettingsStore`
- **Scheduling logic** is centralized in `AthanScheduler`

### 2. Dependency Injection
Components receive dependencies through constructor injection:
```python
scheduler = AthanScheduler(
    source=timing_source,
    settings_store=settings_store,
    audio_dir=AUDIO_DIR,
    audio_player=audio_player,
    timezone_override=TIMEZONE
)
```

### 3. Configuration via Environment
All configuration is externalized through environment variables, making deployment flexible.

### 4. Stateless API
REST endpoints are stateless; state is managed by the scheduler and persisted to disk.

## Component Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant WebUI
    participant API
    participant Scheduler
    participant TimingSource
    participant AudioPlayer
    participant Storage
    
    User->>WebUI: Access UI
    WebUI->>API: GET /api/timings
    API->>Scheduler: get_state()
    Scheduler->>TimingSource: fetch(date)
    TimingSource-->>Scheduler: Timings
    Scheduler-->>API: ScheduleState
    API-->>WebUI: JSON response
    WebUI-->>User: Display times
    
    Note over Scheduler: Prayer time arrives
    Scheduler->>Storage: load()
    Storage-->>Scheduler: Settings
    Scheduler->>AudioPlayer: play(file, speed, volume)
    AudioPlayer->>AudioPlayer: ffmpeg processing
    AudioPlayer-->>Scheduler: Playing
```

## Deployment Architecture

```mermaid
graph LR
    subgraph "Raspberry Pi"
        SYSTEMD[systemd service]
        APP[Athan Pi<br/>FastAPI App]
        AUDIO_HW[Audio Hardware]
    end
    
    subgraph "External Services"
        MASJID[my-masjid.com]
    end
    
    subgraph "User Devices"
        BROWSER[Web Browser]
    end
    
    SYSTEMD -->|manages| APP
    APP -->|HTTP| MASJID
    APP -->|audio output| AUDIO_HW
    BROWSER -->|HTTP :8000| APP
```

## Concurrency Model

### Background Scheduler
- **APScheduler** runs in background thread
- Jobs scheduled for each prayer time
- Automatic retry mechanism for failed playback
- Daily refresh at midnight

### Thread Safety
- `AudioPlayer` uses threading lock to prevent concurrent playback
- Settings store uses file-based persistence (no concurrent writes expected)

### Process Model
- Single FastAPI process with Uvicorn
- Background scheduler thread
- Subprocess spawned for audio processing (ffmpeg) and playback (mpg123)

## Error Handling Strategy

1. **Graceful Degradation**
   - Falls back to default audio if specific prayer audio missing
   - Continues operation if timing fetch fails (uses cached data)

2. **Retry Logic**
   - Automatic retry for failed audio playback (30-second delay)
   - Clears retry jobs after successful playback

3. **Logging**
   - Comprehensive logging at INFO level
   - Configurable via `ATHAN_LOG_LEVEL`

## Scalability Considerations

**Current Design:**
- Single-instance deployment
- Designed for personal/small masjid use
- No horizontal scaling needed

**Limitations:**
- File-based settings (no database)
- In-memory scheduler state
- Single audio output device

**Suitable For:**
- Individual Raspberry Pi deployments
- Small masjid installations
- Home automation systems
