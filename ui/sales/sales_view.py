"""
Sales View - Manage Sales
"""
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from services.sales_service import SalesService
from services.dealer_service import DealerService
from utils.helpers import format_currency
from ui.animated_widgets import ModernMessageBox
from ui.icons import Icons
from ui.modern_components import IconButton, SearchBox, ToastManager, ViewHeader, ModernTableWidget
from ui.styles.design_tokens import Spacing


class SalesView(QWidget):
    """Sales management view"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_sales()
    
    def init_ui(self):
        """Initialize the UI - Mirrored pattern with Scroll Area"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Create scroll area
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # Content widget
        content_widget = QWidget()
        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(24)
        
        # Header
        self.header = ViewHeader("Sales Management", "Manage sales orders and track revenue")
        layout.addWidget(self.header)
        
        # Toolbar
        toolbar_container = QFrame()
        toolbar_container.setFixedHeight(70)
        toolbar_container.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
            }
        """)
        toolbar = QHBoxLayout(toolbar_container)
        toolbar.setContentsMargins(16, 15, 16, 15)
        toolbar.setSpacing(12)
        toolbar.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        
        # Search Box
        self.search_input = SearchBox("Search sales...")
        self.search_input.search_input.textChanged.connect(self.search_sales)
        toolbar.addWidget(self.search_input)
        toolbar.addStretch()
        
        add_btn = QPushButton("+ New Sale")
        add_btn.setFixedHeight(40)
        add_btn.setMinimumWidth(140)
        add_btn.clicked.connect(self.add_sale)
        toolbar.addWidget(add_btn)
        
        refresh_btn = QPushButton("↺ Refresh")
        refresh_btn.setProperty("class", "secondary")
        refresh_btn.setFixedHeight(40)
        refresh_btn.setMinimumWidth(110)
        refresh_btn.clicked.connect(self.load_sales)
        toolbar.addWidget(refresh_btn)
        
        layout.addWidget(toolbar_container)
        
        # Sales table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Invoice No", "Date", "Dealer", "Total Items", "Total Amount", "Actions"
        ])
        # Configure columns
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch) # Default all to stretch
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)   # ID is fixed
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)   # Actions is fixed
        self.table.setColumnWidth(0, 60)   # Fixed width for ID
        self.table.setColumnWidth(6, 120)  # Fixed width for actions
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setMinimumHeight(400)
        layout.addWidget(self.table)
        
        layout.addStretch()
        
        # Set content
        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)
    
    def load_sales(self):
        """Load all sales"""
        try:
            sales = SalesService.get_all_sales()
            self.populate_table(sales)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load sales: {e}")
    
    def populate_table(self, sales):
        """Populate table with sales"""
        self.table.setRowCount(len(sales))
        
        for row, sale in enumerate(sales):
            # ID
            id_item = QTableWidgetItem(str(sale['sale_id']))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 0, id_item)
            
            # Invoice No
            invoice_item = QTableWidgetItem(sale.get('invoice_no', 'N/A'))
            invoice_item.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
            self.table.setItem(row, 1, invoice_item)
            
            # Date
            self.table.setItem(row, 2, QTableWidgetItem(sale['sale_date']))
            
            # Dealer
            self.table.setItem(row, 3, QTableWidgetItem(sale.get('dealer_name', 'N/A')))
            
            # Total Items
            items_item = QTableWidgetItem(str(sale.get('total_items', 0)))
            items_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 4, items_item)
            
            # Total Amount
            amount_item = QTableWidgetItem(format_currency(sale.get('total_amount', 0)))
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            amount_item.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            amount_item.setForeground(Qt.GlobalColor.darkGreen)
            self.table.setItem(row, 5, amount_item)
            
            # Actions
            actions_widget = QWidget()
            actions_widget.setStyleSheet("background: transparent;")
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(0, 0, 0, 0)
            actions_layout.setSpacing(8)
            actions_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # View button (Eye icon)
            view_btn = IconButton(Icons.VIEW, "View Sale Details")
            view_btn.setObjectName("viewButton")
            view_btn.clicked.connect(lambda *args, s=sale: self.view_sale(s))
            actions_layout.addWidget(view_btn)
            
            # Delete button (Cross icon)
            delete_btn = IconButton(Icons.DELETE, "Delete Sale")
            delete_btn.setObjectName("deleteButton")
            delete_btn.clicked.connect(lambda *args, s=sale: self.delete_sale(s))
            actions_layout.addWidget(delete_btn)
            
            # actions_layout.addStretch() # Removed stretch to keep buttons centered
            
            self.table.setCellWidget(row, 6, actions_widget)
            
        # Set row height
        for row in range(self.table.rowCount()):
            self.table.setRowHeight(row, 60)
    
    def search_sales(self, text):
        """Search sales"""
        if not text:
            self.load_sales()
            return
        
        try:
            sales = SalesService.search_sales(text)
            self.populate_table(sales)
        except Exception as e:
            print(f"Search error: {e}")
    
    def add_sale(self):
        """Add new sale"""
        ModernMessageBox.info(self, "Coming Soon", "Sales creation form will be available soon!")
    
    def view_sale(self, sale):
        """View sale details"""
        ModernMessageBox.info(self, "Sale Details", 
            f"Sale ID: {sale['sale_id']}\n"
            f"Invoice: {sale.get('invoice_no', 'N/A')}\n"
            f"Date: {sale['sale_date']}\n"
            f"Dealer: {sale.get('dealer_name', 'N/A')}\n"
            f"Total: {format_currency(sale.get('total_amount', 0))}")
    
    def delete_sale(self, sale):
        """Delete sale"""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete sale #{sale.get('invoice_no', sale['sale_id'])}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success, error = SalesService.delete_sale(sale['sale_id'])
            
            if success:
                ToastManager().show("Sale deleted successfully!", "success")
                self.load_sales()
            else:
                ModernMessageBox.error(self, "Error", f"✗ {error}")
    
    def showEvent(self, event):
        """Reload when shown"""
        super().showEvent(event)
        self.load_sales()
