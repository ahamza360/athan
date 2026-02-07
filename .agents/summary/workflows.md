# Workflows

## 1. Application Startup

```mermaid
sequenceDiagram
    participant User
    participant Script as run.sh
    participant Uvicorn
    participant FastAPI
    participant Scheduler
    participant TimingSource
    
    User->>Script: ./run.sh
    Script->>Uvicorn: Start server
    Uvicorn->>FastAPI: Initialize app
    FastAPI->>FastAPI: Mount static files
    FastAPI->>FastAPI: Create components
    Note over FastAPI: SettingsStore, AudioPlayer,<br/>TimingSource, AthanScheduler
    FastAPI->>Scheduler: start()
    Scheduler->>Scheduler: Start APScheduler
    Scheduler->>TimingSource: fetch(today)
    TimingSource-->>Scheduler: Timings
    Scheduler->>Scheduler: Schedule prayers
    Scheduler->>Scheduler: Schedule midnight refresh
    Scheduler-->>FastAPI: Started
    FastAPI-->>Uvicorn: Ready
    Uvicorn-->>User: Server running on :8000
```

**Steps:**
1. User runs `./run.sh`
2. Script sets environment variables
3. Uvicorn starts FastAPI application
4. FastAPI `on_startup()` event fires
5. Scheduler initializes and starts
6. Timings fetched for current date
7. Prayer jobs scheduled
8. Midnight refresh job scheduled
9. Server ready to accept requests

---

## 2. Prayer Time Scheduling

```mermaid
flowchart TD
    Start[Scheduler Start] --> Fetch[Fetch Timings]
    Fetch --> Load[Load Settings]
    Load --> CheckCustom{Custom Fajr?}
    CheckCustom -->|Yes| Override[Override Fajr Time]
    CheckCustom -->|No| Schedule[Schedule Prayers]
    Override --> Schedule
    Schedule --> Loop[For Each Prayer]
    Loop --> CreateJob[Create APScheduler Job]
    CreateJob --> NextPrayer{More Prayers?}
    NextPrayer -->|Yes| Loop
    NextPrayer -->|No| UpdateNext[Update Next Prayer]
    UpdateNext --> ScheduleRefresh[Schedule Midnight Refresh]
    ScheduleRefresh --> Done[Done]
```

**Details:**
1. **Fetch Timings:** Call `TimingSource.fetch(date.today())`
2. **Load Settings:** Get custom Fajr time if set
3. **Override Fajr:** Replace Fajr time with custom time if configured
4. **Schedule Prayers:** For each prayer:
   - Get audio file from settings
   - Get volume and speed from settings
   - Create APScheduler job at prayer time
   - Job calls `_play_prayer(prayer_name)`
5. **Update Next Prayer:** Determine which prayer is next
6. **Schedule Refresh:** Schedule job for midnight to refresh next day

---

## 3. Prayer Audio Playback

```mermaid
sequenceDiagram
    participant Scheduler
    participant Settings as SettingsStore
    participant AudioPlayer
    participant FFmpeg
    participant Speaker
    
    Note over Scheduler: Prayer time arrives
    Scheduler->>Settings: load()
    Settings-->>Scheduler: Settings
    Scheduler->>Scheduler: Get audio file
    Scheduler->>Scheduler: Get volume & speed
    Scheduler->>AudioPlayer: play(file, speed, volume)
    AudioPlayer->>AudioPlayer: Stop current audio
    AudioPlayer->>AudioPlayer: Check adjustments needed
    alt Speed or Volume != 1.0
        AudioPlayer->>FFmpeg: Process audio
        FFmpeg-->>AudioPlayer: Temp file
        AudioPlayer->>FFmpeg: Play processed file
    else No adjustments
        AudioPlayer->>FFmpeg: Play original file
    end
    FFmpeg->>Speaker: Audio output
    AudioPlayer-->>Scheduler: Playing
    
    alt Playback fails
        Scheduler->>Scheduler: Schedule retry (30s)
    end
```

**Steps:**
1. APScheduler triggers job at prayer time
2. Scheduler loads current settings
3. Retrieves audio file, volume, speed for prayer
4. Calls `AudioPlayer.play()`
5. AudioPlayer stops any current playback
6. If speed/volume adjustments needed:
   - Creates temporary file
   - Uses ffmpeg to apply filters
   - Plays processed file
