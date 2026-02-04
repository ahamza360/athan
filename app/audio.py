import logging
import os
from pathlib import Path
from threading import Lock

import pygame


class AudioPlayer:
    def __init__(self) -> None:
        self._lock = Lock()
        self._initialized = False

    def _ensure_init(self) -> bool:
        if self._initialized:
            return True
        try:
            # Try real audio first, fall back to dummy only if needed
            pygame.mixer.init()
            self._initialized = True
            return True
        except pygame.error:
            try:
                os.environ["SDL_AUDIODRIVER"] = "dummy"
                pygame.mixer.init()
                self._initialized = True
                logging.debug("Audio device not available, using silent mode")
                return True
            except pygame.error as e:
                logging.debug("Audio not available: %s", e)
                return False

    def play(self, path: Path) -> None:
        if not path.exists():
            return
        with self._lock:
            if not self._ensure_init():
                return
            try:
                pygame.mixer.music.load(str(path))
                pygame.mixer.music.play()
            except pygame.error as e:
                logging.debug("Failed to play %s: %s", path, e)

    def stop(self) -> None:
        with self._lock:
            if self._initialized:
                pygame.mixer.music.stop()
