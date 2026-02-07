"""
Purchase View - Manage Purchases
"""
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from services.purchase_service import PurchaseService
from services.supplier_service import SupplierService
from utils.helpers import format_currency
from ui.animated_widgets import ModernMessageBox
from ui.icons import Icons
from ui.modern_components import IconButton, SearchBox, ToastManager, ViewHeader, ModernTableWidget
from ui.styles.design_tokens import Spacing


class PurchaseView(QWidget):
    """Purchase management view"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_purchases()
    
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
        self.header = ViewHeader("Purchase Management", "Manage purchase orders and track inventory purchases")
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
        self.search_input = SearchBox("Search purchases...")
        self.search_input.search_input.textChanged.connect(self.search_purchases)
        toolbar.addWidget(self.search_input)
        toolbar.addStretch()
        
        add_btn = QPushButton("+ New Purchase")
        add_btn.setFixedHeight(40)
        add_btn.setMinimumWidth(140)
        add_btn.clicked.connect(self.add_purchase)
        toolbar.addWidget(add_btn)
        
        refresh_btn = QPushButton("↺ Refresh")
        refresh_btn.setProperty("class", "secondary")
        refresh_btn.setFixedHeight(40)
        refresh_btn.setMinimumWidth(110)
        refresh_btn.clicked.connect(self.load_purchases)
        toolbar.addWidget(refresh_btn)
        
        layout.addWidget(toolbar_container)
        
        # Purchases table
        self.table = ModernTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "ID", "Date", "Supplier", "Total Items", "Total Amount", "Actions"
        ])
        
        # Configure columns
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch) # Default all to stretch
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)   # ID is fixed
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)   # Actions is fixed
        self.table.setColumnWidth(0, 60)   # Fixed width for ID
        self.table.setColumnWidth(5, 120)  # Fixed width for actions
        
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setMinimumHeight(400)
        layout.addWidget(self.table)
        
        layout.addStretch()
        
        # Set content
        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)
    
    def load_purchases(self):
        """Load all purchases"""
        try:
            purchases = PurchaseService.get_all_purchases()
            self.populate_table(purchases)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load purchases: {e}")
    
    def populate_table(self, purchases):
        """Populate table with purchases"""
        self.table.setRowCount(len(purchases))
        
        for row, purchase in enumerate(purchases):
            # ID
            id_item = QTableWidgetItem(str(purchase['purchase_id']))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 0, id_item)
            
            # Date
            self.table.setItem(row, 1, QTableWidgetItem(purchase['purchase_date']))
            
            # Supplier
            self.table.setItem(row, 2, QTableWidgetItem(purchase.get('supplier_name', 'N/A')))
            
            # Total Items
            items_item = QTableWidgetItem(str(purchase.get('total_items', 0)))
            items_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 3, items_item)
            
            # Total Amount
            amount_item = QTableWidgetItem(format_currency(purchase.get('total_amount', 0)))
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            amount_item.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            self.table.setItem(row, 4, amount_item)
            
            # Actions
            actions_widget = QWidget()
            actions_widget.setStyleSheet("background: transparent;")
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(0, 0, 0, 0)
            actions_layout.setSpacing(8)
            actions_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # View button (Eye icon)
            view_btn = IconButton(Icons.VIEW, "View Purchase Details")
            view_btn.setObjectName("editButton")
            view_btn.clicked.connect(lambda *args, p=purchase: self.view_purchase(p))
            actions_layout.addWidget(view_btn)
            
            # Delete button (Cross icon)
            delete_btn = IconButton(Icons.DELETE, "Delete Purchase")
            delete_btn.setObjectName("deleteButton")
            delete_btn.clicked.connect(lambda *args, p=purchase: self.delete_purchase(p))
            actions_layout.addWidget(delete_btn)
            
            # actions_layout.addStretch() # Removed stretch to keep buttons centered
            
            self.table.setCellWidget(row, 5, actions_widget)
            
        # Set row height
        for row in range(self.table.rowCount()):
            self.table.setRowHeight(row, 60)
    
    def search_purchases(self, text):
        """Search purchases"""
        if not text:
            self.load_purchases()
            return
        
        try:
            purchases = PurchaseService.search_purchases(text)
            self.populate_table(purchases)
        except Exception as e:
            print(f"Search error: {e}")
    
    def add_purchase(self):
        """Add new purchase"""
        ModernMessageBox.info(self, "Coming Soon", "Purchase creation form will be available soon!")
    
    def view_purchase(self, purchase):
        """View purchase details"""
        ModernMessageBox.info(self, "Purchase Details", 
            f"Purchase ID: {purchase['purchase_id']}\n"
            f"Date: {purchase['purchase_date']}\n"
            f"Supplier: {purchase.get('supplier_name', 'N/A')}\n"
            f"Total: {format_currency(purchase.get('total_amount', 0))}")
    
    def delete_purchase(self, purchase):
        """Delete purchase"""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete purchase #{purchase['purchase_id']}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success, error = PurchaseService.delete_purchase(purchase['purchase_id'])
            
            if success:
                ToastManager().show("Purchase deleted successfully!", "success")
                self.load_purchases()
            else:
                ModernMessageBox.error(self, "Error", f"✗ {error}")
    
    def showEvent(self, event):
        """Reload when shown"""
        super().showEvent(event)
        self.load_purchases()
