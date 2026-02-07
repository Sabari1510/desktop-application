"""
Modern UI Components Library
Reusable components with modern styling for the inventory management system
"""
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QRect, QSize, QTimer
from PySide6.QtGui import QFont, QColor, QIcon, QPainter, QPen
from ui.styles.design_tokens import Colors, Typography, Spacing, BorderRadius, Animations
from ui.icons import Icons


class StatsCard(QFrame):
    """Modern statistics card with icon, title, value, and change indicator"""
    
    def __init__(self, title, value, change="", icon="📊", parent=None):
        super().__init__(parent)
        self.setProperty("class", "statsCard")
        self.setObjectName("statsCard")
        self.setup_ui(title, value, change, icon)
    
    def setup_ui(self, title, value, change, icon):
        layout = QVBoxLayout(self)
        layout.setSpacing(Spacing.SM)
        
        # Header with icon and title
        header = QHBoxLayout()
        header.setSpacing(Spacing.MD)
        
        icon_label = QLabel(icon)
        icon_label.setProperty("class", "cardIcon")
        icon_label.setStyleSheet(f"font-size: 24px;")
        
        title_label = QLabel(title)
        title_label.setProperty("class", "cardTitle")
        
        header.addWidget(icon_label)
        header.addWidget(title_label)
        header.addStretch()
        
        # Value
        value_label = QLabel(str(value))
        value_label.setProperty("class", "cardValue")
        
        # Change indicator
        if change:
            is_positive = not change.startswith('-')
            change_text = f"↑ {change}" if is_positive else f"↓ {change.lstrip('-')}"
            change_label = QLabel(change_text)
            change_label.setProperty("class", "cardChange")
            if not is_positive:
                change_label.setProperty("negative", "true")
        else:
            change_label = QLabel("")
        
        layout.addLayout(header)
        layout.addWidget(value_label)
        if change:
            layout.addWidget(change_label)
        layout.addStretch()
    
    def update_value(self, value, change=""):
        """Update the card value and change"""
        # Find and update the value label
        value_label = self.findChild(QLabel, "cardValue")
        if value_label:
            value_label.setText(str(value))


