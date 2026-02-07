"""
Modern Main Window with Smooth Transitions
"""
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                              QPushButton, QLabel, QStackedWidget, QFrame, QMessageBox, 
                              QGraphicsOpacityEffect, QGraphicsDropShadowEffect)
from PySide6.QtWidgets import QStatusBar
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QParallelAnimationGroup, QTimer
from PySide6.QtGui import QFont, QColor
from services.auth_service import session
from ui.icons import Icons
from ui.modern_components import FadeStackedWidget, ToastManager, ModernStatusBar


class ModernMainWindow(QMainWindow):
    """Main application window with modern UI and smooth transitions"""
    
    def __init__(self):
        super().__init__()
        self.current_user = session.current_user
        self.current_page_index = 0
        self.init_ui()
    
    def init_ui(self):
        """Initialize the UI"""
        self.setWindowTitle("Inventory Management System")
        self.setGeometry(100, 100, 1440, 900)
        
        # Load modern stylesheet
        self.load_stylesheet()
        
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
        
        # Content area with header
        content_widget = QWidget()
        content_widget.setStyleSheet("background-color: #F8FAFC;")
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # Header
        header = self.create_header()
        content_layout.addWidget(header)
        
        # Stacked widget for different views with fade transitions
        self.content_stack = FadeStackedWidget()
        self.content_stack.setStyleSheet("background-color: #F8FAFC;")
        content_layout.addWidget(self.content_stack)
        
        # Initialize Toast Manager
        self.toast_manager = ToastManager(self)
        
        # Add views to stack
        self.add_views()
        
        main_layout.addWidget(content_widget, 1)
        
        # Show dashboard by default
        self.show_view(0)
        
        # Test notification
        QTimer.singleShot(1000, lambda: self.toast_manager.show("Welcome back! System initialized successfully.", "success"))
        
        # Status Bar
        self.setStatusBar(QStatusBar())
        self.statusBar().showMessage("Ready")
        self.statusBar().setStyleSheet("""
            QStatusBar {
                background-color: #FFFFFF;
                color: #64748B;
                border-top: 1px solid #E2E8F0;
                font-size: 11px;
                font-weight: 500;
            }
        """)
    
    def load_stylesheet(self):
        """Load the modern QSS stylesheet"""
        import os
        stylesheet_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                      'resources', 'styles', 'modern.qss')
        try:
            with open(stylesheet_path, 'r', encoding='utf-8') as f:
                self.setStyleSheet(f.read())
            print("✓ Modern stylesheet loaded")
        except FileNotFoundError:
            print(f"⚠ Stylesheet not found at {stylesheet_path}, using default styling")
            self.setStyleSheet("background-color: #F8FAFC;")
    
    def create_sidebar(self):
        """Create modern sidebar navigation"""
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        sidebar.setStyleSheet("""
            QFrame#sidebar {
                background-color: #1E293B;
                border-right: 1px solid #0F172A;
            }
        """)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Logo section with gradient
        logo_section = QFrame()
        logo_section.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #3B82F6, stop:1 #2563EB);
                border-bottom: 1px solid rgba(255, 255, 255, 0.1);
            }
        """)
        logo_section.setFixedHeight(90)
        
        logo_layout = QVBoxLayout(logo_section)
        logo_layout.setContentsMargins(24, 20, 24, 20)
        logo_layout.setSpacing(2)
        
        # Title Row
        title_row = QHBoxLayout()
        title_row.setSpacing(10)
        
        # logo_icon = QLabel(Icons.APP_LOGO)
        # logo_icon.setFont(QFont("Segoe Fluent Icons", 20))
        # logo_icon.setStyleSheet("color: white; background: transparent;")
        # title_row.addWidget(logo_icon)
        
        app_title = QLabel("TEXKNIT")
        app_title.setFont(QFont("Segoe UI", 16, QFont.Weight.Black))
        app_title.setStyleSheet("color: white; background: transparent; letter-spacing: 1px;")
        title_row.addWidget(app_title)
        title_row.addStretch()
        
        logo_layout.addLayout(title_row)
        
        subtitle = QLabel("COLORS")
        subtitle.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        subtitle.setStyleSheet("color: #60A5FA; background: transparent; margin-left: 2px; letter-spacing: 2px;")
        logo_layout.addWidget(subtitle)
        
        layout.addWidget(logo_section)
        
        # Navigation section
        nav_section = QWidget()
        nav_section.setStyleSheet("background: transparent;")
        nav_layout = QVBoxLayout(nav_section)
        nav_layout.setContentsMargins(8, 16, 8, 8)
        nav_layout.setSpacing(4)
        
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
            btn = self.create_nav_button(text, index)
            nav_layout.addWidget(btn)
            self.nav_buttons.append(btn)
        
        nav_layout.addStretch()
        layout.addWidget(nav_section, 1)
        
        # User section (Sidebar Footer Status)
        user_section = QFrame()
        user_section.setObjectName("sidebarFooter")
        user_section.setStyleSheet("""
            QFrame#sidebarFooter {
                background-color: rgba(15, 23, 42, 0.5);
                border-top: 1px solid rgba(255, 255, 255, 0.05);
                margin: 0px;
            }
        """)
        user_section.setFixedHeight(120)
        
        user_layout = QVBoxLayout(user_section)
        user_layout.setContentsMargins(16, 20, 16, 20)
        user_layout.setSpacing(12)
        
        # User Info Row
        info_layout = QHBoxLayout()
        info_layout.setSpacing(12)
        
        user_icon = QLabel(Icons.USER)
        user_icon.setFont(QFont("Segoe Fluent Icons", 14))
        user_icon.setStyleSheet("color: #3B82F6; background: transparent;")
        info_layout.addWidget(user_icon)
        
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)
        
        user_name = QLabel(self.current_user['full_name'])
        user_name.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        user_name.setStyleSheet("color: white; background: transparent;")
        text_layout.addWidget(user_name)
        
        user_role = QLabel(self.current_user['role'].upper())
        user_role.setFont(QFont("Segoe UI", 8))
        user_role.setStyleSheet("color: #94A3B8; background: transparent; letter-spacing: 0.5px;")
        text_layout.addWidget(user_role)
        
        info_layout.addLayout(text_layout)
        info_layout.addStretch()
        
        user_layout.addLayout(info_layout)
        
        # Logout Button (Subtle yet clickable)
        logout_btn = QPushButton(f"{Icons.LOGOUT}  Logout")
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(239, 68, 68, 0.1);
                color: #EF4444;
                border: 1px solid rgba(239, 68, 68, 0.2);
                border-radius: 8px;
                padding: 10px;
                font-size: 10pt;
                font-weight: 600;
                font-family: "Segoe Fluent Icons", "Segoe UI";
            }
            QPushButton:hover {
                background-color: #EF4444;
                color: white;
            }
        """)
        logout_btn.clicked.connect(self.handle_logout)
        user_layout.addWidget(logout_btn)
        
        layout.addWidget(user_section)
        
        return sidebar
    
    def create_nav_button(self, text, index):
        """Create a navigation button with hover effects"""
        btn = QPushButton(text)
        btn.setCheckable(True)
        btn.setFixedHeight(48)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #94A3B8;
                border: none;
                border-radius: 12px;
                text-align: left;
                padding-left: 20px;
                margin: 2px 12px;
                font-size: 11pt;
                font-weight: 500;
                font-family: "Segoe Fluent Icons", "Segoe UI";
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.05);
                color: #E2E8F0;
            }
            QPushButton:checked {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3B82F6, stop:1 #2563EB);
                color: white;
                font-weight: 600;
                padding-left: 20px;
            }
        """)
        btn.clicked.connect(lambda: self.show_view(index))
        return btn
    
    def create_header(self):
        """Create header bar"""
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: white;
                border-bottom: 1px solid #E2E8F0;
            }
        """)
        header.setFixedHeight(70)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(32, 16, 32, 16)
        
        # Page title
        self.page_title = QLabel("Dashboard")
        self.page_title.setFont(QFont("Segoe UI", 20, QFont.Weight.DemiBold))
        self.page_title.setStyleSheet("color: #1E293B;")
        layout.addWidget(self.page_title)
        
        layout.addStretch()
        
        # Welcome message
        welcome_label = QLabel(f"Welcome, {self.current_user['full_name']}")
        welcome_label.setFont(QFont("Segoe UI", 11))
        welcome_label.setStyleSheet("color: #64748B;")
        layout.addWidget(welcome_label)
        
        return header
    
    def add_views(self):
        """Add all views to the stacked widget"""
        # Import views - use existing views from old UI
        from ui.dashboard import DashboardView
        from ui.inventory.inventory_view import InventoryView
        from ui.suppliers.supplier_view import SupplierView
        from ui.dealers.dealer_view import DealerView
        from ui.purchases.purchase_view import PurchaseView
        from ui.sales.sales_view import SalesView
        from ui.analytics.analytics_view import AnalyticsView
        
        # Add views
        try:
            self.content_stack.addWidget(DashboardView())
            print("✓ Dashboard added")
        except Exception as e:
            print(f"Error adding dashboard: {e}")
            
        try:
            self.content_stack.addWidget(InventoryView())
            print("✓ Inventory view added")
        except Exception as e:
            print(f"Error adding inventory: {e}")
            # Add placeholder
            placeholder = QLabel("Inventory View - Coming Soon")
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder.setStyleSheet("font-size: 18pt; color: #64748B;")
            self.content_stack.addWidget(placeholder)
            
        try:
            self.content_stack.addWidget(SupplierView())
            print("✓ Supplier view added")
        except Exception as e:
            print(f"Error adding suppliers: {e}")
            placeholder = QLabel("Suppliers View - Coming Soon")
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder.setStyleSheet("font-size: 18pt; color: #64748B;")
            self.content_stack.addWidget(placeholder)
            
        try:
            self.content_stack.addWidget(DealerView())
            print("✓ Dealer view added")
        except Exception as e:
            print(f"Error adding dealers: {e}")
            placeholder = QLabel("Dealers View - Coming Soon")
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder.setStyleSheet("font-size: 18pt; color: #64748B;")
            self.content_stack.addWidget(placeholder)
            
        try:
            self.content_stack.addWidget(PurchaseView())
            print("✓ Purchase view added")
        except Exception as e:
            print(f"Error adding purchases: {e}")
            placeholder = QLabel("Purchases View - Coming Soon")
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder.setStyleSheet("font-size: 18pt; color: #64748B;")
            self.content_stack.addWidget(placeholder)
            
        try:
            self.content_stack.addWidget(SalesView())
            print("✓ Sales view added")
        except Exception as e:
            print(f"Error adding sales: {e}")
            placeholder = QLabel("Sales View - Coming Soon")
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder.setStyleSheet("font-size: 18pt; color: #64748B;")
            self.content_stack.addWidget(placeholder)
            
        try:
            self.content_stack.addWidget(AnalyticsView())
            print("✓ Analytics view added")
        except Exception as e:
            print(f"Error adding analytics: {e}")
            placeholder = QLabel("Analytics View - Coming Soon")
            placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
            placeholder.setStyleSheet("font-size: 18pt; color: #64748B;")
            self.content_stack.addWidget(placeholder)
    
    def show_view(self, index):
        """Show a specific view with simple transition"""
        if index == self.current_page_index:
            return
        
        print(f"Switching to view {index}")
        
        # Simply switch to the new page
        self.content_stack.setCurrentIndex(index)
        self.current_page_index = index
        
        # Update navigation buttons
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)
        
        # Update page title
        titles = ["Dashboard", "Inventory", "Suppliers", "Dealers", "Purchases", "Sales", "Analytics"]
        if 0 <= index < len(titles):
            self.page_title.setText(titles[index])
            print(f"Switched to {titles[index]}")
    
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
