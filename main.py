"""Interactive Object Tracking Application - Main Entry Point."""
import sys
import os
import time
from typing import Optional, List, Tuple
import cv2
import numpy as np
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QFileDialog, QMessageBox,
                             QLabel, QFrame, QStatusBar)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QImage, QPixmap, QFont

from tracker import ObjectTracker
from video_processor import VideoProcessor
from ui_components import (VideoCanvas, StatsPanel, ControlBar, 
                          DARK_STYLESHEET, COLORS)
from utils import calculate_velocity, draw_path, is_valid_video, resize_frame


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("h-tracker-v1")
        self.setMinimumSize(1400, 900)
        self.setStyleSheet(DARK_STYLESHEET)
        
        # Core components
        self.video = VideoProcessor()
        self.tracker = ObjectTracker()
        
        # State
        self.is_playing = False
        self.is_selecting = False
        self.playback_speed = 1.0
        self.tracking_data: List[dict] = []
        self.position_history: List[Tuple[int, int]] = []
        self.show_path = True
        self.current_frame: Optional[np.ndarray] = None
        self.fps_counter = FPSCounter()
        
        self._setup_ui()
        self._setup_timer()
        self._connect_signals()
        
    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(12, 12, 12, 12)
        main_layout.setSpacing(12)
        
        # Left panel - Video and controls
        left_panel = QVBoxLayout()
        left_panel.setSpacing(12)
        
        # Top toolbar
        toolbar = self._create_toolbar()
        left_panel.addLayout(toolbar)
        
        # Video canvas
        self.canvas = VideoCanvas()
        self.canvas.selection_made.connect(self._on_selection)
        left_panel.addWidget(self.canvas, 1)
        
        # Control bar
        self.controls = ControlBar()
        self.controls.set_enabled(False)
        left_panel.addWidget(self.controls)
        
        main_layout.addLayout(left_panel, 1)
        
        # Right panel - Stats
        self.stats_panel = StatsPanel()
        main_layout.addWidget(self.stats_panel)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.status_bar.setStyleSheet(f"""
            background: {COLORS['surface']};
            color: {COLORS['text_dim']};
            border-top: 1px solid {COLORS['border']};
            padding: 6px;
            font-size: 11px;
            font-weight: 500;
        """)
        self.setStatusBar(self.status_bar)
        self._update_status("READY • Load a video to begin")
        
    def _create_toolbar(self) -> QHBoxLayout:
        toolbar = QHBoxLayout()
        toolbar.setSpacing(8)
        
        self.load_btn = QPushButton("LOAD VIDEO")
        self.load_btn.setStyleSheet(f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                           stop:0 {COLORS['accent']},
                                           stop:1 {COLORS['accent_hover']});
                color: {COLORS['bg_dark']};
                font-weight: 700;
                font-size: 11px;
                padding: 7px 18px;
                min-height: 30px;
                letter-spacing: 0.08em;
                border: none;
            }}
            QPushButton:hover {{
                background: {COLORS['accent_hover']};
                box-shadow: 0 0 15px {COLORS['accent']};
            }}
            QPushButton:pressed {{
                background: {COLORS['accent_dim']};
            }}
        """)
        self.load_btn.clicked.connect(self._load_video)
        
        self.select_btn = QPushButton("SELECT OBJECT")
        self.select_btn.setEnabled(False)
        self.select_btn.setMinimumHeight(30)
        self.select_btn.setStyleSheet(f"""
            QPushButton {{
                font-weight: 600;
                font-size: 11px;
                letter-spacing: 0.08em;
            }}
        """)
        self.select_btn.clicked.connect(self._start_selection)
        
        self.path_btn = QPushButton("PATH")
        self.path_btn.setCheckable(True)
        self.path_btn.setChecked(True)
        self.path_btn.setMinimumHeight(30)
        self.path_btn.setStyleSheet(f"""
            QPushButton {{
                font-weight: 600;
                font-size: 11px;
                letter-spacing: 0.08em;
                min-width: 60px;
            }}
        """)
        self.path_btn.clicked.connect(lambda: setattr(self, 'show_path', self.path_btn.isChecked()))
        
        for btn in [self.load_btn, self.select_btn, self.path_btn]:
            toolbar.addWidget(btn)
        toolbar.addStretch()
        
        return toolbar

    def _setup_timer(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self._process_frame)
        
    def _connect_signals(self):
        self.controls.play_clicked.connect(self._play)
        self.controls.pause_clicked.connect(self._pause)
        self.controls.restart_clicked.connect(self._restart)
        self.controls.seek_requested.connect(self._seek)
        self.controls.speed_changed.connect(self._set_speed)
        
    def _load_video(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Open Video", "sample_videos",
            "Video Files (*.mp4 *.avi *.mov *.mkv);;All Files (*)"
        )
        if not filepath:
            return
            
        if not is_valid_video(filepath):
            QMessageBox.warning(self, "Error", "Invalid or corrupted video file.")
            return
            
        self._pause()
        if self.video.load(filepath):
            self.tracker.reset()
            self.tracking_data.clear()
            self.position_history.clear()
            
            # Show first frame
            ret, frame = self.video.get_frame_at(0)
            if ret:
                self.current_frame = frame
                self._display_frame(frame)
                
            self.controls.set_enabled(True)
            self.select_btn.setEnabled(True)
            self._update_status(f"LOADED • {os.path.basename(filepath)}")
        else:
            QMessageBox.warning(self, "Error", "Failed to load video.")
            
    def _start_selection(self):
        if not self.video.is_loaded():
            return
        self._pause()
        self.video.seek(0)
        ret, frame = self.video.get_frame_at(0)
        if ret:
            self.current_frame = frame
            self._display_frame(frame)
            self.canvas.enable_selection(True)
            self.is_selecting = True
            self._update_status("DRAW • Select object to track")
            
    def _on_selection(self, bbox: tuple):
        self.canvas.enable_selection(False)
        self.is_selecting = False
        
        if self.current_frame is not None:
            if self.tracker.initialize(self.current_frame, bbox):
                self.tracking_data.clear()
                self.position_history.clear()
                self._update_status("READY • Press Play to start tracking")
                # Show initial bbox
                self._display_frame(self.current_frame)
            else:
                QMessageBox.warning(self, "Error", "Failed to initialize tracker.")
                
    def _play(self):
        if not self.video.is_loaded():
            return
        self.is_playing = True
        interval = int(1000 / (self.video.fps * self.playback_speed))
        self.timer.start(max(1, interval))
        self._update_status("PLAYING...")
        
    def _pause(self):
        self.is_playing = False
        self.timer.stop()
        self._update_status("PAUSED")
        
    def _restart(self):
        self._pause()
        self.video.restart()
        self.tracker.reset()
        self.tracking_data.clear()
        self.position_history.clear()
        ret, frame = self.video.get_frame_at(0)
        if ret:
            self.current_frame = frame
            self._display_frame(frame)
        self._update_status("RESTARTED • Select object to track")
        
    def _seek(self, percent: int):
        if not self.video.is_loaded():
            return
        frame_num = int((percent / 100) * self.video.total_frames)
        self.video.seek(frame_num)
        ret, frame = self.video.read_frame()
        if ret:
            self.current_frame = frame
            self._display_frame(frame)
            
    def _set_speed(self, speed: float):
        self.playback_speed = speed
        if self.is_playing:
            self._play()

    def _process_frame(self):
        self.fps_counter.tick()
        ret, frame = self.video.read_frame()
        
        if not ret:
            self._pause()
            self._update_status("VIDEO ENDED")
            return
            
        self.current_frame = frame.copy()
        display_frame = frame.copy()
        
        # Update tracker
        if self.tracker.is_tracking:
            success, bbox, confidence = self.tracker.update(frame)
            
            if success and bbox:
                x, y, w, h = bbox
                # Draw bounding box
                color = self._get_confidence_color(confidence)
                cv2.rectangle(display_frame, (x, y), (x + w, y + h), color, 2)
                
                # Draw label
                label = f"{confidence:.0%}"
                cv2.putText(display_frame, label, (x, y - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                
                # Track position
                center = self.tracker.get_center()
                if center:
                    self.position_history.append(center)
                    
                # Draw path
                if self.show_path and len(self.position_history) > 1:
                    display_frame = draw_path(display_frame, self.position_history)
                    
                # Record data
                self.tracking_data.append({
                    'frame': self.video.current_frame,
                    'x': x, 'y': y, 'width': w, 'height': h,
                    'confidence': round(confidence, 3)
                })
                
                # Update stats
                velocity = calculate_velocity(self.position_history, self.video.fps)
                self.stats_panel.update_stats(
                    self.video.current_frame, self.video.total_frames,
                    confidence, (x, y), (w, h), velocity, self.fps_counter.get_fps()
                )
            else:
                self._update_status("TRACKING LOST")
                
            
        self._display_frame(display_frame)
        self._update_progress()
        
    def _display_frame(self, frame: np.ndarray):
        # Resize for display
        display_frame, scale = resize_frame(frame, 
            self.canvas.width() - 20, self.canvas.height() - 20)
        
        # Calculate offset for centering
        h, w = display_frame.shape[:2]
        offset_x = (self.canvas.width() - w) // 2
        offset_y = (self.canvas.height() - h) // 2
        self.canvas.set_scale_info(scale, offset_x, offset_y)
        
        # Draw tracker bbox on paused frame
        if not self.is_playing and self.tracker.bbox:
            x, y, bw, bh = self.tracker.bbox
            sx, sy = int(x * scale), int(y * scale)
            sw, sh = int(bw * scale), int(bh * scale)
            cv2.rectangle(display_frame, (sx, sy), (sx + sw, sy + sh), 
                         (255, 217, 0), 2)  # Cyan color (BGR)
        
        # Convert to QImage
        rgb = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qimg = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimg)
        self.canvas.setPixmap(pixmap)
        
    def _get_confidence_color(self, confidence: float) -> tuple:
        """Get color based on confidence - cyan theme."""
        if confidence > 0.7:
            return (136, 255, 0)   
        elif confidence > 0.4:
            return (0, 170, 255)  
        return (73, 81, 248)      
        
    def _update_progress(self):
        progress = int(self.video.get_progress())
        current = self._format_time(self.video.get_current_time())
        total = self._format_time(self.video.get_duration())
        self.controls.set_progress(progress, current, total)
        
    def _format_time(self, seconds: float) -> str:
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins:02d}:{secs:02d}"
        
    def _update_status(self, message: str):
        self.status_bar.showMessage(message)
        
    def closeEvent(self, event):
        self._pause()
        self.video.release()
        event.accept()


class FPSCounter:
    """Simple FPS counter."""
    def __init__(self):
        self.times = []
        
    def tick(self):
        self.times.append(time.time())
        self.times = self.times[-30:]
        
    def get_fps(self) -> float:
        if len(self.times) < 2:
            return 0.0
        return len(self.times) / (self.times[-1] - self.times[0] + 0.001)


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