class ModernTableWidget(QTableWidget):
    """Enhanced table widget with modern styling"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_table()
    
    def setup_table(self):
        # Table settings
        self.setAlternatingRowColors(False)
        self.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.verticalHeader().setVisible(False)
        self.setShowGrid(False)
        self.setSortingEnabled(True)
        
        # Row height
        self.verticalHeader().setDefaultSectionSize(48)
        
        # Header
        header = self.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header.setStretchLastSection(True)


class SearchBox(QFrame):
    """Modern search input with integrated icon"""
    
    def __init__(self, placeholder="Search...", parent=None):
        super().__init__(parent)
        self.setObjectName("searchContainer")
        self.setFixedWidth(320)
        self.setFixedHeight(40)
        self.setup_ui(placeholder)
        
    def setup_ui(self, placeholder):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(Spacing.MD, 0, Spacing.MD, 0)
        layout.setSpacing(Spacing.SM)
        
        # Search icon
        from ui.icons import Icons
        search_icon = QLabel(Icons.SEARCH)
        search_icon.setFont(QFont("Segoe UI Symbol", 12))
        search_icon.setStyleSheet("color: #64748B; background: transparent; border: none;")
        search_icon.setFixedSize(24, 24)
        search_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(search_icon)
        
        # Search input
        self.search_input = QLineEdit()
        self.search_input.setObjectName("searchBox")
        self.search_input.setPlaceholderText(placeholder)
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setStyleSheet("background: transparent; border: none; padding: 0; min-width: 0;")
        layout.addWidget(self.search_input)
    
    def text(self):
        return self.search_input.text()
    
    def textChanged(self):
        return self.search_input.textChanged


class StatusBadge(QLabel):
    """Color-coded status badge"""
    
    def __init__(self, status, parent=None):
        super().__init__(parent)
        self.setProperty("class", "badge")
        self.set_status(status)
    
    def set_status(self, status):
        status_lower = str(status).lower()
        
        if any(word in status_lower for word in ["good", "in stock", "active", "completed"]):
            self.setText("● Good")
            self.setProperty("status", "good")
        elif any(word in status_lower for word in ["low", "warning", "pending"]):
            self.setText("● Low Stock")
            self.setProperty("status", "low")
        elif any(word in status_lower for word in ["critical", "out of stock", "error"]):
            self.setText("● Critical")
            self.setProperty("status", "critical")
        else:
            self.setText(f"● {status}")
            self.setProperty("status", "active")
        
        # Force style refresh
        self.style().unpolish(self)
        self.style().polish(self)


class ModernDialog(QDialog):
    """Modern styled dialog window"""
    
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(500)
        self.setup_ui(title)
    
    def setup_ui(self, title):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Title bar
        title_label = QLabel(title)
        title_label.setProperty("class", "dialogTitle")
        
        # Content area
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(Spacing.XL, Spacing.XL, Spacing.XL, Spacing.XL)
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | 
            QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        
        # Style buttons
        ok_button = button_box.button(QDialogButtonBox.StandardButton.Ok)
        ok_button.setProperty("class", "primary")
        
        cancel_button = button_box.button(QDialogButtonBox.StandardButton.Cancel)
        cancel_button.setProperty("class", "secondary")
        
        layout.addWidget(title_label)
        layout.addWidget(self.content_widget)
        layout.addWidget(button_box)


class ModernButton(QPushButton):
    """Enhanced button with hover animation"""
    
    def __init__(self, text, button_type="primary", parent=None):
        super().__init__(text, parent)
        self.setProperty("class", button_type)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(40)


class IconButton(QPushButton):
    """Icon-only button for actions"""
    
    def __init__(self, icon_text, tooltip="", parent=None):
        super().__init__(icon_text, parent)
        self.setProperty("class", "iconButton")
        if tooltip:
            self.setToolTip(tooltip)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(44, 44)

class ModernToolbar(QFrame):
    """Standardized toolbar with integrated search and action buttons"""
    
    def __init__(self, search_placeholder="Search...", parent=None):
        super().__init__(parent)
        self.setObjectName("toolbarCard")
        self.setFixedHeight(70)
        self.setup_ui(search_placeholder)
        
    def setup_ui(self, search_placeholder):
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(Spacing.LG, 0, Spacing.LG, 0)
        self.layout.setSpacing(Spacing.MD)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        
        # Search box
        self.search_box = SearchBox(search_placeholder)
        self.layout.addWidget(self.search_box)
        
        # Actions layout (Right side)
        self.layout.addStretch()
        self.actions_layout = QHBoxLayout()
        self.actions_layout.setSpacing(Spacing.MD)
        self.layout.addLayout(self.actions_layout)
        
    def add_button(self, text, button_type="primary", callback=None):
        """Add a button to the toolbar's action section"""
        btn = ModernButton(text, button_type)
        if callback:
            btn.clicked.connect(callback)
        self.actions_layout.addWidget(btn)
        return btn
        
    def connect_search(self, callback):
        """Connect search signal to a callback"""
        self.search_box.search_input.textChanged.connect(callback)

class ViewHeader(QWidget):
    """Standardized header with title and optional subtitle"""
    
    def __init__(self, title, subtitle="", parent=None):
        super().__init__(parent)
        self.setup_ui(title, subtitle)
        
    def setup_ui(self, title, subtitle):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, Spacing.MD)
        layout.setSpacing(Spacing.XS)
        
        self.title_label = QLabel(title)
        self.title_label.setObjectName("viewTitle")
        layout.addWidget(self.title_label)
        
        if subtitle:
            self.subtitle_label = QLabel(subtitle)
            self.subtitle_label.setObjectName("viewSubtitle")
            layout.addWidget(self.subtitle_label)


class SectionTitle(QLabel):
    """Section title label"""
    
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setProperty("class", "sectionTitle")


class SectionSubtitle(QLabel):
    """Section subtitle label"""
    
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setProperty("class", "sectionSubtitle")


class Card(QFrame):
    """Generic card container"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setProperty("class", "card")
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(Spacing.LG, Spacing.LG, Spacing.LG, Spacing.LG)


class Divider(QFrame):
    """Horizontal divider line"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setProperty("class", "divider")
        self.setFrameShape(QFrame.Shape.HLine)


