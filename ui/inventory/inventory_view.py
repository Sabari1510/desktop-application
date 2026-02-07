"""
Inventory View - Manage Items and Stock
"""
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from services.inventory_service import InventoryService
from utils.helpers import format_currency
from utils.validators import validate_required
from ui.animated_widgets import ModernMessageBox
from ui.icons import Icons
from ui.modern_components import IconButton, SearchBox, ToastManager, ViewHeader, ModernTableWidget
from ui.styles.design_tokens import Spacing


class InventoryView(QWidget):
    """Inventory management view"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_items()
    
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
        self.header = ViewHeader("Inventory Management", "Manage your dye items and stock levels")
        layout.addWidget(self.header)
        
        # Toolbar with modern design
        toolbar_container = QFrame()
        toolbar_container.setFixedHeight(70)
        toolbar_container.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #e5e7eb;
                border-radius: 8px;
            }
        """)
        toolbar_layout = QHBoxLayout(toolbar_container)
        toolbar_layout.setContentsMargins(16, 15, 16, 15)
        toolbar_layout.setSpacing(12)
        toolbar_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        
        # Search Box
        self.search_box = SearchBox("Search items...")
        self.search_box.search_input.textChanged.connect(self.search_items)
        toolbar_layout.addWidget(self.search_box)
        toolbar_layout.addStretch()
        
        # Action buttons
        add_btn = QPushButton("+ Add New Item")
        add_btn.setFixedHeight(40)
        add_btn.setMinimumWidth(140)
        add_btn.clicked.connect(self.add_item)
        toolbar_layout.addWidget(add_btn)
        
        refresh_btn = QPushButton("↺ Refresh")
        refresh_btn.setProperty("class", "secondary")
        refresh_btn.setFixedHeight(40)
        refresh_btn.setMinimumWidth(110)
        refresh_btn.clicked.connect(self.load_items)
        toolbar_layout.addWidget(refresh_btn)
        
        layout.addWidget(toolbar_container)
        
        # Items table with improved styling
        self.table = ModernTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "ID", "Code", "Name", "Category", "Unit", "Rate", "Supplier", "Total Stock", "Actions"
        ])
        
        # Configure columns
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch) # Default all to stretch
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)   # ID
        header.setSectionResizeMode(8, QHeaderView.ResizeMode.Fixed)   # Actions
        self.table.setColumnWidth(0, 50)
        self.table.setColumnWidth(8, 120)
        
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setMinimumHeight(400)
        layout.addWidget(self.table)
        
        layout.addStretch()
        
        # Set content
        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)
    
    def load_items(self):
        """Load all items"""
        try:
            items = InventoryService.get_all_items()
            self.populate_table(items)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load items: {e}")
    
    def populate_table(self, items):
        """Populate table with items"""
        self.table.setRowCount(len(items))
        
        for row, item in enumerate(items):
            # ID
            id_item = QTableWidgetItem(str(item['item_id']))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 0, id_item)
            
            # Code
            code_item = QTableWidgetItem(item['code'])
            code_item.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
            self.table.setItem(row, 1, code_item)
            
            # Name
            self.table.setItem(row, 2, QTableWidgetItem(item['name']))
            
            # Category
            self.table.setItem(row, 3, QTableWidgetItem(item['category']))
            
            # Unit
            unit_item = QTableWidgetItem(item.get('unit', ''))
            unit_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 4, unit_item)
            
            # Rate (Minimum Selling Rate)
            rate = item.get('min_price', 0) or 0
            rate_item = QTableWidgetItem(format_currency(rate))
            rate_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(row, 5, rate_item)
            
            # Supplier
            supplier_text = item.get('suppliers') or "-"
            supplier_item = QTableWidgetItem(supplier_text)
            supplier_item.setToolTip(supplier_text)
            self.table.setItem(row, 6, supplier_item)
            
            # Total Stock with color coding
            stock = item.get('stock_qty', 0)
            stock_item = QTableWidgetItem(f"{stock:.2f}")
            stock_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            stock_item.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            
            # Color code based on stock level
            if stock < 50:
                stock_item.setForeground(Qt.GlobalColor.red)
            elif stock < 100:
                from PySide6.QtGui import QColor
                stock_item.setForeground(QColor("#F59E0B"))  # Orange
            else:
                from PySide6.QtGui import QColor
                stock_item.setForeground(QColor("#10B981"))  # Green
                
            self.table.setItem(row, 7, stock_item)
            
            # Actions - Create button widget
            actions_widget = QWidget()
            actions_widget.setStyleSheet("background: transparent;")
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(0, 0, 0, 0)
            actions_layout.setSpacing(8)
            actions_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Edit button (Eye icon)
            edit_btn = IconButton(Icons.VIEW, "View/Edit Item")
            edit_btn.setObjectName("editButton")
            edit_btn.clicked.connect(lambda *args, i=item: self.edit_item(i))
            actions_layout.addWidget(edit_btn)
            
            # Delete button (Cross icon)
            delete_btn = IconButton(Icons.DELETE, "Delete Item")
            delete_btn.setObjectName("deleteButton")
            delete_btn.clicked.connect(lambda *args, i=item: self.delete_item(i))
            actions_layout.addWidget(delete_btn)
            
            # actions_layout.addStretch() # Removed stretch to keep buttons centered
            
            self.table.setCellWidget(row, 8, actions_widget)
            
        # Set row height for better visibility
        for row in range(self.table.rowCount()):
            self.table.setRowHeight(row, 60)
    
    def search_items(self, text):
        """Search items"""
        if not text:
            self.load_items()
            return
        
        try:
            items = InventoryService.search_items(text)
            self.populate_table(items)
        except Exception as e:
            print(f"Search error: {e}")
    
    def add_item(self):
        """Add new item"""
        dialog = ItemDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            success, error = InventoryService.create_item(
                data['name'], data['code'], data['unit'], 
                data['category'], data['description'],
                data.get('initial_qty', 0),
                data.get('purchase_rate', 0),
                data.get('selling_rate', 0),
                data.get('batch_no', 'B-001')
            )
            
            if success:
                ToastManager().show("Item added successfully!", "success")
                self.load_items()
            else:
                ModernMessageBox.error(self, "Error", f"✗ {error}")
    
    def edit_item(self, item):
        """Edit item"""
        dialog = ItemDialog(self, item)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            success, error = InventoryService.update_item(
                item['item_id'], data['name'], data['code'], 
                data['unit'], data['category'], data['description']
            )
            
            if success:
                ToastManager().show("Item updated successfully!", "success")
                self.load_items()
            else:
                ModernMessageBox.error(self, "Error", f"✗ {error}")
    
    def delete_item(self, item):
        """Delete item"""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete '{item['name']}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success, error = InventoryService.delete_item(item['item_id'])
            
            if success:
                ToastManager().show("Item deleted successfully!", "success")
                self.load_items()
            else:
                ModernMessageBox.error(self, "Error", f"✗ {error}")
    
    def showEvent(self, event):
        """Reload when shown"""
        super().showEvent(event)
        self.load_items()


