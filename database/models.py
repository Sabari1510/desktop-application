"""
Database Schema and Models
"""
import sqlite3
from datetime import datetime
from config.settings import DATABASE_PATH


class DatabaseSchema:
    """Database schema creation and management"""
    
    @staticmethod
    def create_tables(conn):
        """Create all database tables"""
        cursor = conn.cursor()
        
        # Users Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('admin', 'user')),
                full_name TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Items Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS items (
                item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                code TEXT UNIQUE NOT NULL,
                unit TEXT NOT NULL CHECK(unit IN ('kg', 'liter', 'piece', 'box')),
                category TEXT NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Inventory Table (Batch-wise tracking)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS inventory (
                inventory_id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id INTEGER NOT NULL,
                batch_no TEXT NOT NULL,
                quantity REAL NOT NULL DEFAULT 0,
                purchase_rate REAL NOT NULL,
                selling_rate REAL NOT NULL,
                expiry_date DATE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (item_id) REFERENCES items(item_id) ON DELETE CASCADE,
                UNIQUE(item_id, batch_no)
            )
        ''')
        
        # Suppliers Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS suppliers (
                supplier_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact_person TEXT,
                phone TEXT,
                email TEXT,
                address TEXT,
                gstin TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Dealers Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS dealers (
                dealer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                contact_person TEXT,
                phone TEXT,
                email TEXT,
                address TEXT,
                gstin TEXT,
                credit_limit REAL DEFAULT 0,
                outstanding_balance REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Purchases Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS purchases (
                purchase_id INTEGER PRIMARY KEY AUTOINCREMENT,
                supplier_id INTEGER NOT NULL,
                purchase_date DATE NOT NULL,
                total_amount REAL NOT NULL,
                notes TEXT,
                created_by INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id),
                FOREIGN KEY (created_by) REFERENCES users(user_id)
            )
        ''')
        
        # Purchase Items Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS purchase_items (
                purchase_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                purchase_id INTEGER NOT NULL,
                item_id INTEGER NOT NULL,
                batch_no TEXT NOT NULL,
                quantity REAL NOT NULL,
                rate REAL NOT NULL,
                amount REAL NOT NULL,
                expiry_date DATE,
                FOREIGN KEY (purchase_id) REFERENCES purchases(purchase_id) ON DELETE CASCADE,
                FOREIGN KEY (item_id) REFERENCES items(item_id)
            )
        ''')
        
        # Sales Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales (
                sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_no TEXT UNIQUE NOT NULL,
                dealer_id INTEGER NOT NULL,
                sale_date DATE NOT NULL,
                subtotal REAL NOT NULL,
                tax_amount REAL NOT NULL,
                discount REAL DEFAULT 0,
                total_amount REAL NOT NULL,
                notes TEXT,
                created_by INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (dealer_id) REFERENCES dealers(dealer_id),
                FOREIGN KEY (created_by) REFERENCES users(user_id)
            )
        ''')
        
        # Sale Items Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sale_items (
                sale_item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                sale_id INTEGER NOT NULL,
                inventory_id INTEGER NOT NULL,
                quantity REAL NOT NULL,
                rate REAL NOT NULL,
                amount REAL NOT NULL,
                FOREIGN KEY (sale_id) REFERENCES sales(sale_id) ON DELETE CASCADE,
                FOREIGN KEY (inventory_id) REFERENCES inventory(inventory_id)
            )
        ''')
        
        # Create indexes for better performance
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_inventory_item ON inventory(item_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_purchase_supplier ON purchases(supplier_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_purchase_date ON purchases(purchase_date)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sale_dealer ON sales(dealer_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_sale_date ON sales(sale_date)')
        
        conn.commit()
        print("✓ Database tables created successfully")


def initialize_database():
    """Initialize the database with schema"""
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        DatabaseSchema.create_tables(conn)
        conn.close()
        return True
    except Exception as e:
        print(f"Error initializing database: {e}")
        return False


if __name__ == "__main__":
    initialize_database()