class ModernFormField(QWidget):
    """Form field with label and input"""
    
    def __init__(self, label_text, input_widget, required=False, parent=None):
        super().__init__(parent)
        self.input_widget = input_widget
        self.setup_ui(label_text, required)
    
    def setup_ui(self, label_text, required):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(Spacing.SM)
        
        # Label
        label = QLabel(label_text + (" *" if required else ""))
        label.setStyleSheet(f"""
            QLabel {{
                color: {Colors.TEXT_PRIMARY};
                font-size: {Typography.SIZE_SMALL}px;
                font-weight: {Typography.WEIGHT_SEMIBOLD};
            }}
        """)
        
        layout.addWidget(label)
        layout.addWidget(self.input_widget)
    
    def value(self):
        """Get the input value"""
        if isinstance(self.input_widget, QLineEdit):
            return self.input_widget.text()
        elif isinstance(self.input_widget, QTextEdit):
            return self.input_widget.toPlainText()
        elif isinstance(self.input_widget, QComboBox):
            return self.input_widget.currentText()
        elif isinstance(self.input_widget, QSpinBox) or isinstance(self.input_widget, QDoubleSpinBox):
            return self.input_widget.value()
        return None


class ToastNotification(QWidget):
    """Toast notification popup with animations"""
    
    def __init__(self, message, notification_type="info", parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        # Setup opacity effect for animation
        self.opacity_effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self.opacity_effect)
        
        self.setup_ui(message, notification_type)
        
        # Animations
        self.fade_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_animation.setDuration(400)
        self.fade_animation.setEasingCurve(QEasingCurve.Type.OutCubic)
    
    def setup_ui(self, message, notification_type):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(12)
        
        # Icon based on type
        icons = {
            "success": "✓",
            "error": "✕",
            "warning": "⚠",
            "info": "ℹ"
        }
        icon_label = QLabel(icons.get(notification_type, "ℹ"))
        icon_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        
        # Message
        message_label = QLabel(message)
        message_label.setWordWrap(True)
        message_label.setStyleSheet("font-weight: 500;")
        
        layout.addWidget(icon_label)
        layout.addWidget(message_label, 1)
        
        # Styling based on type
        colors = {
            "success": ("#ECFDF5", "#059669"),
            "error": ("#FEF2F2", "#DC2626"),
            "warning": ("#FFFBEB", "#D97706"),
            "info": ("#EFF6FF", "#2563EB")
        }
        bg, text = colors.get(notification_type, colors["info"])
        
        self.setStyleSheet(f"""
            QWidget {{
                background-color: {bg};
                border: 1px solid {text}40;
                border-radius: 8px;
            }}
            QLabel {{
                color: {text};
                font-size: 13px;
            }}
        """)
        
        self.setFixedWidth(320)

    def show_animated(self):
        """Show with fade in animation"""
        self.show()
        self.fade_animation.setStartValue(0.0)
        self.fade_animation.setEndValue(1.0)
        self.fade_animation.start()

    def hide_animated(self, callback=None):
        """Hide with fade out animation"""
        self.fade_animation.setStartValue(1.0)
        self.fade_animation.setEndValue(0.0)
        if callback:
            self.fade_animation.finished.connect(callback)
        self.fade_animation.start()


class ToastManager:
    """Manages multiple toast notifications"""
    
    _instance = None
    
    def __new__(cls, parent=None):
        if cls._instance is None:
            cls._instance = super(ToastManager, cls).__new__(cls)
            cls._instance.toasts = []
            cls._instance.parent = parent
        return cls._instance
    
    def show(self, message, notification_type="info"):
        """Show a toast notification"""
        toast = ToastNotification(message, notification_type, self.parent)
        self.toasts.append(toast)
        self.reposition_toasts()
        
        toast.show_animated()
        
        # Auto hide after 3 seconds
        QTimer.singleShot(3000, lambda: self.hide_toast(toast))
    
    def hide_toast(self, toast):
        """Hide a specific toast"""
        if toast in self.toasts:
            toast.hide_animated(lambda: self.remove_toast(toast))
            
    def remove_toast(self, toast):
        """Clean up toast after animation"""
        if toast in self.toasts:
            self.toasts.remove(toast)
            toast.deleteLater()
            self.reposition_toasts()
            
    def reposition_toasts(self):
        """Position toasts at bottom right of parent window"""
        if not self.parent:
            return
            
        parent_rect = self.parent.rect()
        parent_pos = self.parent.mapToGlobal(parent_rect.topLeft())
        
        margin = 20
        current_y = parent_pos.y() + parent_rect.height() - margin
        
        for toast in reversed(self.toasts):
            toast_width = toast.width()
            toast_height = toast.sizeHint().height()
            
            x = parent_pos.x() + parent_rect.width() - toast_width - margin
            y = current_y - toast_height
            
            toast.move(x, y)
            current_y = y - 10


