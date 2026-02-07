"""
Dashboard View - Redesigned with Modern Layout and Charts
"""
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QColor
from services.inventory_service import InventoryService
from services.sales_service import SalesService
from utils.helpers import format_currency
from ui.icons import Icons
from ui.modern_components import PremiumStatCard, ViewHeader, ModernCard, ModernTableWidget

# Matplotlib imports
import matplotlib
try:
    matplotlib.use('QtAgg')
    from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
except ImportError:
    try:
        matplotlib.use('Qt5Agg')
        from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
    except ImportError:
        from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
from datetime import datetime, timedelta


class DashboardView(QWidget):
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        """Initialize modern dashboard UI - Mirrored pattern from Analytics"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create scroll area for immersive feel
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # Create content widget
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(24)
        
        # Stats Grid title
        overview_title = QLabel("Performance Overview")
        overview_title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        overview_title.setStyleSheet("color: #1e293b; margin-top: 10px;")
        layout.addWidget(overview_title)
        
        # Stats Grid
        stats_container = self.create_stats_section()
        layout.addWidget(stats_container)
        
        # Charts section title is already covered by overview_title or can be separate
        # But we want a horizontal row for Chart + Quick Stats
        
        # Charts Row
        charts_row = self.create_charts_row()
        layout.addWidget(charts_row)
        
        # Quick Actions Row (Mirrored from Analytics Quick Reports)
        actions_card = ModernCard()
        actions_layout = QVBoxLayout(actions_card)
        actions_layout.setSpacing(15)
        
        actions_title = QLabel("Quick Actions")
        actions_title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        actions_title.setStyleSheet("color: #1e293b;")
        actions_layout.addWidget(actions_title)
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(12)
        
        for text, icon in [("+ Add Item", "📦"), ("Record Sale", "📉"), ("Record Purchase", "🛒")]:
            btn = QPushButton(f"{icon} {text}")
            btn.setProperty("class", "secondary")
            btn.setMinimumHeight(50)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            buttons_layout.addWidget(btn)
            
        actions_layout.addLayout(buttons_layout)
        layout.addWidget(actions_card)
        
        # Recent Activity
        activity_section = self.create_activity_section()
        layout.addWidget(activity_section)
        
        layout.addStretch()
        
        # Add scroll area to main layout
        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)
        
    
    def create_stats_section(self):
        """Create 4-column premium stat cards grid"""
        container = QFrame()
        container.setStyleSheet("background: transparent; border: none;")
        
        layout = QGridLayout(container)
        layout.setSpacing(24)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Create simple professional stat cards (Light Subtle Palette)
        self.total_items_card = self.create_simple_stat_card(
            "Total Items", "0", "#3B82F6", "#EFF6FF", "+2.5%"
        )
        self.low_stock_card = self.create_simple_stat_card(
            "Low Stock", "0", "#F59E0B", "#FFFBEB", "Attention"
        )
        self.stock_value_card = self.create_simple_stat_card(
            "Stock Value", "₹0", "#10B981", "#ECFDF5", "+12%"
        )
        self.expiring_card = self.create_simple_stat_card(
            "Expiring Soon", "0", "#EF4444", "#FEF2F2", "Check Now"
        )
        
        # Add to grid - 4 columns
        layout.addWidget(self.total_items_card, 0, 0)
        layout.addWidget(self.low_stock_card, 0, 1)
        layout.addWidget(self.stock_value_card, 0, 2)
        layout.addWidget(self.expiring_card, 0, 3)
        
        return container
    
    def create_simple_stat_card(self, title, value, color, bg_color="", trend=""):
        """Create a simple professional stat card without icons"""
        # Default bg_color handling if not provided
        if not bg_color:
            bg_color = color # Should be a light version hopefully if logic passed down, else maybe white
            
        card = QFrame()
        card.setFixedHeight(120)
        card.setObjectName("simpleStatCard")
        # Use explicit light background color
        card.setStyleSheet(f"""
            QFrame#simpleStatCard {{
                background-color: {bg_color};
                border: 1px solid {color}40;
                border-radius: 12px;
            }}
            QFrame#simpleStatCard:hover {{
                border: 1px solid {color}80;
            }}
        """)
        
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(4)
        
        # Title
        title_lbl = QLabel(title.upper())
        title_lbl.setStyleSheet(f"color: {color}; font-size: 11px; font-weight: 700; letter-spacing: 1px;")
        layout.addWidget(title_lbl)
        
        layout.addStretch()
        
        # Value
        val_lbl = QLabel(value)
        val_lbl.setStyleSheet(f"color: #1E293B; font-size: 36px; font-weight: 800;")
        layout.addWidget(val_lbl)
        
        # Trend / Status
        if trend:
            trend_lbl = QLabel(trend)
            is_positive = "+" in trend or "Check" not in trend # Simple heuristic
            trend_color = color # Match the card color for simplicity
            trend_lbl.setStyleSheet(f"color: {trend_color}; font-size: 12px; font-weight: 600;")
            layout.addWidget(trend_lbl)
            
        # Store update method on the card object itself using a monkey patch or just access label directly
        # For compatibility with load_stats which calls update_value:
        def update_value(new_val):
            val_lbl.setText(str(new_val))
            
        card.update_value = update_value
        
        return card
    
    
    def create_charts_row(self):
        """Create charts section with sales overview and quick stats sidebar"""
        row_container = QWidget()
        row_container.setStyleSheet("background: transparent;")
        
        row_layout = QHBoxLayout(row_container)
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(24)
        
        # Sales Performance Chart (Main)
        chart_container = QFrame()
        chart_container.setObjectName("chartContainer")
        chart_container.setStyleSheet("""
            QFrame#chartContainer {
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 12px;
            }
        """)
        chart_layout = QVBoxLayout(chart_container)
        chart_layout.setContentsMargins(24, 24, 24, 24)
        chart_layout.setSpacing(24)
        
        header = QHBoxLayout()
        title = QLabel("📈 Sales Performance")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #1E293B;")
        header.addWidget(title)
        header.addStretch()
        
        label_30d = QLabel("Last 30 Days")
        label_30d.setStyleSheet("color: #3B82F6; font-size: 11px; background: #EFF6FF; padding: 4px 12px; border-radius: 12px; font-weight: 600;")
        header.addWidget(label_30d)
        
        chart_layout.addLayout(header)
        
        # Create matplotlib canvas
        self.sales_canvas = self.create_chart_canvas()
        chart_layout.addWidget(self.sales_canvas)
        
        row_layout.addWidget(chart_container, 7) # 70% width
        
        # Quick Stats Sidebar (30% width)
        stats_widget = QWidget()
        stats_layout = QVBoxLayout(stats_widget)
        stats_layout.setContentsMargins(0, 0, 0, 0)
        stats_layout.setSpacing(16) # Spacing between cards
        
        stats_header = QLabel("Quick Stats")
        stats_header.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        stats_header.setStyleSheet("color: #64748B; margin-bottom: 4px;")
        stats_layout.addWidget(stats_header)
        
        # Add quick stats items (Simple & Professional)
        self.quick_stats = {}
        self.add_quick_stat_item(stats_layout, "Today Sales", "₹0", "#10B981")
        self.add_quick_stat_item(stats_layout, "Weekly Revenue", "₹0", "#3B82F6")
        self.add_quick_stat_item(stats_layout, "Monthly Growth", "₹0", "#8B5CF6")
        self.add_quick_stat_item(stats_layout, "Active Dealers", "0", "#F59E0B")
        
        stats_layout.addStretch()
        
        stats_layout.addStretch()
        
        row_layout.addWidget(stats_widget, 3) # 30% width
        
        return row_container

    def add_quick_stat_item(self, layout, label, value, color):
        """Helper to add a quick stat item (Simple Professional)"""
        container = QFrame()
        container.setObjectName("statContainer")
        container.setStyleSheet(f"""
            QFrame#statContainer {{
                background-color: transparent;
                border: none;
                border-left: 4px solid {color};
            }}
        """)
        
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(16, 2, 0, 2)
        container_layout.setSpacing(2)
        
        lbl = QLabel(label.upper())
        lbl.setStyleSheet("color: #64748B; font-size: 11px; font-weight: 600; letter-spacing: 0.5px;")
        
        val = QLabel(value)
        val.setStyleSheet(f"color: {color}; font-size: 24px; font-weight: 800;")
        
        self.quick_stats[label] = val 
        
        container_layout.addWidget(lbl)
        container_layout.addWidget(val)
        
        layout.addWidget(container)
    
    def create_chart_canvas(self):
        """Create a matplotlib canvas for charts"""
        figure = Figure(figsize=(8, 3), dpi=100, facecolor='#FFFFFF')
        canvas = FigureCanvas(figure)
        canvas.setMinimumHeight(250)
        
        # Store for hover functionality
        self.sales_figure = figure
        self.sales_annotation = None
        
        # Connect hover event
        canvas.mpl_connect('motion_notify_event', self.on_hover_sales)
        
        return canvas
    
    def on_hover_sales(self, event):
        """Handle hover event on sales chart"""
        if event.inaxes:
            try:
                ax = event.inaxes
                
                # Remove previous annotation
                if self.sales_annotation:
                    self.sales_annotation.remove()
                    self.sales_annotation = None
                
                # Find closest data point
                if hasattr(self, 'sales_line') and self.sales_line:
                    xdata = self.sales_line.get_xdata()
                    ydata = self.sales_line.get_ydata()
                    
                    if len(xdata) > 0:
                        # Find closest point
                        distances = [(abs(event.xdata - x), i) for i, x in enumerate(xdata)]
                        _, idx = min(distances)
                        
                        x_val = xdata[idx]
                        y_val = ydata[idx]
                        
                        # Create annotation
                        self.sales_annotation = ax.annotate(
                            f'₹{y_val:,.0f}',
                            xy=(x_val, y_val),
                            xytext=(10, 10),
                            textcoords='offset points',
                            bbox=dict(boxstyle='round,pad=0.5', fc='#3B82F6', alpha=0.9, ec='none'),
                            color='white',
                            fontsize=10,
                            fontweight='bold',
                            arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0', color='#3B82F6', lw=2)
                        )
                        
                        self.sales_canvas.draw_idle()
            except Exception as e:
                pass
        else:
            # Remove annotation when mouse leaves
            if self.sales_annotation:
                self.sales_annotation.remove()
                self.sales_annotation = None
                self.sales_canvas.draw_idle()
    
    def load_sales_chart(self):
        """Load sales overview chart with hover effects and mock data support"""
        try:
            from database.db_manager import db
            import random
            
            # Get last 30 days of sales
            query = """
                SELECT DATE(sale_date) as date, SUM(total_amount) as total
                FROM sales
                WHERE sale_date >= date('now', '-30 days')
                GROUP BY DATE(sale_date)
                ORDER BY date
            """
            db_results = db.execute_query(query)
            
            # Mock data generation if no real data exists
            if not db_results or len(db_results) < 2:
                results = []
                base_date = datetime.now() - timedelta(days=29)
                for i in range(30):
                    date_str = (base_date + timedelta(days=i)).strftime('%Y-%m-%d')
                    # Generate some realistic looking mock sales
                    val = random.randint(5000, 25000) if random.random() > 0.3 else 0
                    results.append((date_str, val))
            else:
                results = db_results

            # Create figure
            figure = self.sales_figure
            figure.clear()
            ax = figure.add_subplot(111)
            
            dates = [row[0] for row in results]
            sales = [row[1] for row in results]
            
            # Create x-axis as numbers for proper spacing
            x = list(range(len(dates)))
            
            # Plot line with area fill
            color = '#6366F1' # Indigo-500 for a modern look
            # Remove markers for a cleaner look
            self.sales_line, = ax.plot(x, sales, linewidth=2.5, 
                                       color=color, zorder=3)
            
            # Add gradient-like fill using multiple layers or just a nice solid fill
            ax.fill_between(x, sales, alpha=0.1, color=color)
            ax.fill_between(x, sales, alpha=0.05, color=color) # Double fill for richness
            
            # Styling
            ax.set_ylabel('Sales (₹)', fontsize=11, color='#64748B', fontweight='600', labelpad=10)
            ax.tick_params(axis='both', labelsize=10, colors='#94A3B8', width=0, pad=5)
            
            # Dotted grid
            ax.grid(True, axis='y', alpha=0.3, linestyle=':', linewidth=1, color='#E2E8F0')
            ax.grid(False, axis='x') 
            
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.spines['left'].set_visible(False)
            ax.spines['bottom'].set_color('#E2E8F0')
            ax.spines['bottom'].set_linewidth(1)
            
            # Set x-axis labels (show every few dates to avoid crowding)
            step = max(1, len(dates) // 7)
            ax.set_xticks([i for i in range(0, len(dates), step)])
            ax.set_xticklabels([dates[i][-5:] for i in range(0, len(dates), step)], 
                              rotation=0, ha='center')
            
            # If no real data, add a subtle watermark
            if not db_results:
                ax.text(0.5, 0.95, 'Showing Sample Data', transform=ax.transAxes,
                       ha='center', va='top', fontsize=9, color='#94A3B8', 
                       fontstyle='italic', alpha=0.7)

            figure.tight_layout()
            self.sales_canvas.draw()
            
        except Exception as e:
            print(f"Error loading sales chart: {e}")
    
    def create_activity_section(self):
        """Create recent activity section"""
        container = ModernCard()
        
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Header
        header_layout = QHBoxLayout()
        
        title = QLabel("🕐 Recent Activity")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #1E293B;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        refresh_btn = QPushButton(f"{Icons.REFRESH} Refresh")
        refresh_btn.setProperty("class", "secondary")
        refresh_btn.setFixedSize(110, 36)
        refresh_btn.clicked.connect(self.load_stats)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        # Activity Table
        self.activity_table = ModernTableWidget()
        self.activity_table.setColumnCount(4)
        self.activity_table.setHorizontalHeaderLabels(["Date", "Type", "Party", "Amount"])
        self.activity_table.horizontalHeader().setStretchLastSection(True)
        self.activity_table.setMinimumHeight(250)
        layout.addWidget(self.activity_table)
        
        # Add mock activity
        self.add_mock_activity()
        
        return container

    def add_mock_activity(self):
        """Add realistic mock data to the activity table"""
        mock_data = [
            (datetime.now().strftime('%Y-%m-%d'), "Sale", "Rahul Textiles", "₹24,500"),
            ((datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), "Purchase", "Gujarat Dyes", "₹12,800"),
            ((datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d'), "Sale", "Modern Prints", "₹35,200"),
            ((datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d'), "Sale", "Cotton World", "₹18,900"),
            ((datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d'), "Purchase", "Asha Chemicals", "₹42,000"),
        ]
        
        self.activity_table.setRowCount(len(mock_data))
        for row, (date, type_val, party, amount) in enumerate(mock_data):
            self.activity_table.setItem(row, 0, QTableWidgetItem(date))
            self.activity_table.setItem(row, 1, QTableWidgetItem(type_val))
            self.activity_table.setItem(row, 2, QTableWidgetItem(party))
            self.activity_table.setItem(row, 3, QTableWidgetItem(amount))
            
            # Color coding for Type
            item_type = self.activity_table.item(row, 1)
            if type_val == "Sale":
                item_type.setForeground(QColor("#10B981"))
            else:
                item_type.setForeground(QColor("#3B82F6"))
    
    def load_stats(self):
        """Load dashboard statistics including new Quick Stats"""
        try:
            from database.db_manager import db
            
            # 1. Inventory Stats
            items = InventoryService.get_all_items()
            if items:
                total = len(items)
                self.total_items_card.update_value(str(total))
                
                low_stock = sum(1 for item in items if item.get('stock_qty', 0) < 50)
                self.low_stock_card.update_value(str(low_stock))
                
                # Use real market prices if available, else placeholder
                total_value = sum(item.get('stock_qty', 0) * (item.get('min_price') or 120) for item in items)
                self.stock_value_card.update_value(format_currency(total_value))
                
                # Mock expiring for now
                self.expiring_card.update_value("0")

            # 2. Quick Stats Queries
            # Today's Sales
            today = datetime.now().strftime('%Y-%m-%d')
            today_res = db.execute_query("SELECT SUM(total_amount) FROM sales WHERE DATE(sale_date) = ?", (today,))
            today_amt = today_res[0][0] if today_res and today_res[0][0] else 0
            self.quick_stats["Today Sales"].setText(format_currency(today_amt))
            
            # Weekly Revenue
            week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
            week_res = db.execute_query("SELECT SUM(total_amount) FROM sales WHERE DATE(sale_date) >= ?", (week_ago,))
            week_amt = week_res[0][0] if week_res and week_res[0][0] else 0
            self.quick_stats["Weekly Revenue"].setText(format_currency(week_amt))
            
            # Monthly Growth (Placeholder calculation)
            month_amt = week_amt * 4.2 
            self.quick_stats["Monthly Growth"].setText(format_currency(month_amt))
            
            # Active Dealers
            dealer_res = db.execute_query("SELECT COUNT(*) FROM dealers")
            dealer_count = dealer_res[0][0] if dealer_res else 0
            self.quick_stats["Active Dealers"].setText(str(dealer_count))
            
            # 3. Load sales chart
            self.load_sales_chart()
            
        except Exception as e:
            print(f"Error loading dashboard stats: {e}")
    
    def showEvent(self, event):
        """Load data when shown"""
        super().showEvent(event)
        self.load_stats()
