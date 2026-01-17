"""Custom PyQt5 widgets and UI components with modern dark theme."""
from PyQt5.QtWidgets import (QWidget, QLabel, QSlider, QPushButton, QVBoxLayout, 
                             QHBoxLayout, QFrame, QComboBox, QProgressBar, QGroupBox)
from PyQt5.QtCore import Qt, pyqtSignal, QRect, QPoint
from PyQt5.QtGui import QPainter, QPen, QColor, QImage, QPixmap, QFont
import numpy as np

COLORS = {
    'bg_dark': '#0a0e27',
    'bg_medium': '#0f1419',
    'bg_light': '#1a1f2e',
    'accent': '#00d9ff',
    'accent_hover': '#00f0ff',
    'accent_dim': '#0099cc',
    'text': '#e6edf3',
    'text_dim': '#7d8590',
    'success': '#00ff88',
    'warning': '#ffaa00',
    'border': '#21262d',
    'surface': '#161b22',
    'glass': 'rgba(22, 27, 34, 0.7)'
}

DARK_STYLESHEET = f"""
QWidget {{
    background-color: {COLORS['bg_dark']};
    color: {COLORS['text']};
    font-family: 'Inter', 'SF Pro Display', 'Segoe UI', system-ui, sans-serif;
    font-size: 13px;
    letter-spacing: -0.01em;
}}
QPushButton {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                               stop:0 {COLORS['bg_light']},
                               stop:1 {COLORS['bg_medium']});
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 7px 16px;
    font-weight: 500;
    font-size: 12px;
    min-width: 70px;
    min-height: 30px;
    color: {COLORS['text']};
}}
QPushButton:hover {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                               stop:0 {COLORS['accent']},
                               stop:1 {COLORS['accent_dim']});
    border-color: {COLORS['accent']};
    color: {COLORS['bg_dark']};
    font-weight: 600;
}}
QPushButton:pressed {{
    background: {COLORS['accent_hover']};
    border-color: {COLORS['accent_hover']};
    transform: scale(0.98);
}}
QPushButton:disabled {{
    background: {COLORS['bg_medium']};
    border-color: {COLORS['border']};
    color: {COLORS['text_dim']};
}}
QPushButton:checked {{
    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                               stop:0 {COLORS['accent']},
                               stop:1 {COLORS['accent_dim']});
    border-color: {COLORS['accent']};
    color: {COLORS['bg_dark']};
    font-weight: 600;
}}
QSlider::groove:horizontal {{
    height: 3px;
    background: {COLORS['bg_medium']};
    border-radius: 2px;
    border: none;
}}
QSlider::handle:horizontal {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                               stop:0 {COLORS['accent']},
                               stop:1 {COLORS['accent_hover']});
    width: 14px;
    height: 14px;
    margin: -6px 0;
    border-radius: 7px;
    border: 2px solid {COLORS['bg_dark']};
    box-shadow: 0 0 8px {COLORS['accent']};
}}
QSlider::sub-page:horizontal {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                               stop:0 {COLORS['accent']},
                               stop:1 {COLORS['accent_hover']});
    border-radius: 2px;
}}
QComboBox {{
    background-color: {COLORS['bg_light']};
    border: 1px solid {COLORS['border']};
    border-radius: 6px;
    padding: 5px 10px;
    font-size: 11px;
    min-width: 90px;
    min-height: 26px;
}}
QComboBox:hover {{
    border-color: {COLORS['accent']};
}}
QComboBox::drop-down {{
    border: none;
    width: 28px;
}}
QComboBox::down-arrow {{
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 5px solid {COLORS['text_dim']};
    margin-right: 6px;
}}
QComboBox QAbstractItemView {{
    background-color: {COLORS['surface']};
    border: 1px solid {COLORS['accent']};
    border-radius: 6px;
    selection-background-color: {COLORS['accent']};
    selection-color: {COLORS['bg_dark']};
    padding: 4px;
    outline: none;
}}
QGroupBox {{
    border: 1px solid {COLORS['border']};
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 6px;
    font-weight: 600;
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    background-color: {COLORS['surface']};
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 6px;
    color: {COLORS['accent']};
    background-color: {COLORS['surface']};
}}
QProgressBar {{
    border: none;
    border-radius: 4px;
    background-color: {COLORS['bg_medium']};
    height: 6px;
    text-align: center;
    font-size: 9px;
    font-weight: 600;
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                               stop:0 {COLORS['accent']}, 
                               stop:1 {COLORS['accent_hover']});
    border-radius: 4px;
}}
QLabel {{
    background: transparent;
}}
QFrame {{
    border: none;
}}
"""


