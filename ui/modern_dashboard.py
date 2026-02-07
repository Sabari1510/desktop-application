"""
Modern Dashboard View with Animations and Web-like UI
"""
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QColor
from services.inventory_service import InventoryService
from services.sales_service import SalesService
from services.purchase_service import PurchaseService
from utils.helpers import format_currency
from ui.icons import Icons
from ui.modern_components import AnimatedStatCard, ModernCard, FadeTransition, LoadingSpinner
from datetime import datetime, timedelta


class ModernDashboard(QWidget):
    """Modern dashboard with animations and web-like UI"""
    
    def __init__(self):
        super().__init__()
        self.stat_cards = []
        self.quick_stat_labels = {}  # Store quick stat label references
        self.init_ui()
        
    def init_ui(self):
        """Initialize modern dashboard UI"""
        # Main scroll area for smooth scrolling
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { background-color: #F8FAFC; border: none; }")
        
        # Content widget
        content = QWidget()
        scroll.setWidget(content)
        
        # Main layout
        layout = QVBoxLayout(content)
        layout.setSpacing(32)
        layout.setContentsMargins(32, 32, 32, 32)
        
        # Header Section
        header = self.create_header()
        layout.addWidget(header)
        
        # Stats Grid - 4 columns
        stats_section = self.create_stats_section()
        layout.addWidget(stats_section)
        
        # Charts and Activity Row
        charts_row = self.create_charts_row()
        layout.addWidget(charts_row)
        
        # Recent Activity
        activity_section = self.create_activity_section()
        layout.addWidget(activity_section)
        
        layout.addStretch()
        
        # Set main layout
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)
        
    def create_header(self):
        """Create dashboard header"""
        header = QWidget()
        header.setStyleSheet("background: transparent;")
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Left side - Title
        left_layout = QVBoxLayout()
        left_layout.setSpacing(4)
        
        title = QLabel("Dashboard")
        title.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        title.setStyleSheet("color: #1E293B;")
        left_layout.addWidget(title)
        
        subtitle = QLabel(f"Welcome back! Here's what's happening today.")
        subtitle.setFont(QFont("Segoe UI", 11))
        subtitle.setStyleSheet("color: #64748B;")
        left_layout.addWidget(subtitle)
        
        layout.addLayout(left_layout)
        layout.addStretch()
        
        # Right side - Date and Refresh
        right_layout = QVBoxLayout()
        right_layout.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        date_label = QLabel(datetime.now().strftime("%B %d, %Y"))
        date_label.setFont(QFont("Segoe UI", 11))
        date_label.setStyleSheet("color: #64748B;")
        right_layout.addWidget(date_label)
        
        refresh_btn = QPushButton("↺ Refresh")
        refresh_btn.setProperty("class", "secondary")
        refresh_btn.setFixedSize(100, 34)
        refresh_btn.clicked.connect(self.refresh_data)
        right_layout.addWidget(refresh_btn)
        
        layout.addLayout(right_layout)
        
        return header
        
    def create_stats_section(self):
        """Create animated stat cards in 4-column grid"""
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        
        layout = QGridLayout(container)
        layout.setSpacing(24)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Create animated stat cards
        card1 = AnimatedStatCard(
            Icons.ITEMS, 
            "Total Items", 
            "0",
            "#2563EB",
            "#3B82F6",
            "#2563EB"
        )
        
        card2 = AnimatedStatCard(
            Icons.WARNING,
            "Low Stock",
            "0",
            "#F59E0B",
            "#FBBF24",
            "#F59E0B"
        )
        
        card3 = AnimatedStatCard(
            Icons.MONEY,
            "Stock Value",
            "₹0",
            "#10B981",
            "#34D399",
            "#10B981"
        )
        
        card4 = AnimatedStatCard(
            Icons.CLOCK,
            "Expiring Soon",
            "0",
            "#EF4444",
            "#F87171",
            "#EF4444"
        )
        
        # Store references
        self.stat_cards = [card1, card2, card3, card4]
        
        # Add to grid
        layout.addWidget(card1, 0, 0)
        layout.addWidget(card2, 0, 1)
        layout.addWidget(card3, 0, 2)
        layout.addWidget(card4, 0, 3)
        
        # Make columns equal width
        for i in range(4):
            layout.setColumnStretch(i, 1)
        
        return container
        
    def create_charts_row(self):
        """Create charts section"""
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        
        layout = QHBoxLayout(container)
        layout.setSpacing(24)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Sales Chart (70%)
        sales_chart = ModernCard()
        sales_chart.setMinimumHeight(320)
        
        sales_layout = QVBoxLayout(sales_chart)
        sales_layout.setContentsMargins(24, 24, 24, 24)
        sales_layout.setSpacing(16)
        
        # Header
        chart_header = QHBoxLayout()
        
        chart_title = QLabel("📈 Sales Overview")
        chart_title.setFont(QFont("Segoe UI", 16, QFont.Weight.DemiBold))
        chart_title.setStyleSheet("color: #1E293B;")
        chart_header.addWidget(chart_title)
        
        chart_header.addStretch()
        
        period_selector = QComboBox()
        period_selector.addItems(["Last 7 Days", "Last 30 Days", "Last 3 Months", "Last Year"])
        period_selector.setStyleSheet("""
            QComboBox {
                background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 10pt;
            }
        """)
        chart_header.addWidget(period_selector)
        
        sales_layout.addLayout(chart_header)
        
        # Chart placeholder
        chart_placeholder = QLabel("Chart visualization coming soon...")
        chart_placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        chart_placeholder.setStyleSheet("color: #94A3B8; font-size: 12pt;")
        chart_placeholder.setMinimumHeight(200)
        sales_layout.addWidget(chart_placeholder, 1)
        
        layout.addWidget(sales_chart, 7)
        
        # Quick Stats (30%)
        quick_stats = ModernCard()
        quick_stats.setMinimumHeight(320)
        
        stats_layout = QVBoxLayout(quick_stats)
        stats_layout.setContentsMargins(24, 24, 24, 24)
        stats_layout.setSpacing(16)
        
        stats_title = QLabel("📊 Quick Stats")
        stats_title.setFont(QFont("Segoe UI", 16, QFont.Weight.DemiBold))
        stats_title.setStyleSheet("color: #1E293B;")
        stats_layout.addWidget(stats_title)
        
        # Add quick stat items and store references
        self.quick_stat_labels['today'] = self.add_quick_stat(stats_layout, "Today's Sales", "₹0", "#10B981")
        self.quick_stat_labels['week'] = self.add_quick_stat(stats_layout, "This Week", "₹0", "#3B82F6")
        self.quick_stat_labels['month'] = self.add_quick_stat(stats_layout, "This Month", "₹0", "#8B5CF6")
        self.quick_stat_labels['pending'] = self.add_quick_stat(stats_layout, "Pending Orders", "0", "#F59E0B")
        
        stats_layout.addStretch()
        
        layout.addWidget(quick_stats, 3)
        
        return container
        
    def add_quick_stat(self, layout, label, value, color):
        """Add a quick stat item and return value label reference"""
        item = QWidget()
        item.setMinimumHeight(60)  # Ensure enough height
        item_layout = QHBoxLayout(item)
        item_layout.setContentsMargins(0, 12, 0, 12)
        item_layout.setSpacing(12)
        
        # Colored indicator
        indicator = QFrame()
        indicator.setFixedSize(4, 50)
        indicator.setStyleSheet(f"background-color: {color}; border-radius: 2px;")
        item_layout.addWidget(indicator)
        
        # Text
        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)
        text_layout.setContentsMargins(0, 0, 0, 0)
        
        label_widget = QLabel(label)
        label_widget.setFont(QFont("Segoe UI", 10))
        label_widget.setStyleSheet("color: #64748B;")
        text_layout.addWidget(label_widget)
        
        value_widget = QLabel(value)
        value_widget.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        value_widget.setStyleSheet(f"color: {color};")
        value_widget.setWordWrap(False)  # Prevent wrapping
        value_widget.setMinimumHeight(28)  # Ensure full height for numbers
        text_layout.addWidget(value_widget)
        
        item_layout.addLayout(text_layout, 1)
        
        layout.addWidget(item)
        
        # Return the value label so we can update it later
        return value_widget
        
    def create_activity_section(self):
        """Create recent activity section"""
        container = ModernCard()
        container.setMinimumHeight(300)
        
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("🕐 Recent Activity")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.DemiBold))
        title.setStyleSheet("color: #1E293B;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        view_all_btn = QPushButton("View All →")
        view_all_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #2563EB;
                border: none;
                font-size: 10pt;
                font-weight: 600;
                padding: 4px 8px;
            }
            QPushButton:hover {
                color: #1D4ED8;
                text-decoration: underline;
            }
        """)
        header_layout.addWidget(view_all_btn)
        
        layout.addLayout(header_layout)
        
        # Activity Table
        self.activity_table = QTableWidget()
        self.activity_table.setColumnCount(4)
        self.activity_table.setHorizontalHeaderLabels(["Date", "Type", "Party", "Amount"])
        self.activity_table.horizontalHeader().setStretchLastSection(True)
        self.activity_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.activity_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.activity_table.setAlternatingRowColors(True)
        self.activity_table.verticalHeader().setVisible(False)
        self.activity_table.setShowGrid(False)
        self.activity_table.setStyleSheet("""
            QTableWidget {
                background-color: transparent;
                border: none;
                border-radius: 0px;
            }
            QTableWidget::item {
                padding: 12px;
                border-bottom: 1px solid #F1F5F9;
            }
            QTableWidget::item:selected {
                background-color: #EFF6FF;
                color: #1E293B;
            }
            QHeaderView::section {
                background-color: #F8FAFC;
                color: #64748B;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #E2E8F0;
                font-weight: 600;
                font-size: 10pt;
            }
        """)
        
        # Set column widths
        self.activity_table.setColumnWidth(0, 120)
        self.activity_table.setColumnWidth(1, 100)
        self.activity_table.setColumnWidth(2, 200)
        
        layout.addWidget(self.activity_table)
        
        return container
        
    def refresh_data(self):
        """Refresh dashboard data with animations"""
        print("Refreshing dashboard data...")
        
        try:
            # Get inventory data
            items = InventoryService.get_all_items()
            
            if items:
                # Total items
                total_items = len(items)
                self.stat_cards[0].animate_to_value(total_items)
                
                # Low stock (items with quantity < 50)
                low_stock = sum(1 for item in items if item.get('stock_qty', 0) < 50)
                self.stat_cards[1].animate_to_value(low_stock)
                
                # Stock value
                total_value = sum(item.get('stock_qty', 0) * item.get('purchase_rate', 100) for item in items)
                self.stat_cards[2].animate_to_value(f"₹{total_value:,.0f}")
                
                # Expiring soon (placeholder)
                expiring = 0
                self.stat_cards[3].animate_to_value(expiring)
                
                print(f"Dashboard loaded: {total_items} items, {low_stock} low stock, ₹{total_value:,.0f} value")
            
            # Load Quick Stats (sales data)
            self.load_quick_stats()
            
            # Load recent activity
            self.load_recent_activity()
            
        except Exception as e:
            print(f"Error refreshing dashboard: {e}")
            import traceback
            traceback.print_exc()
            
    def load_quick_stats(self):
        """Load quick stats with real sales data"""
        try:
            from database.db_manager import db
            
            # Today's sales
            today = datetime.now().strftime('%Y-%m-%d')
            today_sales = db.execute_query(
                "SELECT SUM(total_amount) FROM sales WHERE DATE(sale_date) = ?",
                (today,)
            )
            today_amount = today_sales[0][0] if today_sales and today_sales[0][0] else 0
            self.quick_stat_labels['today'].setText(f"₹{today_amount:,.0f}")
            
            # This week's sales
            week_start = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
            week_sales = db.execute_query(
                "SELECT SUM(total_amount) FROM sales WHERE DATE(sale_date) >= ?",
                (week_start,)
            )
            week_amount = week_sales[0][0] if week_sales and week_sales[0][0] else 0
            self.quick_stat_labels['week'].setText(f"₹{week_amount:,.0f}")
            
            # This month's sales
            month_start = datetime.now().replace(day=1).strftime('%Y-%m-%d')
            month_sales = db.execute_query(
                "SELECT SUM(total_amount) FROM sales WHERE DATE(sale_date) >= ?",
                (month_start,)
            )
            month_amount = month_sales[0][0] if month_sales and month_sales[0][0] else 0
            self.quick_stat_labels['month'].setText(f"₹{month_amount:,.0f}")
            
            # Pending orders (placeholder - you can implement this based on your business logic)
            pending = 0
            self.quick_stat_labels['pending'].setText(str(pending))
            
            print(f"Quick Stats loaded: Today ₹{today_amount:,.0f}, Week ₹{week_amount:,.0f}, Month ₹{month_amount:,.0f}")
            
        except Exception as e:
            print(f"Error loading quick stats: {e}")
            import traceback
            traceback.print_exc()
            
    def load_recent_activity(self):
        """Load recent transactions"""
        try:
            # Get recent sales
            sales = SalesService.get_recent_sales(limit=10)
            
            # Update table
            self.activity_table.setRowCount(len(sales))
            
            for row, sale in enumerate(sales):
                # Date
                date_item = QTableWidgetItem(sale.get('sale_date', datetime.now()).strftime('%Y-%m-%d'))
                self.activity_table.setItem(row, 0, date_item)
                
                # Type
                type_item = QTableWidgetItem("Sale")
                type_item.setForeground(QColor("#10B981"))
                self.activity_table.setItem(row, 1, type_item)
                
                # Party
                party_item = QTableWidgetItem(sale.get('dealer_name', 'N/A'))
                self.activity_table.setItem(row, 2, party_item)
                
                # Amount
                amount_item = QTableWidgetItem(f"₹{sale.get('total_amount', 0):,.2f}")
                amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.activity_table.setItem(row, 3, amount_item)
                
        except Exception as e:
            print(f"Error loading recent activity: {e}")
            
    def showEvent(self, event):
        """Load data when shown"""
        super().showEvent(event)
        # Delay to allow UI to render first
        QTimer.singleShot(100, self.refresh_data)
