"""
Seed Database with Sample Data
"""
import bcrypt
from datetime import datetime, timedelta
from database.db_manager import db


def hash_password(password):
    """Hash a password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')


def seed_users():
    """Create default users"""
    users = [
        ('admin', hash_password('admin123'), 'admin', 'System Administrator'),
        ('user1', hash_password('user123'), 'user', 'John Doe'),
    ]
    
    query = "INSERT OR IGNORE INTO users (username, password_hash, role, full_name) VALUES (?, ?, ?, ?)"
    db.execute_many(query, users)
    print("✓ Users seeded")


def seed_items():
    """Create sample dye items"""
    items = [
        ('Reactive Red 195', 'RR-195', 'kg', 'Reactive Dyes', 'High quality reactive red dye'),
        ('Reactive Blue 19', 'RB-19', 'kg', 'Reactive Dyes', 'Reactive blue dye for cotton'),
        ('Disperse Yellow 54', 'DY-54', 'kg', 'Disperse Dyes', 'Disperse yellow for polyester'),
        ('Acid Black 210', 'AB-210', 'kg', 'Acid Dyes', 'Acid black dye for wool'),
        ('Direct Blue 71', 'DB-71', 'kg', 'Direct Dyes', 'Direct blue dye'),
        ('Vat Orange 1', 'VO-1', 'kg', 'Vat Dyes', 'Vat orange dye'),
        ('Reactive Yellow 145', 'RY-145', 'kg', 'Reactive Dyes', 'Reactive yellow dye'),
        ('Disperse Red 60', 'DR-60', 'kg', 'Disperse Dyes', 'Disperse red for synthetic fibers'),
        ('Acid Green 25', 'AG-25', 'kg', 'Acid Dyes', 'Acid green dye'),
        ('Direct Red 80', 'DR-80', 'kg', 'Direct Dyes', 'Direct red dye'),
    ]
    
    query = "INSERT OR IGNORE INTO items (name, code, unit, category, description) VALUES (?, ?, ?, ?, ?)"
    db.execute_many(query, items)
    print("✓ Items seeded")


def seed_suppliers():
    """Create sample suppliers"""
    suppliers = [
        ('Dyechem Industries', 'Rajesh Kumar', '9876543210', 'rajesh@dyechem.com', 
         '123 Industrial Area, Mumbai, Maharashtra', '27AABCD1234E1Z5'),
        ('Color Solutions Pvt Ltd', 'Priya Sharma', '9876543211', 'priya@colorsol.com',
         '456 Chemical Park, Ahmedabad, Gujarat', '24AABCD5678F1Z5'),
        ('Rainbow Chemicals', 'Amit Patel', '9876543212', 'amit@rainbow.com',
         '789 Dye Street, Surat, Gujarat', '24AABCD9012G1Z5'),
    ]
    
    query = """INSERT OR IGNORE INTO suppliers 
               (name, contact_person, phone, email, address, gstin) 
               VALUES (?, ?, ?, ?, ?, ?)"""
    db.execute_many(query, suppliers)
    print("✓ Suppliers seeded")


def seed_dealers():
    """Create sample dealers"""
    dealers = [
        ('Textile Traders', 'Suresh Reddy', '9876543220', 'suresh@textile.com',
         '321 Market Road, Tirupur, Tamil Nadu', '33AABCD1111H1Z5', 100000, 0),
        ('Fabric World', 'Meena Singh', '9876543221', 'meena@fabric.com',
         '654 Cloth Market, Ludhiana, Punjab', '03AABCD2222I1Z5', 150000, 0),
        ('Dye Distributors', 'Vikram Joshi', '9876543222', 'vikram@dyedist.com',
         '987 Trade Center, Indore, MP', '23AABCD3333J1Z5', 80000, 0),
    ]
    
    query = """INSERT OR IGNORE INTO dealers 
               (name, contact_person, phone, email, address, gstin, credit_limit, outstanding_balance) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)"""
    db.execute_many(query, dealers)
    print("✓ Dealers seeded")


def seed_inventory():
    """Create sample inventory batches"""
    # Get item IDs
    items = db.execute_query("SELECT item_id FROM items LIMIT 10")
    
    inventory_data = []
    batch_counter = 1
    
    for item in items:
        item_id = item[0]
        # Create 2-3 batches per item
        for i in range(2):
            batch_no = f"BATCH{batch_counter:04d}"
            quantity = 50 + (i * 25)
            purchase_rate = 200 + (item_id * 10)
            selling_rate = purchase_rate * 1.3  # 30% markup
            expiry_date = (datetime.now() + timedelta(days=365 + (i * 180))).strftime('%Y-%m-%d')
            
            inventory_data.append((
                item_id, batch_no, quantity, purchase_rate, selling_rate, expiry_date
            ))
            batch_counter += 1
    
    query = """INSERT OR IGNORE INTO inventory 
               (item_id, batch_no, quantity, purchase_rate, selling_rate, expiry_date) 
               VALUES (?, ?, ?, ?, ?, ?)"""
    db.execute_many(query, inventory_data)
    print("✓ Inventory seeded")


def seed_purchases():
    """Create sample purchase records"""
    # Get supplier and user IDs
    suppliers = db.execute_query("SELECT supplier_id FROM suppliers")
    users = db.execute_query("SELECT user_id FROM users WHERE role='admin' LIMIT 1")
    items = db.execute_query("SELECT item_id FROM items LIMIT 5")
    
    if not users:
        print("⚠ No admin user found, skipping purchase seeding")
        return
    
    user_id = users[0][0]
    
    # Create 3 sample purchases
    for i, supplier in enumerate(suppliers[:3]):
        supplier_id = supplier[0]
        purchase_date = (datetime.now() - timedelta(days=30 - (i * 10))).strftime('%Y-%m-%d')
        
        # Insert purchase header
        purchase_id = db.execute_update(
            """INSERT INTO purchases (supplier_id, purchase_date, total_amount, created_by, notes) 
               VALUES (?, ?, ?, ?, ?)""",
            (supplier_id, purchase_date, 0, user_id, f'Sample purchase {i+1}')
        )
        
        # Insert purchase items
        total = 0
        for j, item in enumerate(items[:3]):
            item_id = item[0]
            batch_no = f"BATCH{(i*3 + j + 1):04d}"
            quantity = 50
            rate = 200 + (j * 50)
            amount = quantity * rate
            total += amount
            
            db.execute_update(
                """INSERT INTO purchase_items 
                   (purchase_id, item_id, batch_no, quantity, rate, amount, expiry_date) 
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (purchase_id, item_id, batch_no, quantity, rate, amount, 
                 (datetime.now() + timedelta(days=365)).strftime('%Y-%m-%d'))
            )
        
        # Update purchase total
        db.execute_update(
            "UPDATE purchases SET total_amount = ? WHERE purchase_id = ?",
            (total, purchase_id)
        )
    
    print("✓ Purchases seeded")


def seed_all():
    """Seed all data"""
    print("\n🌱 Seeding database with sample data...")
    seed_users()
    seed_items()
    seed_suppliers()
    seed_dealers()
    seed_inventory()
    seed_purchases()
    print("✅ Database seeding completed!\n")


if __name__ == "__main__":
    seed_all()
