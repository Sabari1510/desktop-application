"""
Purchase Service - Business Logic for Purchase Management
"""
from database.db_manager import db, dict_from_row, dicts_from_rows
from datetime import datetime


class PurchaseService:
    """Handle purchase operations"""
    
    @staticmethod
    def create_purchase(supplier_id, purchase_date, items, user_id, notes=""):
        """
        Create a new purchase with items
        items: list of dicts with keys: item_id, batch_no, quantity, rate, expiry_date
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Calculate total
            total_amount = sum(item['quantity'] * item['rate'] for item in items)
            
            # Insert purchase header
            cursor.execute(
                """INSERT INTO purchases (supplier_id, purchase_date, total_amount, notes, created_by) 
                   VALUES (?, ?, ?, ?, ?)""",
                (supplier_id, purchase_date, total_amount, notes, user_id)
            )
            purchase_id = cursor.lastrowid
            
            # Insert purchase items and update inventory
            for item in items:
                # Insert purchase item
                cursor.execute(
                    """INSERT INTO purchase_items 
                       (purchase_id, item_id, batch_no, quantity, rate, amount, expiry_date) 
                       VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (purchase_id, item['item_id'], item['batch_no'], 
                     item['quantity'], item['rate'], 
                     item['quantity'] * item['rate'],
                     item.get('expiry_date'))
                )
                
                # Check if batch exists in inventory
                cursor.execute(
                    "SELECT inventory_id FROM inventory WHERE item_id = ? AND batch_no = ?",
                    (item['item_id'], item['batch_no'])
                )
                existing = cursor.fetchone()
                
                if existing:
                    # Update existing batch
                    cursor.execute(
                        """UPDATE inventory 
                           SET quantity = quantity + ?,
                               purchase_rate = ?,
                               selling_rate = ?
                           WHERE inventory_id = ?""",
                        (item['quantity'], item['rate'], 
                         item.get('selling_rate', item['rate'] * 1.3),
                         existing[0])
                    )
                else:
                    # Create new batch
                    cursor.execute(
                        """INSERT INTO inventory 
                           (item_id, batch_no, quantity, purchase_rate, selling_rate, expiry_date) 
                           VALUES (?, ?, ?, ?, ?, ?)""",
                        (item['item_id'], item['batch_no'], item['quantity'], 
                         item['rate'], item.get('selling_rate', item['rate'] * 1.3),
                         item.get('expiry_date'))
                    )
            
            conn.commit()
            return purchase_id, None
            
        except Exception as e:
            conn.rollback()
            return None, str(e)
        finally:
            conn.close()
    
    @staticmethod
    def get_all_purchases():
        """Get all purchases"""
        query = """
            SELECT 
                p.*,
                s.name as supplier_name,
                u.full_name as created_by_name
            FROM purchases p
            JOIN suppliers s ON p.supplier_id = s.supplier_id
            JOIN users u ON p.created_by = u.user_id
            ORDER BY p.purchase_date DESC, p.purchase_id DESC
        """
        results = db.execute_query(query)
        return dicts_from_rows(results)
    
    @staticmethod
    def get_purchase_by_id(purchase_id):
        """Get purchase details"""
        query = """
            SELECT 
                p.*,
                s.name as supplier_name,
                s.address as supplier_address,
                s.gstin as supplier_gstin
            FROM purchases p
            JOIN suppliers s ON p.supplier_id = s.supplier_id
            WHERE p.purchase_id = ?
        """
        results = db.execute_query(query, (purchase_id,))
        return dict_from_row(results[0]) if results else None
    
    @staticmethod
    def get_purchase_items(purchase_id):
        """Get items in a purchase"""
        query = """
            SELECT 
                pi.*,
                i.name as item_name,
                i.code as item_code,
                i.unit as item_unit
            FROM purchase_items pi
            JOIN items i ON pi.item_id = i.item_id
            WHERE pi.purchase_id = ?
        """
        results = db.execute_query(query, (purchase_id,))
        return dicts_from_rows(results)
    
    @staticmethod
    def get_recent_purchases(limit=10):
        """Get recent purchases"""
        query = """
            SELECT 
                p.*,
                s.name as supplier_name
            FROM purchases p
            JOIN suppliers s ON p.supplier_id = s.supplier_id
            ORDER BY p.purchase_date DESC, p.purchase_id DESC
            LIMIT ?
        """
        results = db.execute_query(query, (limit,))
        return dicts_from_rows(results)
    
    @staticmethod
    def get_purchases_by_date_range(start_date, end_date):
        """Get purchases within date range"""
        query = """
            SELECT 
                p.*,
                s.name as supplier_name
            FROM purchases p
            JOIN suppliers s ON p.supplier_id = s.supplier_id
            WHERE p.purchase_date BETWEEN ? AND ?
            ORDER BY p.purchase_date DESC
        """
        results = db.execute_query(query, (start_date, end_date))
        return dicts_from_rows(results)
    @staticmethod
    def delete_purchase(purchase_id):
        """
        Delete a purchase and revert inventory changes
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Get all items in this purchase to revert inventory
            cursor.execute(
                "SELECT item_id, batch_no, quantity FROM purchase_items WHERE purchase_id = ?",
                (purchase_id,)
            )
            items = cursor.fetchall()
            
            # Revert inventory for each item
            for item_id, batch_no, quantity in items:
                # Check if we can revert (prevent negative stock)
                cursor.execute(
                    "SELECT quantity FROM inventory WHERE item_id = ? AND batch_no = ?",
                    (item_id, batch_no)
                )
                current_qty = cursor.fetchone()
                
                if current_qty and current_qty[0] < quantity:
                    return False, f"Cannot delete purchase: Item {item_id} Batch {batch_no} has already been partially used or sold."
                
                # Update inventory
                cursor.execute(
                    "UPDATE inventory SET quantity = quantity - ? WHERE item_id = ? AND batch_no = ?",
                    (quantity, item_id, batch_no)
                )
            
            # Delete the purchase (cascades to purchase_items)
            cursor.execute("DELETE FROM purchases WHERE purchase_id = ?", (purchase_id,))
            
            conn.commit()
            return True, None
            
        except Exception as e:
            conn.rollback()
            return False, str(e)
        finally:
            conn.close()
