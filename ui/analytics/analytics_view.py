"""
Analytics View - Reports and Analytics with Charts
"""
from PySide6.QtCore import Qt, QParallelAnimationGroup, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QFont, QColor
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QScrollArea, 
                               QLabel, QPushButton, QGridLayout, QGraphicsOpacityEffect)
from services.sales_service import SalesService
from services.inventory_service import InventoryService
from services.purchase_service import PurchaseService
from utils.helpers import format_currency
from ui.modern_components import ModernCard, PremiumStatCard, ViewHeader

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


class AnalyticsView(QWidget):
    """Analytics and reports view with charts"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_analytics()
    
    def init_ui(self):
        """Initialize the UI"""
        # Main layout for the widget
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # Create content widget
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Header
        self.header = ViewHeader("Analytics & Reports", "Business insights and performance metrics")
        layout.addWidget(self.header)
        
        # Refresh row
        refresh_row = QHBoxLayout()
        refresh_row.addStretch()
        

        
        refresh_btn = QPushButton("↺ Refresh")
        refresh_btn.setProperty("class", "secondary")
        refresh_btn.setFixedSize(100, 34)
        refresh_btn.clicked.connect(self.load_analytics)
        refresh_row.addWidget(refresh_btn)
        layout.addLayout(refresh_row)
        
        # Summary Cards Row
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)
        
        # Total Sales Card
        self.sales_card = PremiumStatCard(
            "💰", "Total Sales", "₹0", "#10B981", "#ECFDF5", "+8.2%"
        )
        cards_layout.addWidget(self.sales_card)
        
        # Total Purchases Card
        self.purchases_card = PremiumStatCard(
            "🛒", "Total Purchases", "₹0", "#3B82F6", "#EFF6FF", "-2.4%"
        )
        cards_layout.addWidget(self.purchases_card)
        
        # Profit Card
        self.profit_card = PremiumStatCard(
            "📈", "Profit Margin", "₹0", "#F59E0B", "#FFFBEB", "Stable"
        )
        cards_layout.addWidget(self.profit_card)
        
        # Stock Value Card
        self.stock_card = PremiumStatCard(
            "📦", "Stock Value", "₹0", "#8B5CF6", "#F5F3FF", "+12%"
        )
        cards_layout.addWidget(self.stock_card)
        
        layout.addLayout(cards_layout)
        
        # Charts Section
        charts_title = QLabel("Visual Analytics")
        charts_title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        charts_title.setStyleSheet("color: #1e293b; margin-top: 10px;")
        layout.addWidget(charts_title)
        
        # Charts Grid (2x2)
        charts_grid = QGridLayout()
        charts_grid.setSpacing(20)
        
        # Sales Trend Chart
        self.sales_trend_card = ModernCard()
        self.sales_trend_layout = QVBoxLayout(self.sales_trend_card)
        self.sales_trend_layout.setContentsMargins(15, 15, 15, 15)
        chart_title1 = QLabel("Sales Trend")
        chart_title1.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        chart_title1.setStyleSheet("color: #1e293b;")
        self.sales_trend_layout.addWidget(chart_title1)
        self.sales_trend_canvas = self.create_chart_canvas()
        self.sales_trend_canvas.mpl_connect('motion_notify_event', self.on_hover_sales_trend)
        self.sales_trend_layout.addWidget(self.sales_trend_canvas)
        charts_grid.addWidget(self.sales_trend_card, 0, 0)
        
        # Category Distribution Chart
        self.category_dist_card = ModernCard()
        self.category_dist_layout = QVBoxLayout(self.category_dist_card)
        self.category_dist_layout.setContentsMargins(15, 15, 15, 15)
        chart_title2 = QLabel("Inventory by Category")
        chart_title2.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        chart_title2.setStyleSheet("color: #1e293b;")
        self.category_dist_layout.addWidget(chart_title2)
        self.category_dist_canvas = self.create_chart_canvas()
        self.category_dist_layout.addWidget(self.category_dist_canvas)
        charts_grid.addWidget(self.category_dist_card, 0, 1)
        
        # Top Items Chart
        self.top_items_chart_card = ModernCard()
        self.top_items_chart_layout = QVBoxLayout(self.top_items_chart_card)
        self.top_items_chart_layout.setContentsMargins(15, 15, 15, 15)
        chart_title3 = QLabel("Top 10 Items by Value")
        chart_title3.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        chart_title3.setStyleSheet("color: #1e293b;")
        self.top_items_chart_layout.addWidget(chart_title3)
        self.top_items_chart_canvas = self.create_chart_canvas()
        self.top_items_chart_canvas.mpl_connect('motion_notify_event', self.on_hover_top_items)
        self.top_items_chart_layout.addWidget(self.top_items_chart_canvas)
        charts_grid.addWidget(self.top_items_chart_card, 1, 0)
        
        # Purchase vs Sales Chart
        self.comparison_card = ModernCard()
        self.comparison_layout = QVBoxLayout(self.comparison_card)
        self.comparison_layout.setContentsMargins(15, 15, 15, 15)
        chart_title4 = QLabel("Purchase vs Sales")
        chart_title4.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        chart_title4.setStyleSheet("color: #1e293b;")
        self.comparison_layout.addWidget(chart_title4)
        self.comparison_canvas = self.create_chart_canvas()
        self.comparison_layout.addWidget(self.comparison_canvas)
        charts_grid.addWidget(self.comparison_card, 1, 1)
        
        layout.addLayout(charts_grid)
        
        # Reports Section
        reports_card = ModernCard()
        reports_layout = QVBoxLayout(reports_card)
        reports_layout.setSpacing(15)
        
        reports_title = QLabel("Quick Reports")
        reports_title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        reports_title.setStyleSheet("color: #1e293b;")
        reports_layout.addWidget(reports_title)
        
        # Report buttons
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(12)
        
        sales_report_btn = QPushButton("📊 Sales Report")
        sales_report_btn.setProperty("class", "secondary")
        sales_report_btn.setMinimumHeight(50)
        sales_report_btn.clicked.connect(self.show_sales_report)
        buttons_layout.addWidget(sales_report_btn)
        
        stock_report_btn = QPushButton("📦 Stock Report")
        stock_report_btn.setProperty("class", "secondary")
        stock_report_btn.setMinimumHeight(50)
        stock_report_btn.clicked.connect(self.show_stock_report)
        buttons_layout.addWidget(stock_report_btn)
        
        purchase_report_btn = QPushButton("🛒 Purchase Report")
        purchase_report_btn.setProperty("class", "secondary")
        purchase_report_btn.setMinimumHeight(50)
        purchase_report_btn.clicked.connect(self.show_purchase_report)
        buttons_layout.addWidget(purchase_report_btn)
        
        reports_layout.addLayout(buttons_layout)
        
        layout.addWidget(reports_card)
        
        # Set the content widget to the scroll area
        scroll_area.setWidget(content_widget)
        
        # Add scroll area to main layout
        main_layout.addWidget(scroll_area)
    
    def create_chart_canvas(self):
        """Create a matplotlib canvas for charts with hover support"""
        figure = Figure(figsize=(5, 4), dpi=100, facecolor='#FFFFFF')
        canvas = FigureCanvas(figure)
        canvas.setMinimumHeight(250)
        
        # Store annotation for hover effects
        canvas.hover_annotation = None
        canvas.hover_line = None
        
        return canvas
    
    
    def load_analytics(self):
        """Load analytics data"""
        try:
            # Get sales data
            from database.db_manager import db
            
            # Total sales
            sales_result = db.fetch_one("SELECT SUM(total_amount) as total FROM sales")
            total_sales = sales_result['total'] if sales_result and sales_result['total'] else 0
            
            # Total purchases
            purchases_result = db.fetch_one("SELECT SUM(total_amount) as total FROM purchases")
            total_purchases = purchases_result['total'] if purchases_result and purchases_result['total'] else 0
            
            # Profit
            profit = total_sales - total_purchases
            
            # Stock value
            stock_result = db.fetch_one("""
                SELECT SUM(quantity * purchase_rate) as value 
                FROM inventory
            """)
            stock_value = stock_result['value'] if stock_result and stock_result['value'] else 0
            
            # Update cards
            self.sales_card.update_value(format_currency(total_sales))
            self.purchases_card.update_value(format_currency(total_purchases))
            self.profit_card.update_value(format_currency(profit))
            self.stock_card.update_value(format_currency(stock_value))
            
            # Load charts
            self.load_sales_trend_chart()
            self.load_category_distribution_chart()
            self.load_top_items_chart()
            self.load_comparison_chart()
            
        except Exception as e:
            print(f"Error loading analytics: {e}")
    
    def load_sales_trend_chart(self):
        """Load sales trend line chart"""
        try:
            from database.db_manager import db
            
            # Get monthly sales data
            query = """
                SELECT strftime('%Y-%m', sale_date) as month, 
                       SUM(total_amount) as total
                FROM sales
                GROUP BY month
                ORDER BY month
                LIMIT 12
            """
            results = db.execute_query(query)
            
            import random
            from datetime import datetime, timedelta
            
            if not results:
                results = []
                base_date = datetime.now() - timedelta(days=180)
                for i in range(6):
                    month_str = (base_date + timedelta(days=i*30)).strftime('%Y-%m')
                    results.append((month_str, random.randint(50000, 200000)))
            
            months = [row[0] for row in results]
            sales = [row[1] for row in results]
            
            # Create chart
            figure = self.sales_trend_canvas.figure
            figure.clear()
            ax = figure.add_subplot(111)
            
            # Store line for hover
            self.sales_trend_line, = ax.plot(months, sales, marker='o', linewidth=2, color='#10B981', markersize=6)
            ax.fill_between(range(len(months)), sales, alpha=0.2, color='#10B981')
            
            ax.set_xlabel('Month', fontsize=10, color='#64748B')
            ax.set_ylabel('Sales (₹)', fontsize=10, color='#64748B')
            ax.tick_params(axis='both', labelsize=8, colors='#64748B')
            ax.grid(True, alpha=0.2, linestyle='--')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            
            if not db.execute_query(query):
                 ax.text(0.5, 0.95, 'Sample Data', transform=ax.transAxes, ha='center', color='#94A3B8', fontsize=8)

            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45, ha='right')
            figure.tight_layout()
            
            self.sales_trend_canvas.draw()
            
        except Exception as e:
            print(f"Error loading sales trend chart: {e}")
    
    def load_category_distribution_chart(self):
        """Load category distribution pie chart"""
        try:
            from database.db_manager import db
            
            # Get category distribution - JOIN items and inventory tables
            query = """
                SELECT i.category, SUM(inv.quantity * inv.purchase_rate) as value
                FROM inventory inv
                JOIN items i ON inv.item_id = i.item_id
                GROUP BY i.category
                HAVING value > 0
                ORDER BY value DESC
            """
            results = db.execute_query(query)
            
            if not results:
                results = [
                    ("Reactive", 45000), ("Vat", 32000), ("Direct", 28000), 
                    ("Sulfur", 15000), ("Acid", 12000)
                ]
            
            categories = [row[0] for row in results]
            values = [row[1] for row in results]
            
            # Create chart
            figure = self.category_dist_canvas.figure
            figure.clear()
            ax = figure.add_subplot(111)
            
            colors = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899']
            
            wedges, texts, autotexts = ax.pie(values, labels=categories, autopct='%1.1f%%',
                                               colors=colors[:len(categories)], startangle=90)
            
            for text in texts:
                text.set_fontsize(9)
                text.set_color('#64748B')
            
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontsize(8)
                autotext.set_weight('bold')
            
            if not db.execute_query(query):
                 ax.text(0.5, -0.1, 'Sample Data', transform=ax.transAxes, ha='center', color='#94A3B8', fontsize=8)

            ax.axis('equal')
            figure.tight_layout()
            
            self.category_dist_canvas.draw()
            
        except Exception as e:
            print(f"Error loading category distribution chart: {e}")
    
    def load_top_items_chart(self):
        """Load top items bar chart"""
        try:
            items = InventoryService.get_all_items()
            
            if not items:
                items = [
                    {'name': 'Reactive Blue 19', 'stock_qty': 500, 'purchase_rate': 120},
                    {'name': 'Vat Yellow 2', 'stock_qty': 350, 'purchase_rate': 450},
                    {'name': 'Direct Red 80', 'stock_qty': 800, 'purchase_rate': 85},
                    {'name': 'Sulfur Black 1', 'stock_qty': 1200, 'purchase_rate': 45},
                    {'name': 'Acid Blue 25', 'stock_qty': 200, 'purchase_rate': 320}
                ]
            
            # Calculate values and sort
            items_with_value = []
            for item in items:
                value = item.get('stock_qty', 0) * item.get('purchase_rate', 0)
                items_with_value.append((item.get('name', 'Unknown'), value))
            
            items_with_value.sort(key=lambda x: x[1], reverse=True)
            top_items = items_with_value[:10]
            
            names = [item[0][:20] for item in top_items]  # Truncate long names
            values = [item[1] for item in top_items]
            
            # Create chart
            figure = self.top_items_chart_canvas.figure
            figure.clear()
            ax = figure.add_subplot(111)
            
            # Store bars for hover
            self.top_items_bars = ax.barh(names, values, color='#3B82F6')
            
            ax.set_xlabel('Value (₹)', fontsize=10, color='#64748B')
            ax.tick_params(axis='both', labelsize=8, colors='#64748B')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.grid(axis='x', alpha=0.2, linestyle='--')
            
            if not InventoryService.get_all_items():
                 ax.text(0.95, 0.05, 'Sample Data', transform=ax.transAxes, ha='right', color='#94A3B8', fontsize=8)

            # Invert y-axis to show highest at top
            ax.invert_yaxis()
            
            figure.tight_layout()
            
            self.top_items_chart_canvas.draw()
            
        except Exception as e:
            print(f"Error loading top items chart: {e}")
    
    def load_comparison_chart(self):
        """Load purchase vs sales comparison chart"""
        try:
            from database.db_manager import db
            
            # Get monthly data
            sales_query = """
                SELECT strftime('%Y-%m', sale_date) as month, 
                       SUM(total_amount) as total
                FROM sales
                GROUP BY month
                ORDER BY month
                LIMIT 6
            """
            sales_results = db.execute_query(sales_query)
            
            purchases_query = """
                SELECT strftime('%Y-%m', purchase_date) as month, 
                       SUM(total_amount) as total
                FROM purchases
                GROUP BY month
                ORDER BY month
                LIMIT 6
            """
            purchases_results = db.execute_query(purchases_query)
            
            if not sales_results and not purchases_results:
                months = ["Oct", "Nov", "Dec", "Jan", "Feb", "Mar"]
                purchase_values = [45000, 52000, 48000, 61000, 55000, 68000]
                sales_values = [38000, 42000, 55000, 58000, 72000, 85000]
            else:
                # Combine months
                all_months = set()
                sales_dict = {}
                purchases_dict = {}
                
                for row in sales_results:
                    all_months.add(row[0])
                    sales_dict[row[0]] = row[1]
                
                for row in purchases_results:
                    all_months.add(row[0])
                    purchases_dict[row[0]] = row[1]
                
                months = sorted(list(all_months))
                sales_values = [sales_dict.get(m, 0) for m in months]
                purchase_values = [purchases_dict.get(m, 0) for m in months]
            
            # Create chart
            figure = self.comparison_canvas.figure
            figure.clear()
            ax = figure.add_subplot(111)
            
            x = range(len(months))
            width = 0.35
            
            ax.bar([i - width/2 for i in x], purchase_values, width, label='Purchases', color='#3B82F6')
            ax.bar([i + width/2 for i in x], sales_values, width, label='Sales', color='#10B981')
            
            ax.set_xlabel('Month', fontsize=10, color='#64748B')
            ax.set_ylabel('Amount (₹)', fontsize=10, color='#64748B')
            ax.set_xticks(x)
            ax.set_xticklabels(months, rotation=45, ha='right')
            ax.tick_params(axis='both', labelsize=8, colors='#64748B')
            ax.legend(fontsize=8)
            ax.grid(axis='y', alpha=0.2, linestyle='--')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            
            figure.tight_layout()
            
            self.comparison_canvas.draw()
            
        except Exception as e:
            print(f"Error loading comparison chart: {e}")
    
    def show_sales_report(self):
        """Show sales report"""
        QMessageBox.information(self, "Sales Report", 
            "Detailed sales report with charts will be available soon!")
    
    def show_stock_report(self):
        """Show stock report"""
        QMessageBox.information(self, "Stock Report", 
            "Detailed stock report with analytics will be available soon!")
    
    def show_purchase_report(self):
        """Show purchase report"""
        QMessageBox.information(self, "Purchase Report", 
            "Detailed purchase report with trends will be available soon!")
    
    def on_hover_sales_trend(self, event):
        """Handle hover event on sales trend chart"""
        if event.inaxes and hasattr(self, 'sales_trend_line') and self.sales_trend_line:
            try:
                ax = event.inaxes
                canvas = self.sales_trend_canvas
                
                # Remove previous annotation
                if canvas.hover_annotation:
                    canvas.hover_annotation.remove()
                    canvas.hover_annotation = None
                
                # Get data
                xdata = self.sales_trend_line.get_xdata()
                ydata = self.sales_trend_line.get_ydata()
                
                if len(xdata) > 0:
                    # Find closest point
                    distances = [(abs(event.xdata - x), i) for i, x in enumerate(xdata)]
                    _, idx = min(distances)
                    
                    x_val = xdata[idx]
                    y_val = ydata[idx]
                    
                    # Create annotation
                    canvas.hover_annotation = ax.annotate(
                        f'₹{y_val:,.0f}',
                        xy=(x_val, y_val),
                        xytext=(10, 10),
                        textcoords='offset points',
                        bbox=dict(boxstyle='round,pad=0.5', fc='#10B981', alpha=0.9, ec='none'),
                        color='white',
                        fontsize=9,
                        fontweight='bold',
                        arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0', color='#10B981', lw=1.5)
                    )
                    
                    canvas.draw_idle()
            except Exception as e:
                pass
        elif not event.inaxes:
            # Remove annotation when mouse leaves
            canvas = self.sales_trend_canvas
            if canvas.hover_annotation:
                canvas.hover_annotation.remove()
                canvas.hover_annotation = None
                canvas.draw_idle()
    
    def on_hover_top_items(self, event):
        """Handle hover event on top items chart"""
        if event.inaxes and hasattr(self, 'top_items_bars') and self.top_items_bars:
            try:
                ax = event.inaxes
                canvas = self.top_items_chart_canvas
                
                # Remove previous annotation
                if canvas.hover_annotation:
                    canvas.hover_annotation.remove()
                    canvas.hover_annotation = None
                
                # Check if hovering over a bar
                for i, bar in enumerate(self.top_items_bars):
                    if bar.contains(event)[0]:
                        value = bar.get_width()
                        y_pos = bar.get_y() + bar.get_height() / 2
                        
                        # Create annotation
                        canvas.hover_annotation = ax.annotate(
                            f'₹{value:,.0f}',
                            xy=(value, y_pos),
                            xytext=(10, 0),
                            textcoords='offset points',
                            bbox=dict(boxstyle='round,pad=0.5', fc='#3B82F6', alpha=0.9, ec='none'),
                            color='white',
                            fontsize=9,
                            fontweight='bold',
                            arrowprops=dict(arrowstyle='->', connectionstyle='arc3,rad=0', color='#3B82F6', lw=1.5)
                        )
                        
                        canvas.draw_idle()
                        break
            except Exception as e:
                pass
        elif not event.inaxes:
            # Remove annotation when mouse leaves
            canvas = self.top_items_chart_canvas
            if canvas.hover_annotation:
                canvas.hover_annotation.remove()
                canvas.hover_annotation = None
                canvas.draw_idle()
    
    def showEvent(self, event):
        """Reload when shown"""
        super().showEvent(event)
        self.load_analytics()
