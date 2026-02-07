import logging
import os
import subprocess
from pathlib import Path
from threading import Lock

class AudioPlayer:
    def __init__(self) -> None:
        self._lock = Lock()
        self._current_process = None

    def play(self, path: Path, speed: float = 1.0, volume: float = 1.0) -> None:
        if not path.exists():
            logging.warning(f"Audio file not found: {path}")
            return
        
        logging.info(f"Playing: {path} (vol={volume}, speed={speed})")
        
        with self._lock:
            self._stop_internal()
            
            try:
                play_path = path
                
                # Process speed changes (cache for reuse)
                if speed != 1.0:
                    cache_path = self._get_cache_path(path, speed)
                    if not cache_path.exists():
                        logging.info(f"Processing speed adjustment: {speed}x")
                        self._process_speed(path, cache_path, speed)
                    play_path = cache_path
                
                # Build mpg123 command with native volume control
                cmd = ['mpg123', '-q']
                
                if volume != 1.0:
                    scale = int(32768 * volume)
                    cmd.extend(['-f', str(scale)])
                
                cmd.append(str(play_path))
                
                logging.info(f"Playing: {play_path}")
                self._current_process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                    
            except Exception as e:
                logging.error(f"Failed to play: {e}")
                raise

    def _get_cache_path(self, original: Path, speed: float) -> Path:
        """Generate cache path for speed-adjusted audio"""
        cache_dir = original.parent / ".processed"
        cache_dir.mkdir(exist_ok=True)
        
        # Filename: original_s{speed}.mp3
        name = f"{original.stem}_s{speed}{original.suffix}"
        return cache_dir / name

    def _process_speed(self, input_path: Path, output_path: Path, speed: float) -> None:
        """Process audio file with speed adjustment using ffmpeg"""
        try:
            result = subprocess.run([
                'ffmpeg', '-i', str(input_path),
                '-filter:a', f'atempo={speed}',
                '-y', str(output_path)
            ], capture_output=True, timeout=30)
            
            if result.returncode != 0:
                logging.error(f"ffmpeg failed: {result.stderr.decode()}")
                raise RuntimeError("Audio processing failed")
                
        except subprocess.TimeoutExpired:
            logging.error("Audio processing timed out")
            if output_path.exists():
                output_path.unlink()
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

    def stop(self) -> None:
        with self._lock:
            self._stop_internal()
