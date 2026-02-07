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
        
        logging.info(f"Playing: {path} (vol={volume}, speed={speed})")
        
        with self._lock:
            self._stop_internal()
            
            try:
                play_path = path
                
                if speed != 1.0 or volume != 1.0:
                    try:
                        temp = NamedTemporaryFile(delete=False, suffix='.mp3')
                        temp.close()
                        self._temp_file = temp.name
                        
                        filters = []
                        if speed != 1.0:
                            filters.append(f'atempo={speed}')
                        if volume != 1.0:
                            filters.append(f'volume={volume}')
                        
                        result = subprocess.run([
                            'ffmpeg', '-i', str(path),
                            '-filter:a', ','.join(filters),
                            '-y', self._temp_file
                        ], capture_output=True, timeout=10)
                        
                        if result.returncode == 0:
                            play_path = Path(self._temp_file)
                        else:
                            self._cleanup_temp()
                    except Exception as e:
                        logging.warning(f"Audio processing failed: {e}")
                        self._cleanup_temp()
                
                logging.info(f"Playing processed: {play_path}")
                
                # Use mpg123 for playback (ffmpeg is for processing only)
                self._current_process = subprocess.Popen([
                    'mpg123', '-q', str(play_path)
                ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    
            except Exception as e:
                logging.error(f"Failed to play: {e}")
                self._cleanup_temp()
                raise

    def _stop_internal(self) -> None:
        """Internal stop without acquiring lock (caller must hold lock)"""
        if self._current_process:
            try:
                self._current_process.terminate()
                self._current_process.wait(timeout=2)
            except:
                try:
                    self._current_process.kill()
                except:
                    pass
            finally:
                self._current_process = None
        self._cleanup_temp()

    def _cleanup_temp(self) -> None:
        if self._temp_file:
            try:
                os.unlink(self._temp_file)
            except:
                pass
            self._temp_file = None

    def stop(self) -> None:
        with self._lock:
            self._stop_internal()