7. Otherwise plays original file directly
8. If playback fails, schedules retry in 30 seconds

---

## 4. User Updates Settings

```mermaid
sequenceDiagram
    participant User
    participant WebUI
    participant API
    participant Settings as SettingsStore
    participant Scheduler
    
    User->>WebUI: Change audio/volume/speed
    WebUI->>API: POST /api/settings
    API->>Settings: load()
    Settings-->>API: Current settings
    API->>API: Update settings
    API->>Settings: save(settings)
    Settings->>Settings: Write to disk
    Settings-->>API: Saved
    
    alt Custom Fajr changed
        API->>Scheduler: refresh_schedule()
        Scheduler->>Scheduler: Reschedule prayers
        Scheduler-->>API: Refreshed
    end
    
    API-->>WebUI: {status: "ok"}
    WebUI-->>User: Settings saved
```

**Steps:**
1. User modifies setting in web UI
2. Frontend sends POST to `/api/settings`
3. Backend loads current settings
4. Updates specified fields
5. Saves to `data/settings.json`
6. If custom Fajr time changed:
   - Triggers schedule refresh
   - Reschedules all prayers
7. Returns success response
8. UI updates to reflect changes

---

## 5. Test Audio Playback

```mermaid
sequenceDiagram
    participant User
    participant WebUI
    participant API
    participant Settings as SettingsStore
    participant AudioPlayer
    
    User->>WebUI: Click "Test" button
    WebUI->>API: POST /api/test-audio {prayer: "Fajr"}
    API->>Settings: load()
    Settings-->>API: Settings
    API->>API: Get audio/volume/speed for prayer
    API->>AudioPlayer: play(file, speed, volume)
    AudioPlayer->>AudioPlayer: Play audio
    AudioPlayer-->>API: Playing
    API-->>WebUI: {status: "playing"}
    WebUI-->>User: Audio plays
```

**Steps:**
1. User clicks test button for a prayer
2. Frontend sends POST to `/api/test-audio`
3. Backend loads settings
4. Retrieves audio file, volume, speed for prayer
5. Plays audio immediately
6. Returns status
7. User hears audio

---

## 6. Custom Fajr Time Override

```mermaid
flowchart TD
    Start[User Sets Custom Fajr] --> Save[Save to Settings]
    Save --> Refresh[Trigger Schedule Refresh]
    Refresh --> Fetch[Fetch Timings]
    Fetch --> Parse[Parse Fajr Time]
    Parse --> Replace[Replace Fajr in Timings]
    Replace --> Store[Store Actual Fajr]
    Store --> Reschedule[Reschedule All Prayers]
    Reschedule --> Update[Update Next Prayer]
    Update --> Done[Done]
    
    Note1[Actual Fajr stored<br/>for display purposes]
    Store -.-> Note1
```

**Steps:**
1. User enters custom Fajr time (HH:MM)
2. Frontend saves to settings
3. Backend triggers schedule refresh
4. Fetches timings from source
5. Parses custom Fajr time string
6. Replaces Fajr datetime in timings
7. Stores original Fajr for display
8. Reschedules all prayer jobs
9. Updates next prayer tracking

**Clear Custom Fajr:**
1. User clicks "Clear" button
2. Sets `custom_fajr_time` to null
3. Triggers schedule refresh
4. Uses original Fajr from source

---

## 7. Midnight Schedule Refresh

```mermaid
sequenceDiagram
    participant Scheduler
    participant TimingSource
    participant Settings as SettingsStore
    
    Note over Scheduler: Midnight arrives
    Scheduler->>Scheduler: Clear existing jobs
    Scheduler->>TimingSource: fetch(today)
    TimingSource-->>Scheduler: New timings
    Scheduler->>Settings: load()
    Settings-->>Scheduler: Settings
    
    alt Custom Fajr set
        Scheduler->>Scheduler: Apply custom Fajr
    end
    
    Scheduler->>Scheduler: Schedule prayers
    Scheduler->>Scheduler: Update next prayer
    Scheduler->>Scheduler: Schedule next midnight refresh
    Scheduler->>Settings: Update last_refresh_date
    Settings->>Settings: Save to disk
```

