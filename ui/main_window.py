"""
Main Application Window with Sidebar Navigation
"""
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                              QPushButton, QLabel, QStackedWidget, QFrame, QMessageBox, QGraphicsOpacityEffect)
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QIcon
from services.auth_service import session
from ui.icons import Icons


class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.current_user = session.current_user
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI"""
        self.setWindowTitle("Inventory Management System")
        self.setGeometry(100, 100, 1400, 900)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Content area
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # Header
        header = self.create_header()
        content_layout.addWidget(header)
        
        # Stacked widget for different views
        self.content_stack = QStackedWidget()
        content_layout.addWidget(self.content_stack)
        
        # Add views to stack
        self.add_views()
        
        main_layout.addWidget(content_widget, 1)
        
        # Show dashboard by default
        self.show_view(0)
        
        # Status bar
        self.statusBar().showMessage(f"Logged in as: {self.current_user['full_name']} ({self.current_user['role'].upper()})")
    
    def create_sidebar(self):
        """Create sidebar navigation"""
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # App title section
        title_frame = QFrame()
        title_frame.setStyleSheet("""
            QFrame {
                background-color: transparent;
                border-bottom: 1px solid rgba(255, 255, 255, 0.1);
                padding: 16px;
            }
        """)
        title_layout = QVBoxLayout(title_frame)
        title_layout.setContentsMargins(16, 16, 16, 16)
        
        app_title = QLabel("📦 Inventory")
        app_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        app_title.setStyleSheet("color: #FFFFFF; background: transparent; border: none;")
        title_layout.addWidget(app_title)
        
        subtitle = QLabel("Management System")
        subtitle.setFont(QFont("Segoe UI", 10))
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.7); background: transparent; border: none;")
        title_layout.addWidget(subtitle)
        
        layout.addWidget(title_frame)
        
        # Navigation buttons
        self.nav_buttons = []
        
        nav_items = [
            (f"{Icons.DASHBOARD}  Dashboard", 0),
            (f"{Icons.INVENTORY}  Inventory", 1),
            (f"{Icons.SUPPLIERS}  Suppliers", 2),
            (f"{Icons.DEALERS}  Dealers", 3),
            (f"{Icons.PURCHASES}  Purchases", 4),
            (f"{Icons.SALES}  Sales", 5),
            (f"{Icons.ANALYTICS}  Analytics", 6),
        ]
        
        for text, index in nav_items:
            btn = QPushButton(text)
            btn.setCheckable(True)
            btn.setMinimumHeight(44)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked=False, idx=index: self.show_view(idx))
            layout.addWidget(btn)
            self.nav_buttons.append(btn)
        
        layout.addStretch()
        
        # User info section
        user_frame = QFrame()
        user_frame.setStyleSheet("""
            QFrame {
                background-color: rgba(0, 0, 0, 0.2);
                border-top: 1px solid rgba(255, 255, 255, 0.1);
                padding: 16px;
            }
        """)
        user_layout = QVBoxLayout(user_frame)
        user_layout.setContentsMargins(16, 16, 16, 16)
        user_layout.setSpacing(8)
        
        user_label = QLabel(f"👤 {self.current_user['full_name']}")
        user_label.setStyleSheet("color: #FFFFFF; font-size: 11pt; font-weight: 500; background: transparent; border: none;")
        user_layout.addWidget(user_label)
        
        role_label = QLabel(f"Role: {self.current_user['role'].upper()}")
        role_label.setStyleSheet("color: rgba(255, 255, 255, 0.6); font-size: 9pt; background: transparent; border: none;")
        user_layout.addWidget(role_label)
        
        logout_btn = QPushButton(f"{Icons.LOGOUT}  Logout")
        logout_btn.setObjectName("btnDanger")
        logout_btn.setMinimumHeight(36)
        logout_btn.clicked.connect(self.handle_logout)
        user_layout.addWidget(logout_btn)
        
        layout.addWidget(user_frame)
        
        return sidebar
    
    def create_header(self):
        """Create header bar"""
        header = QFrame()
        header.setObjectName("header")
        header.setFixedHeight(64)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(32, 16, 32, 16)
        
        self.page_title = QLabel("Dashboard")
        self.page_title.setFont(QFont("Segoe UI", 20, QFont.Weight.DemiBold))
        self.page_title.setStyleSheet("color: #1E293B;")
        layout.addWidget(self.page_title)
        
        layout.addStretch()
        
        # Add welcome message
        welcome_label = QLabel(f"Welcome, {self.current_user['full_name']}")
        welcome_label.setFont(QFont("Segoe UI", 11))
        welcome_label.setStyleSheet("color: #64748B;")
        layout.addWidget(welcome_label)
        
        return header
    
    def add_views(self):
        """Add all views to the stacked widget"""
        # Import views here to avoid circular imports
        from ui.dashboard import DashboardView
        from ui.inventory.inventory_view import InventoryView
        from ui.suppliers.supplier_view import SupplierView
        from ui.dealers.dealer_view import DealerView
        from ui.purchases.purchase_view import PurchaseView
        from ui.sales.sales_view import SalesView
        from ui.analytics.analytics_view import AnalyticsView
        
        # Add views
        self.content_stack.addWidget(DashboardView())
        self.content_stack.addWidget(InventoryView())
        self.content_stack.addWidget(SupplierView())
        self.content_stack.addWidget(DealerView())
        self.content_stack.addWidget(PurchaseView())
        self.content_stack.addWidget(SalesView())
        self.content_stack.addWidget(AnalyticsView())
    
    def show_view(self, index):
        """Show a specific view with fade animation"""
        # Fade out current view
        current_widget = self.content_stack.currentWidget()
        if current_widget and hasattr(current_widget, 'graphicsEffect'):
            opacity_effect = QGraphicsOpacityEffect(current_widget)
            current_widget.setGraphicsEffect(opacity_effect)
            
            fade_out = QPropertyAnimation(opacity_effect, b"opacity")
            fade_out.setDuration(150)
            fade_out.setStartValue(1)
            fade_out.setEndValue(0)
            fade_out.setEasingCurve(QEasingCurve.Type.OutCubic)
            
            def switch_view():
                self.content_stack.setCurrentIndex(index)
                # Fade in new view
                new_widget = self.content_stack.currentWidget()
                if new_widget:
                    opacity_effect_in = QGraphicsOpacityEffect(new_widget)
                    new_widget.setGraphicsEffect(opacity_effect_in)
                    
                    fade_in = QPropertyAnimation(opacity_effect_in, b"opacity")
                    fade_in.setDuration(200)
                    fade_in.setStartValue(0)
                    fade_in.setEndValue(1)
                    fade_in.setEasingCurve(QEasingCurve.Type.OutCubic)
                    fade_in.start()
            
            fade_out.finished.connect(switch_view)
            fade_out.start()
        else:
            self.content_stack.setCurrentIndex(index)
        
        # Update navigation buttons
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)
        
        # Update page title
        titles = ["Dashboard", "Inventory", "Suppliers", "Dealers", "Purchases", "Sales", "Analytics"]
        if 0 <= index < len(titles):
            self.page_title.setText(titles[index])
    
    def handle_logout(self):
        """Handle logout"""
        reply = QMessageBox.question(
            self, 
            "Confirm Logout", 
            "Are you sure you want to logout?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            session.logout()
            self.close()
            # The main.py will handle showing login again
    
    def closeEvent(self, event):
        """Handle window close event"""
        if session.is_authenticated():
            reply = QMessageBox.question(
                self,
                "Confirm Exit",
                "Are you sure you want to exit?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()