class VideoCanvas(QLabel):
    """Video display widget with selection overlay."""
    selection_made = pyqtSignal(tuple)  # (x, y, w, h)
    
    def __init__(self):
        super().__init__()
        self.setMinimumSize(640, 480)
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                       stop:0 {COLORS['bg_medium']},
                                       stop:1 {COLORS['bg_dark']});
            border: 1px solid {COLORS['border']};
            border-radius: 10px;
        """)
        
        self._selecting = False
        self._selection_enabled = False
        self._start_pos = QPoint()
        self._current_pos = QPoint()
        self._selection_rect = QRect()
        self._scale_factor = 1.0
        self._offset = QPoint(0, 0)
        
    def enable_selection(self, enabled: bool):
        """Enable/disable rectangle selection mode."""
        self._selection_enabled = enabled
        self.setCursor(Qt.CrossCursor if enabled else Qt.ArrowCursor)
        
    def set_scale_info(self, scale: float, offset_x: int, offset_y: int):
        """Set scale factor and offset for coordinate mapping."""
        self._scale_factor = scale
        self._offset = QPoint(offset_x, offset_y)

    def mousePressEvent(self, event):
        if self._selection_enabled and event.button() == Qt.LeftButton:
            self._selecting = True
            self._start_pos = event.pos()
            self._current_pos = event.pos()
            
    def mouseMoveEvent(self, event):
        if self._selecting:
            self._current_pos = event.pos()
            self._selection_rect = QRect(self._start_pos, self._current_pos).normalized()
            self.update()
            
    def mouseReleaseEvent(self, event):
        if self._selecting and event.button() == Qt.LeftButton:
            self._selecting = False
            rect = QRect(self._start_pos, self._current_pos).normalized()
            if rect.width() > 10 and rect.height() > 10:
                x = int((rect.x() - self._offset.x()) / self._scale_factor)
                y = int((rect.y() - self._offset.y()) / self._scale_factor)
                w = int(rect.width() / self._scale_factor)
                h = int(rect.height() / self._scale_factor)
                self.selection_made.emit((x, y, w, h))
            self._selection_rect = QRect()
            self.update()
            
    def paintEvent(self, event):
        super().paintEvent(event)
        if not self._selection_rect.isNull():
            painter = QPainter(self)
            # Neon glow effect
            pen = QPen(QColor(COLORS['accent']), 2, Qt.SolidLine)
            painter.setPen(pen)
            painter.setBrush(QColor(0, 217, 255, 30))
            painter.drawRect(self._selection_rect)
            # Inner glow
            pen2 = QPen(QColor(0, 240, 255, 150), 1, Qt.DashLine)
            painter.setPen(pen2)
            inner_rect = self._selection_rect.adjusted(1, 1, -1, -1)
            painter.drawRect(inner_rect)


class StatsPanel(QFrame):
    """Side panel showing tracking statistics."""
    
    def __init__(self):
        super().__init__()
        self.setFixedWidth(250)
        self.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                           stop:0 {COLORS['surface']},
                                           stop:1 {COLORS['bg_medium']});
                border: 1px solid {COLORS['border']};
                border-radius: 10px;
                padding: 6px;
            }}
        """)
        self._setup_ui()
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.setContentsMargins(10, 10, 10, 10)
        
        # Title with tech styling
        title = QLabel("TRACKING STATS")
        title.setFont(QFont('Inter', 11, QFont.Bold))
        title.setStyleSheet(f"""
            color: {COLORS['accent']};
            letter-spacing: 0.1em;
            padding: 4px 0;
            border-bottom: 1px solid {COLORS['border']};
            margin-bottom: 4px;
        """)
        layout.addWidget(title)
        
        stats_group = QGroupBox("Current Status")
        stats_layout = QVBoxLayout(stats_group)
        stats_layout.setContentsMargins(8, 8, 8, 8)
        stats_layout.setSpacing(6)
        
        self.frame_label = self._create_stat_label("Frame", "0 / 0")
        self.confidence_label = self._create_stat_label("Confidence", "0%")
        self.position_label = self._create_stat_label("Position", "X: 0, Y: 0")
        self.size_label = self._create_stat_label("Size", "W: 0, H: 0")
        self.velocity_label = self._create_stat_label("Velocity", "0 px/s")
        self.fps_label = self._create_stat_label("FPS", "0")
        
        for label in [self.frame_label, self.confidence_label, self.position_label,
                      self.size_label, self.velocity_label, self.fps_label]:
            stats_layout.addWidget(label)
        
        layout.addWidget(stats_group)
        
        conf_group = QGroupBox("Confidence")
        conf_layout = QVBoxLayout(conf_group)
        conf_layout.setContentsMargins(8, 6, 8, 6)
        self.confidence_bar = QProgressBar()
        self.confidence_bar.setRange(0, 100)
        self.confidence_bar.setValue(0)
        self.confidence_bar.setStyleSheet(f"""
            QProgressBar {{
                height: 10px;
                border-radius: 5px;
                background-color: {COLORS['bg_medium']};
                text-align: center;
                font-weight: 700;
                font-size: 9px;
                color: {COLORS['bg_dark']};
            }}
            QProgressBar::chunk {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                           stop:0 {COLORS['accent']},
                                           stop:1 {COLORS['accent_hover']});
                border-radius: 5px;
                box-shadow: 0 0 10px {COLORS['accent']};
            }}
        """)
        conf_layout.addWidget(self.confidence_bar)
        layout.addWidget(conf_group)
        
        layout.addStretch()
        
    def _create_stat_label(self, name: str, value: str) -> QLabel:
        label = QLabel(f"{name}: {value}")
        label.setFont(QFont('Inter', 10))
        label.setStyleSheet(f"""
            padding: 5px 10px;
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                       stop:0 {COLORS['bg_medium']},
                                       stop:1 {COLORS['bg_light']});
            border-left: 2px solid {COLORS['accent']};
            border-radius: 4px;
            margin: 1px 0;
            color: {COLORS['text']};
        """)
        return label
        
    def update_stats(self, frame: int, total: int, confidence: float, 
                     pos: tuple, size: tuple, velocity: tuple, fps: float):
        self.frame_label.setText(f"Frame: {frame} / {total}")
        self.confidence_label.setText(f"Confidence: {confidence:.1%}")
        self.position_label.setText(f"Position: X: {pos[0]}, Y: {pos[1]}")
        self.size_label.setText(f"Size: W: {size[0]}, H: {size[1]}")
        self.velocity_label.setText(f"Velocity: {velocity[0]:.0f}, {velocity[1]:.0f} px/s")
        self.fps_label.setText(f"FPS: {fps:.1f}")
        self.confidence_bar.setValue(int(confidence * 100))


