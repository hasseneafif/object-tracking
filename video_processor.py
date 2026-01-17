"""Video I/O and frame handling for object tracking application."""
import cv2
import numpy as np
from typing import Optional, Tuple, Generator
import threading
from queue import Queue


class VideoProcessor:
    """Handles video loading, playback, and frame management."""
    
    def __init__(self):
        self.cap: Optional[cv2.VideoCapture] = None
        self.filepath: str = ""
        self.total_frames: int = 0
        self.fps: float = 30.0
        self.width: int = 0
        self.height: int = 0
        self.current_frame: int = 0
        self._frame_cache: Optional[np.ndarray] = None
        self._lock = threading.Lock()
        
    def load(self, filepath: str) -> bool:
        """Load video file and extract metadata."""
        try:
            self.release()
            self.cap = cv2.VideoCapture(filepath)
            if not self.cap.isOpened():
                return False
            
            self.filepath = filepath
            self.total_frames = int(self.cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30.0
            self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            self.current_frame = 0
            return True
        except Exception as e:
            print(f"Video load error: {e}")
            return False
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """Read next frame from video."""
        if self.cap is None:
            return False, None
        with self._lock:
            ret, frame = self.cap.read()
            if ret:
                self.current_frame = int(self.cap.get(cv2.CAP_PROP_POS_FRAMES))
                self._frame_cache = frame.copy()
            return ret, frame
    
    def get_frame_at(self, frame_num: int) -> Tuple[bool, Optional[np.ndarray]]:
        """Get specific frame by number."""
        if self.cap is None or frame_num < 0 or frame_num >= self.total_frames:
            return False, None
        with self._lock:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
            ret, frame = self.cap.read()
            if ret:
                self.current_frame = frame_num
                self._frame_cache = frame.copy()
            return ret, frame
    
    def seek(self, frame_num: int) -> bool:
        """Seek to specific frame."""
        if self.cap is None:
            return False
        frame_num = max(0, min(frame_num, self.total_frames - 1))
        with self._lock:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, frame_num)
            self.current_frame = frame_num
        return True
    
    def restart(self):
        """Restart video from beginning."""
        self.seek(0)
    
    def get_progress(self) -> float:
        """Get playback progress as percentage."""
        if self.total_frames == 0:
            return 0.0
        return (self.current_frame / self.total_frames) * 100
    
    def get_duration(self) -> float:
        """Get video duration in seconds."""
        if self.fps == 0:
            return 0.0
        return self.total_frames / self.fps
    
    def get_current_time(self) -> float:
        """Get current playback time in seconds."""
        if self.fps == 0:
            return 0.0
        return self.current_frame / self.fps
    
    def release(self):
        """Release video resources."""
        if self.cap is not None:
            self.cap.release()
            self.cap = None
        self._frame_cache = None
    
    def is_loaded(self) -> bool:
        """Check if video is loaded."""
        return self.cap is not None and self.cap.isOpened()
    
    def get_cached_frame(self) -> Optional[np.ndarray]:
        """Get last read frame from cache."""
        return self._frame_cache.copy() if self._frame_cache is not None else None


class VideoWriter:
    """Handles video output with tracking overlay."""
    
    def __init__(self):
        self.writer: Optional[cv2.VideoWriter] = None
        self.filepath: str = ""
        
    def start(self, filepath: str, fps: float, width: int, height: int) -> bool:
        """Start video writer."""
        try:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            self.writer = cv2.VideoWriter(filepath, fourcc, fps, (width, height))
            self.filepath = filepath
            return self.writer.isOpened()
        except Exception as e:
            print(f"Video writer error: {e}")
            return False
    
    def write_frame(self, frame: np.ndarray):
        """Write frame to output video."""
        if self.writer is not None:
            self.writer.write(frame)
    
    def release(self):
        """Release video writer."""
        if self.writer is not None:
            self.writer.release()
            self.writer = None