class ItemDialog(QDialog):
    """Dialog for adding/editing items"""
    
    def __init__(self, parent=None, item=None):
        super().__init__(parent)
        self.item = item
        self.init_ui()
        if item:
            self.load_item_data()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("Add Item" if not self.item else "Edit Item")
        self.setMinimumWidth(500)
        
        layout = QFormLayout(self)
        
        self.code_input = QLineEdit()
        layout.addRow("Item Code*:", self.code_input)
        
        self.name_input = QLineEdit()
        layout.addRow("Item Name*:", self.name_input)
        
        # Category dropdown
        self.category_combo = QComboBox()
        self.category_combo.setEditable(True)
        categories = ["Reactive", "Vat", "Direct", "Sulfur", "Acid", "Mordant", "Disperse", "Solvent", "Basic (Cationic)"]
        self.category_combo.addItems(categories)
        layout.addRow("Category*:", self.category_combo)
        
        self.unit_combo = QComboBox()
        self.unit_combo.addItems(["kg", "liter", "piece", "box"])
        layout.addRow("Unit*:", self.unit_combo)
        
        # Opening stock section (Only for adding new items)
        if not self.item:
            # Separator
            separator = QFrame()
            separator.setFrameShape(QFrame.Shape.HLine)
            separator.setFrameShadow(QFrame.Shadow.Sunken)
            separator.setStyleSheet("margin: 10px 0; color: #E2E8F0;")
            layout.addRow(separator)
            
            section_label = QLabel("Opening Stock Info")
            section_label.setStyleSheet("font-weight: bold; color: #64748B; margin-bottom: 5px;")
            layout.addRow(section_label)
            
            self.qty_input = QDoubleSpinBox()
            self.qty_input.setRange(0, 1000000)
            self.qty_input.setSuffix(" units")
            layout.addRow("Initial Quantity:", self.qty_input)
            
            self.purchase_rate_input = QDoubleSpinBox()
            self.purchase_rate_input.setRange(0, 1000000)
            self.purchase_rate_input.setPrefix("₹")
            layout.addRow("Purchase Rate:", self.purchase_rate_input)
            
            self.selling_rate_input = QDoubleSpinBox()
            self.selling_rate_input.setRange(0, 1000000)
            self.selling_rate_input.setPrefix("₹")
            layout.addRow("Selling Rate:", self.selling_rate_input)
            
            self.batch_input = QLineEdit()
            self.batch_input.setPlaceholderText("e.g. B-001")
            self.batch_input.setText("B-001")
            layout.addRow("Batch No:", self.batch_input)
        
        # Buttons
        button_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        save_btn.setObjectName("btnSuccess")
        save_btn.clicked.connect(self.save)
        button_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        layout.addRow("", button_layout)
    
    def load_item_data(self):
        """Load existing item data"""
        self.code_input.setText(self.item['code'])
        self.name_input.setText(self.item['name'])
        self.category_combo.setCurrentText(self.item['category'])
        self.unit_combo.setCurrentText(self.item['unit'])
    
    def save(self):
        """Validate and save"""
        if not validate_required(self.code_input.text()):
            QMessageBox.warning(self, "Validation Error", "Item code is required")
            return
        
        if not validate_required(self.name_input.text()):
            QMessageBox.warning(self, "Validation Error", "Item name is required")
            return
        
        if not validate_required(self.category_combo.currentText()):
            QMessageBox.warning(self, "Validation Error", "Category is required")
            return
        
        self.accept()
    
    def get_data(self):
        """Get form data"""
        data = {
            'code': self.code_input.text().strip(),
            'name': self.name_input.text().strip(),
            'category': self.category_combo.currentText().strip(),
            'unit': self.unit_combo.currentText(),
            'description': ''  # Empty description
        }
        
        # Add stock data if it's a new item
        if not self.item:
            data.update({
                'initial_qty': self.qty_input.value(),
                'purchase_rate': self.purchase_rate_input.value(),
                'selling_rate': self.selling_rate_input.value(),
                'batch_no': self.batch_input.text().strip() or "B-001"
            })
            
        return data
