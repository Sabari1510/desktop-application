"""
Inventory Service - Business Logic for Inventory Management
"""
from database.db_manager import db, dict_from_row, dicts_from_rows
from datetime import datetime
from config.settings import LOW_STOCK_THRESHOLD


class InventoryService:
    """Handle inventory operations"""
    
    @staticmethod
    def get_all_items():
        """Get all items with total stock and supplier details"""
        query = """
            SELECT 
                i.item_id, i.name, i.code, i.unit, i.category, i.description,
                COALESCE(SUM(inv.quantity), 0) as stock_qty,
                COUNT(DISTINCT inv.inventory_id) as batch_count,
                MIN(inv.selling_rate) as min_price,
                MAX(inv.selling_rate) as max_price,
                GROUP_CONCAT(DISTINCT s.name) as suppliers
            FROM items i
            LEFT JOIN inventory inv ON i.item_id = inv.item_id
            LEFT JOIN purchase_items pi ON inv.item_id = pi.item_id AND inv.batch_no = pi.batch_no
            LEFT JOIN purchases p ON pi.purchase_id = p.purchase_id
            LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id
            GROUP BY i.item_id
            ORDER BY i.name
        """
        results = db.execute_query(query)
        return dicts_from_rows(results)
    
    @staticmethod
    def get_item_by_id(item_id):
        """Get item details"""
        query = "SELECT * FROM items WHERE item_id = ?"
        results = db.execute_query(query, (item_id,))
        return dict_from_row(results[0]) if results else None
    
    @staticmethod
    def get_item_batches(item_id):
        """Get all batches for an item"""
        query = """
            SELECT * FROM inventory 
            WHERE item_id = ? AND quantity > 0
            ORDER BY expiry_date
        """
        results = db.execute_query(query, (item_id,))
        return dicts_from_rows(results)
    
    @staticmethod
    def create_item(name, code, unit, category, description="", initial_qty=0, purchase_rate=0, selling_rate=0, batch_no="B-001"):
        """Create a new item with optional initial stock"""
        try:
            # 1. Create the item
            item_id = db.execute_update(
                """INSERT INTO items (name, code, unit, category, description) 
                   VALUES (?, ?, ?, ?, ?)""",
                (name, code, unit, category, description)
            )
            
            # 2. Add initial stock if provided
            if initial_qty > 0:
                db.execute_update(
                    """INSERT INTO inventory (item_id, batch_no, quantity, purchase_rate, selling_rate) 
                       VALUES (?, ?, ?, ?, ?)""",
                    (item_id, batch_no, initial_qty, purchase_rate, selling_rate)
                )
            
            return item_id, None
        except Exception as e:
            if "UNIQUE constraint failed" in str(e):
                return None, "Item code already exists"
            return None, str(e)
    
    @staticmethod
    def update_item(item_id, name, code, unit, category, description=""):
        """Update an item"""
        try:
            db.execute_update(
                """UPDATE items 
                   SET name = ?, code = ?, unit = ?, category = ?, description = ?
                   WHERE item_id = ?""",
                (name, code, unit, category, description, item_id)
            )
            return True, None
        except Exception as e:
            if "UNIQUE constraint failed" in str(e):
                return False, "Item code already exists"
            return False, str(e)
    
    @staticmethod
    def delete_item(item_id):
        """Delete an item (only if no historical records)"""
        # Check if item has any batches in inventory (even 0 quantity)
        inventory = db.execute_query(
            "SELECT COUNT(*) as count FROM inventory WHERE item_id = ?",
            (item_id,)
        )
        
        # Check for historical purchase records
        purchases = db.execute_query(
            "SELECT COUNT(*) as count FROM purchase_items WHERE item_id = ?",
            (item_id,)
        )
        
        # Check for historical sales records
        sales = db.execute_query(
            "SELECT COUNT(*) as count FROM sales_items WHERE item_id = ?",
            (item_id,)
        )
        
        if purchases[0][0] > 0 or sales[0][0] > 0:
            return False, "Cannot delete item: It has historical purchase or sales records. Try deleting associated transactions first."
        
        try:
            # Delete associated inventory batches first (e.g. initial stock)
            db.execute_update("DELETE FROM inventory WHERE item_id = ?", (item_id,))
            # Then delete the item
            db.execute_update("DELETE FROM items WHERE item_id = ?", (item_id,))
            return True, None
        except Exception as e:
            return False, f"Database error: {str(e)}"
    
    @staticmethod
    def get_low_stock_items():
        """Get items with low stock"""
        query = """
            SELECT 
                i.item_id, i.name, i.code, i.unit,
                COALESCE(SUM(inv.quantity), 0) as stock_qty
            FROM items i
            LEFT JOIN inventory inv ON i.item_id = inv.item_id
            GROUP BY i.item_id
            HAVING SUM(inv.quantity) < ?
            ORDER BY SUM(inv.quantity) ASC
        """
        results = db.execute_query(query, (LOW_STOCK_THRESHOLD,))
        return dicts_from_rows(results)
    
    @staticmethod
    def get_expiring_items(days=30):
        """Get items expiring within specified days"""
        query = """
            SELECT 
                i.name, i.code, inv.batch_no, inv.quantity, 
                inv.expiry_date, inv.inventory_id
            FROM inventory inv
            JOIN items i ON inv.item_id = i.item_id
            WHERE inv.expiry_date IS NOT NULL 
            AND inv.expiry_date <= date('now', '+' || ? || ' days')
            AND inv.quantity > 0
            ORDER BY inv.expiry_date
        """
        results = db.execute_query(query, (days,))
        return dicts_from_rows(results)
    
    @staticmethod
    def get_stock_valuation():
        """Calculate total stock value"""
        query = """
            SELECT 
                SUM(quantity * purchase_rate) as purchase_value,
                SUM(quantity * selling_rate) as selling_value
            FROM inventory
            WHERE quantity > 0
        """
        results = db.execute_query(query)
        if results:
            row = dict_from_row(results[0])
            return {
                'purchase_value': row['purchase_value'] or 0,
                'selling_value': row['selling_value'] or 0,
                'potential_profit': (row['selling_value'] or 0) - (row['purchase_value'] or 0)
            }
        return {'purchase_value': 0, 'selling_value': 0, 'potential_profit': 0}
    
    @staticmethod
    def search_items(search_term):
        """Search items by name or code"""
        query = """
            SELECT 
                i.item_id, i.name, i.code, i.unit, i.category,
                COALESCE(SUM(inv.quantity), 0) as stock_qty
            FROM items i
            LEFT JOIN inventory inv ON i.item_id = inv.item_id
            WHERE i.name LIKE ? OR i.code LIKE ? OR i.category LIKE ?
            GROUP BY i.item_id
            ORDER BY i.name
        """
        search_pattern = f"%{search_term}%"
        results = db.execute_query(query, (search_pattern, search_pattern, search_pattern))
        return dicts_from_rows(results)
