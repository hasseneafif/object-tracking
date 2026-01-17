"""Helper functions and export logic for object tracking application."""
import csv
import os
from datetime import datetime
from typing import List, Tuple, Optional
import cv2
import numpy as np


def export_to_csv(tracking_data: List[dict], output_path: str) -> bool:
    """Export tracking data to CSV file."""
    try:
        with open(output_path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['frame', 'x', 'y', 'width', 'height', 'confidence'])
            writer.writeheader()
            writer.writerows(tracking_data)
        return True
    except Exception as e:
        print(f"Export error: {e}")
        return False


def generate_output_filename(prefix: str, extension: str) -> str:
    """Generate timestamped output filename."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{prefix}_{timestamp}.{extension}"


def calculate_velocity(positions: List[Tuple[int, int]], fps: float) -> Tuple[float, float]:
    """Calculate object velocity from position history."""
    if len(positions) < 2 or fps <= 0:
        return (0.0, 0.0)
    dx = positions[-1][0] - positions[-2][0]
    dy = positions[-1][1] - positions[-2][1]
    return (dx * fps, dy * fps)


def draw_path(frame: np.ndarray, positions: List[Tuple[int, int]], color: Tuple[int, int, int] = (255, 217, 0), max_points: int = 100) -> np.ndarray:
    """Draw tracking path on frame."""
    if len(positions) < 2:
        return frame
    points = positions[-max_points:]
    for i in range(1, len(points)):
        alpha = i / len(points)
        thickness = max(1, int(3 * alpha))
        cv2.line(frame, points[i-1], points[i], color, thickness)
    return frame


def is_valid_video(path: str) -> bool:
    """Check if file is a valid video."""
    if not os.path.exists(path):
        return False
    valid_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv'}
    ext = os.path.splitext(path)[1].lower()
    if ext not in valid_extensions:
        return False
    cap = cv2.VideoCapture(path)
    valid = cap.isOpened() and cap.get(cv2.CAP_PROP_FRAME_COUNT) > 0
    cap.release()
    return valid


def resize_frame(frame: np.ndarray, max_width: int = 1280, max_height: int = 720) -> Tuple[np.ndarray, float]:
    """Resize frame maintaining aspect ratio, return frame and scale factor."""
    h, w = frame.shape[:2]
    scale = min(max_width / w, max_height / h, 1.0)
    if scale < 1.0:
        new_w, new_h = int(w * scale), int(h * scale)
        return cv2.resize(frame, (new_w, new_h)), scale
    return frame, 1.0