class ControlBar(QFrame):
    """Playback control bar with modern styling."""
    
    play_clicked = pyqtSignal()
    pause_clicked = pyqtSignal()
    restart_clicked = pyqtSignal()
    seek_requested = pyqtSignal(int)
    speed_changed = pyqtSignal(float)
    
    def __init__(self):
        super().__init__()
        self.setFixedHeight(85)
        self.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                       stop:0 {COLORS['surface']},
                                       stop:1 {COLORS['bg_medium']});
            border: 1px solid {COLORS['border']};
            border-radius: 10px;
        """)
        self._setup_ui()
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 6, 14, 6)
        layout.setSpacing(4)
        
        self.progress_slider = QSlider(Qt.Horizontal)
        self.progress_slider.setRange(0, 100)
        self.progress_slider.sliderReleased.connect(self._on_seek)
        layout.addWidget(self.progress_slider)
        
        time_layout = QHBoxLayout()
        self.time_label = QLabel("00:00 / 00:00")
        self.time_label.setStyleSheet(f"""
            color: {COLORS['text_dim']};
            font-size: 10px;
            font-weight: 500;
            letter-spacing: 0.05em;
        """)
        time_layout.addWidget(self.time_label)
        time_layout.addStretch()
        layout.addLayout(time_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(8)
        
        self.restart_btn = QPushButton("RESTART")
        self.play_btn = QPushButton("PLAY")
        self.pause_btn = QPushButton("PAUSE")
        
        for btn in [self.restart_btn, self.play_btn, self.pause_btn]:
            btn.setMinimumWidth(60)
            btn.setMaximumHeight(28)
            btn.setStyleSheet(f"""
                QPushButton {{
                    font-weight: 600;
                    font-size: 10px;
                    padding: 5px 12px;
                    letter-spacing: 0.08em;
                }}
            """)
        
        self.restart_btn.clicked.connect(self.restart_clicked.emit)
        self.play_btn.clicked.connect(self.play_clicked.emit)
        self.pause_btn.clicked.connect(self.pause_clicked.emit)
        
        btn_layout.addWidget(self.restart_btn)
        btn_layout.addWidget(self.play_btn)
        btn_layout.addWidget(self.pause_btn)
        btn_layout.addStretch()
        
        speed_label = QLabel("SPEED")
        speed_label.setStyleSheet(f"""
            font-size: 9px;
            font-weight: 700;
            letter-spacing: 0.1em;
            color: {COLORS['text_dim']};
        """)
        self.speed_combo = QComboBox()
        self.speed_combo.addItems(["0.25x", "0.5x", "1x", "1.5x", "2x"])
        self.speed_combo.setCurrentIndex(2)
        self.speed_combo.currentTextChanged.connect(self._on_speed_change)
        self.speed_combo.setMaximumWidth(75)
        
        btn_layout.addWidget(speed_label)
        btn_layout.addWidget(self.speed_combo)
        
        layout.addLayout(btn_layout)
        
    def _on_seek(self):
        self.seek_requested.emit(self.progress_slider.value())
        
    def _on_speed_change(self, text: str):
        speed = float(text.replace('x', ''))
        self.speed_changed.emit(speed)
        
    def set_progress(self, value: int, current_time: str, total_time: str):
        self.progress_slider.blockSignals(True)
        self.progress_slider.setValue(value)
        self.progress_slider.blockSignals(False)
        self.time_label.setText(f"{current_time} / {total_time}")
        
    def set_enabled(self, enabled: bool):
        self.progress_slider.setEnabled(enabled)
        self.play_btn.setEnabled(enabled)
        self.pause_btn.setEnabled(enabled)
        self.restart_btn.setEnabled(enabled)
