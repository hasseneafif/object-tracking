"""Object tracking logic using OpenCV CSRT tracker."""
import cv2
import numpy as np
from typing import Tuple, Optional


class ObjectTracker:
    """Handles object tracking with CSRT algorithm."""
    
    def __init__(self):
        self.tracker = None
        self.bbox: Optional[Tuple[int, int, int, int]] = None
        self.confidence: float = 0.0
        self.is_tracking: bool = False
        self.lost_frames: int = 0
        self.max_lost_frames: int = 30
        
    def _create_tracker(self):
        """Create CSRT tracker instance."""
        return cv2.legacy.TrackerCSRT_create()
    
    def initialize(self, frame: np.ndarray, bbox: Tuple[int, int, int, int]) -> bool:
        """Initialize tracker with frame and bounding box (x, y, w, h)."""
        try:
            self.tracker = self._create_tracker()
            self.bbox = bbox
            success = self.tracker.init(frame, bbox)
            self.is_tracking = success
            self.confidence = 1.0 if success else 0.0
            self.lost_frames = 0
            return success
        except Exception as e:
            print(f"Tracker init error: {e}")
            return False
    
    def update(self, frame: np.ndarray) -> Tuple[bool, Optional[Tuple[int, int, int, int]], float]:
        """Update tracker with new frame. Returns (success, bbox, confidence)."""
        if not self.is_tracking or self.tracker is None:
            return False, None, 0.0
        
        try:
            success, bbox = self.tracker.update(frame)
            if success:
                self.bbox = tuple(map(int, bbox))
                self.lost_frames = 0
                self.confidence = self._estimate_confidence(frame)
            else:
                self.lost_frames += 1
                if self.lost_frames > self.max_lost_frames:
                    self.is_tracking = False
                self.confidence = max(0, 1.0 - (self.lost_frames / self.max_lost_frames))
            
            return success, self.bbox if success else None, self.confidence
        except Exception as e:
            print(f"Tracker update error: {e}")
            return False, None, 0.0
    
    def _estimate_confidence(self, frame: np.ndarray) -> float:
        """Estimate tracking confidence based on bbox validity."""
        if self.bbox is None:
            return 0.0
        x, y, w, h = self.bbox
        h_frame, w_frame = frame.shape[:2]
        
        if x < 0 or y < 0 or x + w > w_frame or y + h > h_frame:
            return 0.5
        if w < 10 or h < 10:
            return 0.3
        return min(1.0, 0.8 + (0.2 * (1 - self.lost_frames / 10)))
    
    def reset(self):
        """Reset tracker state."""
        self.tracker = None
        self.bbox = None
        self.confidence = 0.0
        self.is_tracking = False
        self.lost_frames = 0
    
    def get_center(self) -> Optional[Tuple[int, int]]:
        """Get center point of current bounding box."""
        if self.bbox is None:
            return None
        x, y, w, h = self.bbox
        return (x + w // 2, y + h // 2)
