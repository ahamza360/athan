# Athan Pi

Prayer time scheduler for Raspberry Pi with web UI.

## Features

- Automatic prayer time scheduling from mymasjid.ca
- Per-prayer audio selection, volume, and speed control
- Custom Fajr time override
- Modern responsive web interface (light/dark mode)

## Quick Start

```bash
./run.sh
```

Access UI at `http://localhost:8000`

## Audio Files

Place audio files in `audio/` directory (mp3 or wav):
- `fajr.mp3`, `dhuhr.mp3`, `asr.mp3`, `maghrib.mp3`, `isha.mp3`
- Falls back to `default.wav` if specific file is missing

## Configuration

Set in `run.sh` or as environment variables:
- `MY_MASJID_GUID` - Your masjid ID from mymasjid.ca
- `ATHAN_TIMEZONE` - IANA timezone (default: Europe/Stockholm)

## Raspberry Pi Deployment

1. Install audio player:
```bash
sudo apt install mpg123 ffmpeg
```

2. Deploy files:
```bash
./deploy.sh pi@raspberrypi.local
```

3. On the Pi, install and start:
```bash
cd ~/athan
./ctl.sh install
./ctl.sh start
```

## Service Control

```bash
./ctl.sh start   # Start service
./ctl.sh stop    # Stop service
./ctl.sh status  # Check status
./ctl.sh logs    # View logs
```

## API

- `GET /api/timings` - Prayer times
- `GET/POST /api/settings` - Audio settings
- `GET /api/audios` - List audio files
- `POST /api/test-audio` - Test playback
- `POST /api/silent` - Stop audio
