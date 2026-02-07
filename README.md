# Inventory Management System

A comprehensive desktop application for managing inventory, purchases, sales, and analytics for a chemical dye trading company.

## Features

- ✅ User Authentication with Role-Based Access
- ✅ Inventory Management (Items & Batch Tracking)
- ✅ Supplier Management
- ✅ Dealer/Customer Management
- ✅ Purchase Management with Auto Stock Update
- ✅ Sales Management with Auto Invoice Numbering
- ✅ Dashboard with Key Metrics
- ✅ Analytics & Reports
- ✅ Low Stock & Expiry Alerts
- ✅ Modern PyQt6 UI

## Technology Stack

- **UI Framework**: PyQt6
- **Database**: SQLite
- **Backend**: Python 3.8+
- **Security**: bcrypt for password hashing
- **Analytics**: Pandas, Matplotlib

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Navigate to project directory**
   ```bash
   cd "a:\SEM-6\Consultancy Project\inventory-management"
   ```

2. **Create virtual environment** (recommended)
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment**
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application**
   ```bash
   python main.py
   ```

## Default Login Credentials

- **Username**: `admin`
- **Password**: `admin123`
- **Role**: Administrator

Additional user:
- **Username**: `user1`
- **Password**: `user123`
- **Role**: User

## Project Structure

```
inventory-management/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── config/
│   └── settings.py        # Configuration settings
├── database/
│   ├── models.py          # Database schema
│   ├── db_manager.py      # Database connection manager
│   └── seed_data.py       # Sample data seeding
├── services/
│   ├── auth_service.py    # Authentication logic
│   ├── inventory_service.py
│   ├── supplier_service.py
│   ├── dealer_service.py
│   ├── purchase_service.py
│   └── sales_service.py
├── ui/
│   ├── main_window.py     # Main application window
│   ├── login_window.py    # Login screen
│   ├── dashboard.py       # Dashboard view
│   ├── inventory/         # Inventory module UI
│   ├── suppliers/         # Supplier module UI
│   ├── dealers/           # Dealer module UI
│   ├── purchases/         # Purchase module UI
│   ├── sales/             # Sales module UI
│   └── analytics/         # Analytics module UI
├── utils/
│   ├── validators.py      # Input validation
│   └── helpers.py         # Utility functions
└── resources/
    └── styles/
        └── main.qss       # Application stylesheet
```

## Database Schema

The application uses SQLite with the following tables:

- **users** - User accounts and authentication
- **items** - Dye items/products
- **inventory** - Batch-wise stock tracking
- **suppliers** - Supplier information
- **dealers** - Customer/dealer information
- **purchases** - Purchase orders
- **purchase_items** - Purchase line items
- **sales** - Sales invoices
- **sale_items** - Sales line items

## Usage Guide

### Dashboard
- View key metrics (total items, low stock, stock value, expiring items)
- See recent transactions

### Inventory Management
- Add new dye items with code, category, unit
- View all items with total stock
- Search and filter items
- Edit/delete items

### Supplier Management
- Add supplier details (name, contact, GSTIN)
- Track purchase history
- Search suppliers

### Dealer Management
- Add dealer/customer information
- Set credit limits
- Track outstanding balances

### Purchase Module
- Create purchase orders
- Add multiple items with batch numbers
- Automatic stock increment
- Track expiry dates

### Sales Module
- Create sales invoices
- Auto-generate invoice numbers
- Calculate taxes and discounts
- Automatic stock deduction
- View sales history

### Analytics
- Sales reports (daily, monthly)
- Stock valuation
- Low stock alerts
- Expiry warnings
- Charts and visualizations

## Development Notes

### Adding New Features

1. **Database Changes**: Update `database/models.py`
2. **Business Logic**: Add service in `services/`
3. **UI**: Create view in `ui/`
4. **Navigation**: Update `ui/main_window.py`

### Customization

- **Theme**: Edit `resources/styles/main.qss`
- **Settings**: Modify `config/settings.py`
- **Business Rules**: Update service files

## Packaging for Distribution

To create a standalone executable:

```bash
pip install pyinstaller
pyinstaller --name="InventoryManagement" --windowed --onefile main.py
```

The executable will be in the `dist/` folder.

## Troubleshooting

### Database Issues
- Delete `inventory.db` and restart to recreate with fresh data

### Import Errors
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### UI Not Loading
- Check if `resources/styles/main.qss` exists
- Verify PyQt6 installation

## Future Enhancements

- PDF Invoice Generation (currently excluded)
- Barcode scanning
- Multi-branch support
- Cloud backup
- GST return filing
- Email notifications
- Advanced reporting with export to Excel

## License

This project is developed for academic and business purposes.

## Support

For issues or questions, contact the development team.

---

**Version**: 1.0.0  
**Last Updated**: January 2026
