"""
Animated Widgets - Custom widgets with smooth animations
"""
from PySide6.QtWidgets import QPushButton, QFrame, QGraphicsOpacityEffect, QMessageBox
from PySide6.QtCore import QPropertyAnimation, QEasingCurve, QPoint, Property, QTimer
from PySide6.QtGui import QColor


class AnimatedButton(QPushButton):
    """Button with hover animation"""
    
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self._animation = None
        
    def enterEvent(self, event):
        """Animate on hover"""
        super().enterEvent(event)
        # Scale effect would require QGraphicsView, so we'll use opacity
        
    def leaveEvent(self, event):
        """Animate on leave"""
        super().leaveEvent(event)


class FadeInWidget(QFrame):
    """Widget that fades in when shown"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        self.opacity_effect.setOpacity(0)
        
    def showEvent(self, event):
        """Fade in animation"""
        super().showEvent(event)
        self.fade_in()
    
    def fade_in(self):
        """Animate fade in"""
        self.animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.animation.setDuration(400)
        self.animation.setStartValue(0)
        self.animation.setEndValue(1)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.start()


class SlideInWidget(QFrame):
    """Widget that slides in from the side"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._start_pos = None
        
    def showEvent(self, event):
        """Slide in animation"""
        super().showEvent(event)
        if self._start_pos is None:
            self._start_pos = self.pos()
            # Start from right
            self.move(self.pos().x() + 50, self.pos().y())
            self.slide_in()
    
    def slide_in(self):
        """Animate slide in"""
        self.animation = QPropertyAnimation(self, b"pos")
        self.animation.setDuration(300)
        self.animation.setStartValue(self.pos())
        self.animation.setEndValue(self._start_pos)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.start()


class ModernMessageBox:
    """Modern styled message boxes"""
    
    @staticmethod
    def info(parent, title, message):
        """Show info message"""
        msg = QMessageBox(parent)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            QMessageBox QLabel {
                color: #3498db;
                font-size: 14px;
            }
            QMessageBox QPushButton {
                background-color: #3498db;
                color: white;
                border-radius: 6px;
                padding: 8px 20px;
                min-width: 80px;
            }
            QMessageBox QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        msg.exec()

    @staticmethod
    def success(parent, title, message):
        """Show success message"""
        msg = QMessageBox(parent)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            QMessageBox QLabel {
                color: #27ae60;
                font-size: 14px;
            }
            QMessageBox QPushButton {
                background-color: #27ae60;
                color: white;
                border-radius: 6px;
                padding: 8px 20px;
                min-width: 80px;
            }
            QMessageBox QPushButton:hover {
                background-color: #229954;
            }
        """)
        msg.exec()
    
    @staticmethod
    def error(parent, title, message):
        """Show error message"""
        msg = QMessageBox(parent)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            QMessageBox QLabel {
                color: #e74c3c;
                font-size: 14px;
            }
            QMessageBox QPushButton {
                background-color: #e74c3c;
                color: white;
                border-radius: 6px;
                padding: 8px 20px;
                min-width: 80px;
            }
            QMessageBox QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        msg.exec()
    
    @staticmethod
    def warning(parent, title, message):
        """Show warning message"""
        msg = QMessageBox(parent)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            QMessageBox QLabel {
                color: #f39c12;
                font-size: 14px;
            }
            QMessageBox QPushButton {
                background-color: #f39c12;
                color: white;
                border-radius: 6px;
                padding: 8px 20px;
                min-width: 80px;
            }
            QMessageBox QPushButton:hover {
                background-color: #e67e22;
            }
        """)
        msg.exec()
    
    @staticmethod
    def question(parent, title, message):
        """Show question dialog"""
        msg = QMessageBox(parent)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setStyleSheet("""
            QMessageBox {
                background-color: white;
            }
            QMessageBox QLabel {
                color: #2d3748;
                font-size: 14px;
            }
            QMessageBox QPushButton {
                background-color: #3498db;
                color: white;
                border-radius: 6px;
                padding: 8px 20px;
                min-width: 80px;
            }
            QMessageBox QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        return msg.exec()


class Toast(QFrame):
    """Toast notification"""
    
    def __init__(self, message, parent=None, toast_type="info"):
        super().__init__(parent)
        self.setup_ui(message, toast_type)
        
    def setup_ui(self, message, toast_type):
        """Setup toast UI"""
        from PySide6.QtWidgets import QLabel, QHBoxLayout
        
        colors = {
            "success": "#27ae60",
            "error": "#e74c3c",
            "warning": "#f39c12",
            "info": "#3498db"
        }
        
        color = colors.get(toast_type, "#3498db")
        
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 8px;
                padding: 12px 20px;
            }}
            QLabel {{
                color: white;
                font-size: 14px;
                font-weight: 500;
            }}
        """)
        
        layout = QHBoxLayout(self)
        label = QLabel(message)
        layout.addWidget(label)
        
        # Auto-hide after 3 seconds
        QTimer.singleShot(3000, self.hide_toast)
    
    def hide_toast(self):
        """Hide toast with animation"""
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        
        self.animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.animation.setDuration(300)
        self.animation.setStartValue(1)
        self.animation.setEndValue(0)
        self.animation.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.animation.finished.connect(self.deleteLater)
        self.animation.start()