**Steps:**
1. APScheduler triggers midnight job
2. Clears all existing prayer jobs
3. Fetches timings for new date
4. Loads settings
5. Applies custom Fajr if set
6. Schedules new prayer jobs
7. Updates next prayer tracking
8. Schedules next midnight refresh
9. Updates last refresh date in settings

---

## 8. Stop Current Audio

```mermaid
sequenceDiagram
    participant User
    participant WebUI
    participant API
    participant Scheduler
    participant AudioPlayer
    
    User->>WebUI: Click "Silent Now"
    WebUI->>API: POST /api/silent
    API->>Scheduler: stop_current_audio()
    Scheduler->>AudioPlayer: stop()
    AudioPlayer->>AudioPlayer: Kill process
    AudioPlayer->>AudioPlayer: Cleanup temp files
    AudioPlayer-->>Scheduler: Stopped
    Scheduler->>Scheduler: Clear retry jobs
    Scheduler-->>API: Stopped
    API-->>WebUI: {status: "stopped"}
    WebUI-->>User: Audio stopped
```

**Steps:**
1. User clicks "Silent Now" button
2. Frontend sends POST to `/api/silent`
3. Backend calls scheduler's stop method
4. Scheduler calls audio player's stop method
5. Audio player kills ffmpeg process
6. Cleans up temporary files
7. Scheduler clears any pending retry jobs
8. Returns success response

---

## 9. Deployment to Raspberry Pi

```mermaid
flowchart TD
    Start[Developer Machine] --> Deploy[./deploy.sh pi@host]
    Deploy --> Rsync[rsync files to Pi]
    Rsync --> SSH[SSH to Pi]
    SSH --> Install[./ctl.sh install]
    Install --> Systemd[Create systemd service]
    Systemd --> Enable[Enable service]
    Enable --> Start[./ctl.sh start]
    Start --> Running[Service running]
    Running --> Access[Access UI at Pi IP:8000]
```

**Steps:**
1. Run `./deploy.sh pi@raspberrypi.local`
2. Script rsyncs files to Pi's `~/athan` directory
3. SSH to Raspberry Pi
4. Run `./ctl.sh install`
5. Creates systemd service file
6. Enables service to start on boot
7. Run `./ctl.sh start`
8. Service starts and runs
9. Access UI at `http://raspberrypi.local:8000`

**Service Management:**
- `./ctl.sh status` - Check if running
- `./ctl.sh logs` - View logs
- `./ctl.sh restart` - Restart service
- `./ctl.sh stop` - Stop service
- `./ctl.sh uninstall` - Remove service

---

## 10. Error Recovery

### Audio Playback Failure

```mermaid
flowchart TD
    Play[Play Audio] --> Check{Success?}
    Check -->|Yes| Clear[Clear Retry Jobs]
    Check -->|No| Log[Log Error]
    Log --> Retry[Schedule Retry]
    Retry --> Wait[Wait 30 seconds]
    Wait --> Play
    Clear --> Done[Done]
```

**Retry Logic:**
- If audio playback fails, schedules retry in 30 seconds
- Retries use same audio file and settings
- Successful playback clears retry jobs
- Manual "Silent Now" also clears retry jobs

### Timing Fetch Failure

**Behavior:**
- Logs error
- Continues using cached timings
- Retries at next midnight refresh
- Application remains operational

### Missing Audio File

**Fallback:**
- Attempts to play `default.wav`
- Logs warning about missing file
- Continues operation

---

## 11. Frontend Update Cycle

```mermaid
sequenceDiagram
    participant Browser
    participant Timer
    participant API
    
    Browser->>Browser: Page load
    Browser->>API: GET /api/timings
    API-->>Browser: Timings data
    Browser->>Browser: Render prayer cards
    Browser->>Browser: Highlight next prayer
    
    loop Every 1 second
        Timer->>Browser: Update clock
    end
    
    loop Every 30 seconds
        Timer->>API: GET /api/timings
        API-->>Browser: Updated timings
        Browser->>Browser: Update UI
        Browser->>Browser: Highlight next prayer
    end
```

**Update Strategy:**
- Clock updates every second
- Prayer times refresh every 30 seconds
- Next prayer highlighting updates automatically
- Theme preference persisted to localStorage