class FadeStackedWidget(QStackedWidget):
    """Stacked widget with smooth fade transitions"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.duration = 250
        self.next_index = 0
        self.is_animating = False
        
        # We'll create separate animations for fade in/out to avoid state conflicts
        self.fade_out_anim = QPropertyAnimation()
        self.fade_out_anim.setPropertyName(b"opacity")
        self.fade_out_anim.setDuration(self.duration)
        self.fade_out_anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.fade_out_anim.finished.connect(self._on_fade_out_finished)
        
        self.fade_in_anim = QPropertyAnimation()
        self.fade_in_anim.setPropertyName(b"opacity")
        self.fade_in_anim.setDuration(self.duration)
        self.fade_in_anim.setEasingCurve(QEasingCurve.Type.InCubic)
        self.fade_in_anim.finished.connect(self._on_fade_in_finished)

    def setCurrentIndex(self, index):
        """Switch to another index with fade transition"""
        if index == self.currentIndex() or index >= self.count():
            return
            
        if self.is_animating:
            # If already animating, just jump to the next one immediately to avoid queue build up
            self.fade_out_anim.stop()
            self.fade_in_anim.stop()
            super().setCurrentIndex(index)
            self.is_animating = False
            return

        current_widget = self.currentWidget()
        if not current_widget:
            super().setCurrentIndex(index)
            return

        self.next_index = index
        self.is_animating = True
        
        # Create fresh effect for current widget
        effect = QGraphicsOpacityEffect(current_widget)
        current_widget.setGraphicsEffect(effect)
        
        self.fade_out_anim.setTargetObject(effect)
        self.fade_out_anim.setStartValue(1.0)
        self.fade_out_anim.setEndValue(0.0)
        self.fade_out_anim.start()
        
    def _on_fade_out_finished(self):
        """Transition to next widget and start fade in"""
        # Switch to next index
        super().setCurrentIndex(self.next_index)
        
        new_widget = self.currentWidget()
        if new_widget:
            # Create fresh effect for new widget
            effect = QGraphicsOpacityEffect(new_widget)
            new_widget.setGraphicsEffect(effect)
            
            self.fade_in_anim.setTargetObject(effect)
            self.fade_in_anim.setStartValue(0.0)
            self.fade_in_anim.setEndValue(1.0)
            self.fade_in_anim.start()
        else:
            self.is_animating = False
            
    def _on_fade_in_finished(self):
        """Clean up after fade in"""
        self.is_animating = False
        # Remove effect to restore performance
        if self.currentWidget():
            self.currentWidget().setGraphicsEffect(None)


class AnimatedStatCard(QFrame):
    """Animated statistics card with number counting animation"""
    
    def __init__(self, icon, title, value, bg_color, icon_color, text_color, parent=None):
        super().__init__(parent)
        self.current_value = 0
        self.target_value = 0
        self.setProperty("class", "statsCard")
        self.setMinimumHeight(140)  # Ensure adequate height
        self.setup_ui(icon, title, value, bg_color, icon_color, text_color)
    
    def setup_ui(self, icon, title, value, bg_color, icon_color, text_color):
        layout = QVBoxLayout(self)
        layout.setSpacing(Spacing.MD)
        layout.setContentsMargins(Spacing.XL, Spacing.XL, Spacing.XL, Spacing.XL)
        
        # Header with icon
        header = QHBoxLayout()
        header.setSpacing(Spacing.MD)
        
        icon_label = QLabel(icon)
        icon_label.setStyleSheet(f"font-size: 28px; color: {icon_color};")
        icon_label.setFixedHeight(32)  # Fixed height for icon
        
        title_label = QLabel(title)
        title_label.setProperty("class", "cardTitle")
        title_label.setStyleSheet(f"color: {Colors.TEXT_SECONDARY}; font-size: {Typography.SIZE_SMALL}px; font-weight: {Typography.WEIGHT_SEMIBOLD};")
        
        header.addWidget(icon_label)
        header.addWidget(title_label)
        header.addStretch()
        
        # Value
        self.value_label = QLabel(str(value))
        self.value_label.setProperty("class", "cardValue")
        self.value_label.setStyleSheet(f"""
            color: {text_color}; 
            font-size: {Typography.SIZE_HERO}px; 
            font-weight: {Typography.WEIGHT_BOLD};
            padding: 8px 0px;
        """)
        self.value_label.setMinimumHeight(50)  # Ensure value has enough height
        self.value_label.setWordWrap(False)  # Prevent wrapping
        
        layout.addLayout(header)
        layout.addWidget(self.value_label)
        layout.addStretch()
        
        # Store colors for later use
        self.text_color = text_color
    
    def animate_to_value(self, value):
        """Animate the value change"""
        # For now, just set the value directly
        self.value_label.setText(str(value))


class PremiumStatCard(QFrame):
    """Premium statistics card with modern glassmorphic look and trend indicators"""
    
    def __init__(self, icon, title, value, color, bg_color, trend="", parent=None):
        super().__init__(parent)
        self.setMinimumHeight(160)
        self.setMinimumWidth(220)
        
        # Set background and border
        self.setStyleSheet(f"""
            PremiumStatCard {{
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 20px;
            }}
            PremiumStatCard:hover {{
                border: 1px solid {color}40;
                background-color: #F8FAFC;
            }}
        """)
        
        self.setup_ui(icon, title, value, color, bg_color, trend)

    def setup_ui(self, icon, title, value, color, bg_color, trend):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(16)
        
        # Top Row: Icon and Title
        header_layout = QHBoxLayout()
        header_layout.setSpacing(16)
        
        # Icon Container (Glassmorphic)
        icon_container = QLabel()
        icon_container.setFixedSize(52, 52)
        icon_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_container.setText(icon)
        icon_container.setFont(QFont("Segoe UI Symbol", 24, QFont.Weight.Bold))
        icon_container.setStyleSheet(f"""
            QLabel {{
                background-color: {bg_color};
                color: {color};
                border-radius: 14px;
                border: 1px solid {color}30;
            }}
        """)
        header_layout.addWidget(icon_container)
        
        # Title and Trend
        title_trend_layout = QVBoxLayout()
        title_trend_layout.setSpacing(2)
        
        title_label = QLabel(title.upper())
        title_label.setStyleSheet(f"color: #64748B; font-size: 10px; font-weight: 700; letter-spacing: 1px;")
        title_trend_layout.addWidget(title_label)
        
        if trend:
            trend_label = QLabel(trend)
            is_positive = "+" in trend
            trend_color = "#10B981" if is_positive else "#EF4444"
            trend_bg = "#D1FAE5" if is_positive else "#FEE2E2"
            trend_label.setStyleSheet(f"""
                color: {trend_color};
                background-color: {trend_bg};
                font-size: 10px;
                font-weight: 700;
                padding: 2px 8px;
                border-radius: 10px;
            """)
            trend_label.setFixedWidth(trend_label.sizeHint().width() + 4)
            title_trend_layout.addWidget(trend_label)
        
        header_layout.addLayout(title_trend_layout)
        header_layout.addStretch()
        
        main_layout.addLayout(header_layout)
        
        # Value Section
        self.value_label = QLabel(str(value))
        self.value_label.setStyleSheet(f"""
            color: #1E293B;
            font-size: 32px;
            font-weight: 800;
        """)
        main_layout.addWidget(self.value_label)
        
        # Decorative progress bar at bottom
        progress_bar = QFrame()
        progress_bar.setFixedHeight(4)
        progress_bar.setStyleSheet(f"""
            background-color: {color}20;
            border-radius: 2px;
        """)
        progress_inner = QFrame(progress_bar)
        progress_inner.setFixedHeight(4)
        progress_inner.setFixedWidth(100) # Arbitrary visual width
        progress_inner.setStyleSheet(f"""
            background-color: {color};
            border-radius: 2px;
        """)
        main_layout.addWidget(progress_bar)
        main_layout.addStretch()

    def update_value(self, value):
        self.value_label.setText(str(value))


class ModernCard(QFrame):
    """Modern card container with shadow"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {Colors.BG_SECONDARY};
                border: 1px solid {Colors.BORDER};
                border-radius: {BorderRadius.LG}px;
            }}
        """)


class FadeTransition(QWidget):
    """Fade transition effect for widgets"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.opacity_effect = QGraphicsOpacityEffect()
        self.setGraphicsEffect(self.opacity_effect)
        
        self.fade_animation = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.fade_animation.setDuration(Animations.NORMAL)
        self.fade_animation.setStartValue(0)
        self.fade_animation.setEndValue(1)
    
    def fade_in(self):
        """Fade in the widget"""
        self.fade_animation.setDirection(QPropertyAnimation.Direction.Forward)
        self.fade_animation.start()
    
    def fade_out(self):
        """Fade out the widget"""
        self.fade_animation.setDirection(QPropertyAnimation.Direction.Backward)
        self.fade_animation.start()


