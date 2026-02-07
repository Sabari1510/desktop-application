"""
Supplier View - Manage Suppliers
"""
from PySide6.QtWidgets import *
from PySide6.QtCore import Qt
from services.supplier_service import SupplierService
from utils.validators import validate_required
from ui.animated_widgets import ModernMessageBox
from ui.icons import Icons
from ui.modern_components import IconButton, SearchBox, ToastManager, ViewHeader, ModernTableWidget
from ui.styles.design_tokens import Spacing


class SupplierView(QWidget):
    """Supplier management view"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.load_suppliers()
    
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
        self.header = ViewHeader("Supplier Management", "Manage your dye suppliers and contacts")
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
        self.search_input = SearchBox("Search suppliers...")
        self.search_input.search_input.textChanged.connect(self.search_suppliers)
        toolbar.addWidget(self.search_input)
        toolbar.addStretch()
        
        add_btn = QPushButton("+ Add Supplier")
        add_btn.setFixedHeight(40)
        add_btn.setMinimumWidth(140)
        add_btn.clicked.connect(self.add_supplier)
        toolbar.addWidget(add_btn)
        
        refresh_btn = QPushButton("↺ Refresh")
        refresh_btn.setProperty("class", "secondary")
        refresh_btn.setFixedHeight(40)
        refresh_btn.setMinimumWidth(110)
        refresh_btn.clicked.connect(self.load_suppliers)
        toolbar.addWidget(refresh_btn)
        
        layout.addWidget(toolbar_container)
        
        # Suppliers table
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Contact Person", "Phone", "Email", "GSTIN", "Actions"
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
        self.table.setMinimumHeight(400)
        layout.addWidget(self.table)
        
        layout.addStretch()
        
        # Set content
        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)
    
    def load_suppliers(self):
        """Load all suppliers"""
        try:
            suppliers = SupplierService.get_all_suppliers()
            self.populate_table(suppliers)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load suppliers: {e}")
    
    def populate_table(self, suppliers):
        """Populate table with suppliers"""
        self.table.setRowCount(len(suppliers))
        
        for row, supplier in enumerate(suppliers):
            # ID
            id_item = QTableWidgetItem(str(supplier['supplier_id']))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 0, id_item)
            
            # Other fields
            self.table.setItem(row, 1, QTableWidgetItem(supplier['name']))
            self.table.setItem(row, 2, QTableWidgetItem(supplier.get('contact_person', '')))
            self.table.setItem(row, 3, QTableWidgetItem(supplier.get('phone', '')))
            self.table.setItem(row, 4, QTableWidgetItem(supplier.get('email', '')))
            self.table.setItem(row, 5, QTableWidgetItem(supplier.get('gstin', '')))
            
            # Actions - Create button widget
            actions_widget = QWidget()
            actions_widget.setStyleSheet("background: transparent;")
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(0, 0, 0, 0)
            actions_layout.setSpacing(8)
            actions_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            # Edit button (Eye icon)
            edit_btn = IconButton(Icons.VIEW, "View/Edit Supplier")
            edit_btn.setObjectName("editButton")
            edit_btn.clicked.connect(lambda *args, s=supplier: self.edit_supplier(s))
            actions_layout.addWidget(edit_btn)
            
            # Delete button (Cross icon)
            delete_btn = IconButton(Icons.DELETE, "Delete Supplier")
            delete_btn.setObjectName("deleteButton")
            delete_btn.clicked.connect(lambda *args, s=supplier: self.delete_supplier(s))
            actions_layout.addWidget(delete_btn)
            
            # actions_layout.addStretch() # Removed stretch to keep buttons centered
            
            self.table.setCellWidget(row, 6, actions_widget)
            
        # Set row height for better visibility
        for row in range(self.table.rowCount()):
            self.table.setRowHeight(row, 60)
    
    def search_suppliers(self, text):
        """Search suppliers"""
        if not text:
            self.load_suppliers()
            return
        
        try:
            suppliers = SupplierService.search_suppliers(text)
            self.populate_table(suppliers)
        except Exception as e:
            print(f"Search error: {e}")
    
    def add_supplier(self):
        """Add new supplier"""
        dialog = SupplierDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            success, error = SupplierService.create_supplier(
                data['name'], data['contact_person'], data['phone'],
                data['email'], data['address'], data['gstin']
            )
            
            if success:
                ToastManager().show("Supplier added successfully!", "success")
                self.load_suppliers()
            else:
                ModernMessageBox.error(self, "Error", f"✗ {error}")
    
    def edit_supplier(self, supplier):
        """Edit supplier"""
        dialog = SupplierDialog(self, supplier)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()
            success, error = SupplierService.update_supplier(
                supplier['supplier_id'], data['name'], data['contact_person'],
                data['phone'], data['email'], data['address'], data['gstin']
            )
            
            if success:
                ToastManager().show("Supplier updated successfully!", "success")
                self.load_suppliers()
            else:
                ModernMessageBox.error(self, "Error", f"✗ {error}")
    
    def delete_supplier(self, supplier):
        """Delete supplier"""
        reply = QMessageBox.question(
            self, "Confirm Delete",
            f"Are you sure you want to delete '{supplier['name']}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success, error = SupplierService.delete_supplier(supplier['supplier_id'])
            
            if success:
                ToastManager().show("Supplier deleted successfully!", "success")
                self.load_suppliers()
            else:
                ModernMessageBox.error(self, "Error", f"✗ {error}")
    
    def showEvent(self, event):
        """Reload when shown"""
        super().showEvent(event)
        self.load_suppliers()


class SupplierDialog(QDialog):
    """Dialog for adding/editing suppliers"""
    
    def __init__(self, parent=None, supplier=None):
        super().__init__(parent)
        self.supplier = supplier
        self.init_ui()
        if supplier:
            self.load_supplier_data()
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("Add Supplier" if not self.supplier else "Edit Supplier")
        self.setMinimumWidth(500)
        
        layout = QFormLayout(self)
        
        self.name_input = QLineEdit()
        layout.addRow("Supplier Name*:", self.name_input)
        
        self.contact_input = QLineEdit()
        layout.addRow("Contact Person:", self.contact_input)
        
        self.phone_input = QLineEdit()
        layout.addRow("Phone:", self.phone_input)
        
        self.email_input = QLineEdit()
        layout.addRow("Email:", self.email_input)
        
        self.address_input = QTextEdit()
        self.address_input.setMaximumHeight(80)
        layout.addRow("Address:", self.address_input)
        
        self.gstin_input = QLineEdit()
        layout.addRow("GSTIN:", self.gstin_input)
        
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
    
    def load_supplier_data(self):
        """Load existing supplier data"""
        self.name_input.setText(self.supplier['name'])
        self.contact_input.setText(self.supplier.get('contact_person', ''))
        self.phone_input.setText(self.supplier.get('phone', ''))
        self.email_input.setText(self.supplier.get('email', ''))
        self.address_input.setPlainText(self.supplier.get('address', ''))
        self.gstin_input.setText(self.supplier.get('gstin', ''))
    
    def save(self):
        """Validate and save"""
        if not validate_required(self.name_input.text()):
            QMessageBox.warning(self, "Validation Error", "Supplier name is required")
            return
        
        self.accept()
    
    def get_data(self):
        """Get form data"""
        return {
            'name': self.name_input.text().strip(),
            'contact_person': self.contact_input.text().strip(),
            'phone': self.phone_input.text().strip(),
            'email': self.email_input.text().strip(),
            'address': self.address_input.toPlainText().strip(),
            'gstin': self.gstin_input.text().strip()
        }
