import logging
import os
import subprocess
from pathlib import Path
from threading import Lock
from tempfile import NamedTemporaryFile

class AudioPlayer:
    def __init__(self) -> None:
        self._lock = Lock()
        self._current_process = None
        self._temp_file = None

    def play(self, path: Path, speed: float = 1.0, volume: float = 1.0) -> None:
        if not path.exists():
            logging.warning(f"Audio file not found: {path}")
            return
        
        # Stop any current playback first
        self.stop()
        
        with self._lock:
            try:
                play_path = path
                
                # If speed or volume is not default, use ffmpeg to process audio
                if speed != 1.0 or volume != 1.0:
                    try:
                        temp = NamedTemporaryFile(delete=False, suffix='.mp3')
                        temp.close()
                        self._temp_file = temp.name
                        
                        # Build filter string
                        filters = []
                        if speed != 1.0:
                            filters.append(f'atempo={speed}')
                        if volume != 1.0:
                            filters.append(f'volume={volume}')
                        
                        filter_str = ','.join(filters)
                        
                        logging.info(f"Processing audio: speed={speed}x, volume={volume}")
                        result = subprocess.run([
                            'ffmpeg', '-i', str(path),
                            '-filter:a', filter_str,
                            '-y', self._temp_file
                        ], capture_output=True, timeout=10)
                        
                        if result.returncode == 0:
                            play_path = Path(self._temp_file)
                        else:
                            logging.warning("Audio processing failed, using original")
                            self._cleanup_temp_unlocked()
                    except Exception as e:
                        logging.warning(f"Audio processing failed: {e}")
                        self._cleanup_temp_unlocked()
                
                logging.info(f"Playing: {play_path}")
                
                # Use afplay on macOS
                if os.path.exists('/usr/bin/afplay'):
                    self._current_process = subprocess.Popen([
                        'afplay', str(play_path)
                    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    # Fallback to ffplay
                    self._current_process = subprocess.Popen([
                        'ffplay', '-nodisp', '-autoexit', str(play_path)
                    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                
                logging.info("Audio started")
            except Exception as e:
                logging.error(f"Failed to play: {e}")
                self._cleanup_temp_unlocked()
                
                logging.info("Audio started")
            except Exception as e:
                logging.error(f"Failed to play: {e}")
                self._cleanup_temp_unlocked()

    def _cleanup_temp_unlocked(self) -> None:
        """Cleanup temp file without acquiring lock (must be called within lock)"""
        if self._temp_file:
            try:
                os.unlink(self._temp_file)
            except:
                pass
            self._temp_file = None

    def stop(self) -> None:
        with self._lock:
            if self._current_process:
                try:
                    self._current_process.terminate()
                    try:
                        self._current_process.wait(timeout=2)
                    except subprocess.TimeoutExpired:
                        self._current_process.kill()
                        self._current_process.wait()
                except Exception as e:
                    logging.debug(f"Error stopping audio: {e}")
                finally:
                    self._current_process = None
            
            self._cleanup_temp_unlocked()