class LoadingSpinner(QWidget):
    """Loading spinner widget"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.angle = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.rotate)
        self.setFixedSize(40, 40)
    
    def start(self):
        """Start the spinner animation"""
        self.timer.start(50)
    
    def stop(self):
        """Stop the spinner animation"""
        self.timer.stop()
    
    def rotate(self):
        """Rotate the spinner"""
        self.angle = (self.angle + 10) % 360
        self.update()
        
    def paintEvent(self, event):
        """Paint the spinner"""
        from PySide6.QtGui import QPainter, QPen
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        pen = QPen(QColor(Colors.PRIMARY))
        pen.setWidth(3)
        painter.setPen(pen)
        
        rect = self.rect().adjusted(5, 5, -5, -5)
        painter.drawArc(rect, self.angle * 16, 120 * 16)
    
class ModernStatusPill(QFrame):
    """Pill-shaped indicator for status bar"""
    
    def __init__(self, text, icon="●", color="#10B981", bg_color="#D1FAE5", parent=None):
        super().__init__(parent)
        self.setFixedHeight(28)
        self.setup_ui(text, icon, color, bg_color)
        
    def setup_ui(self, text, icon, color, bg_color):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 12, 0)
        layout.setSpacing(6)
        
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border-radius: 14px;
                border: 1px solid {color}30;
            }}
        """)
        
        icon_label = QLabel(icon)
        icon_font = QFont("Segoe Fluent Icons", 10)
        if not icon_font.exactMatch():
            icon_font = QFont("Segoe MDL2 Assets", 10)
        icon_label.setFont(icon_font)
        icon_label.setStyleSheet(f"color: {color}; font-weight: bold;")
        
        text_label = QLabel(text)
        text_label.setStyleSheet(f"color: {color}; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px;")
        
        layout.addWidget(icon_label)
        layout.addWidget(text_label)

