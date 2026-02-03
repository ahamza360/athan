import logging
import os
import shutil
import subprocess
import sys
from pathlib import Path
from threading import Lock

# ALSA audio device (e.g., "plughw:2,0" for USB audio)
AUDIO_DEVICE = os.environ.get("ATHAN_AUDIO_DEVICE", "plughw:2,0")


class AudioPlayer:
    def __init__(self) -> None:
        self._proc: subprocess.Popen | None = None
        self._lock = Lock()

    def play(self, path: Path) -> None:
        if not path.exists():
            return
        with self._lock:
            self._stop_locked()
            cmd = self._command_for(path)
            if cmd is None:
                logging.warning("No available audio player for %s", path)
                return
            self._proc = subprocess.Popen(cmd)

    def stop(self) -> None:
        with self._lock:
            self._stop_locked()

    def _stop_locked(self) -> None:
        if self._proc is None:
            return
        self._proc.terminate()
        try:
            self._proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self._proc.kill()
            self._proc.wait(timeout=2)
        finally:
            self._proc = None

    def _command_for(self, path: Path) -> list[str] | None:
        ext = path.suffix.lower()
        if ext == ".mp3":
            if shutil.which("mpg123"):
                return ["mpg123", "-q", "-a", AUDIO_DEVICE, str(path)]
            if sys.platform == "darwin" and shutil.which("afplay"):
                return ["afplay", str(path)]
            return None
        if ext == ".wav":
            if shutil.which("aplay"):
                return ["aplay", "-q", "-D", AUDIO_DEVICE, str(path)]
            if sys.platform == "darwin" and shutil.which("afplay"):
                return ["afplay", str(path)]
            return None
        return None
