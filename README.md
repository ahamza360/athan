# Athan Pi

Python-based athan scheduler for Raspberry Pi.

## Quick Start

1. Place audio files in `audio/` (mp3 or wav):
   - `fajr.mp3`, `dhuhr.mp3`, `asr.mp3`, `maghrib.mp3`, `isha.mp3`
   - Falls back to `audio/default.wav` if specific file is missing

2. Run:
```bash
./run.sh
```

3. Access UI at `http://localhost:8000`

## Configuration

Set environment variables in `run.sh` or before running:
- `MY_MASJID_GUID` - Your masjid ID from mymasjid.ca
- `ATHAN_TIMEZONE` - IANA timezone (default: Europe/Stockholm)

## Deployment to Raspberry Pi

1. Deploy:
```bash
./deploy.sh pi@raspberrypi.local
```

2. Enable auto-start:
```bash
ssh pi@raspberrypi.local
cd ~/athan
sudo cp athan.service /etc/systemd/system/
sudo systemctl enable athan
sudo systemctl start athan
```

3. Check status:
```bash
sudo systemctl status athan
```

## Test Mode

Schedule prayers at short intervals for testing:
```bash
./run_test.sh
```

## API

- `GET /api/health` - Status and next prayer time
- `POST /api/silent` - Stop current audio playback