class ModernStatusBar(QStatusBar):
    """Premium status bar with modern components and layout"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(45)
        self.setSizeGripEnabled(False)
        self.setObjectName("modernStatusBar")
        self.setStyleSheet("""
            QStatusBar#modernStatusBar {
                background-color: white;
                border-top: 1px solid #E2E8F0;
                color: #64748B;
            }
        """)
        
        # Internal layout for easier management
        self.main_widget = QWidget()
        self.main_layout = QHBoxLayout(self.main_widget)
        self.main_layout.setContentsMargins(16, 0, 16, 0)
        self.main_layout.setSpacing(20)
        self.addWidget(self.main_widget, 1)
        
        self.setup_default_widgets()
        
    def setup_default_widgets(self):
        # Left side - App version/Status
        self.status_label = QLabel("Ready")
        self.status_label.setStyleSheet("font-weight: 500; font-size: 12px; color: #64748B;")
        self.main_layout.addWidget(self.status_label)
        
        self.main_layout.addStretch()
        
        # Right side - Indicators
        self.db_pill = ModernStatusPill("Database: Online", "\ue73e", "#10B981", "#D1FAE5")
        self.main_layout.addWidget(self.db_pill)
        
        # User Info Widget
        self.user_widget = QWidget()
        self.user_layout = QHBoxLayout(self.user_widget)
        self.user_layout.setContentsMargins(0, 0, 0, 0)
        self.user_layout.setSpacing(8)
        
        self.user_icon = QLabel(Icons.USER)
        icon_font = QFont("Segoe Fluent Icons", 12)
        if not icon_font.exactMatch():
            icon_font = QFont("Segoe MDL2 Assets", 12)
        self.user_icon.setFont(icon_font)
        self.user_icon.setStyleSheet("color: #1E293B;")
        
        self.user_info_label = QLabel()
        self.user_info_label.setStyleSheet("font-weight: 600; font-size: 12px; color: #1E293B;")
        
        self.user_layout.addWidget(self.user_icon)
        self.user_layout.addWidget(self.user_info_label)
        self.main_layout.addWidget(self.user_widget)
        
        self.session_time = QLabel("Session: 00:00")
        self.session_time.setStyleSheet("color: #94A3B8; font-size: 11px;")
        self.main_layout.addWidget(self.session_time)
        
    def set_status(self, text):
        self.status_label.setText(text)
        
    def set_user(self, name, role):
        self.user_info_label.setText(f"{name} ({role})")

