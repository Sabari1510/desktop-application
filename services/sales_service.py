"""
Sales Service - Business Logic for Sales Management
"""
from database.db_manager import db, dict_from_row, dicts_from_rows
from datetime import datetime
from config.settings import INVOICE_PREFIX


class SalesService:
    """Handle sales operations"""
    
    @staticmethod
    def generate_invoice_number():
        """Generate next invoice number"""
        query = "SELECT invoice_no FROM sales ORDER BY sale_id DESC LIMIT 1"
        results = db.execute_query(query)
        
        if not results:
            return f"{INVOICE_PREFIX}000001"
        
        last_invoice = results[0][0]
        # Extract number from invoice
        try:
            last_num = int(last_invoice.replace(INVOICE_PREFIX, ''))
            next_num = last_num + 1
            return f"{INVOICE_PREFIX}{next_num:06d}"
        except:
            return f"{INVOICE_PREFIX}000001"
    
    @staticmethod
    def create_sale(dealer_id, sale_date, items, tax_rate, discount, user_id, notes=""):
        """
        Create a new sale
        items: list of dicts with keys: inventory_id, quantity, rate
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Calculate totals
            subtotal = sum(item['quantity'] * item['rate'] for item in items)
            tax_amount = (subtotal * tax_rate) / 100
            total_amount = subtotal + tax_amount - discount
            
            # Generate invoice number
            invoice_no = SalesService.generate_invoice_number()
            
            # Insert sale header
            cursor.execute(
                """INSERT INTO sales 
                   (invoice_no, dealer_id, sale_date, subtotal, tax_amount, discount, total_amount, notes, created_by) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (invoice_no, dealer_id, sale_date, subtotal, tax_amount, discount, total_amount, notes, user_id)
            )
            sale_id = cursor.lastrowid
            
            # Insert sale items and update inventory
            for item in items:
                # Check available stock
                cursor.execute(
                    "SELECT quantity FROM inventory WHERE inventory_id = ?",
                    (item['inventory_id'],)
                )
                stock = cursor.fetchone()
                
                if not stock or stock[0] < item['quantity']:
                    raise Exception(f"Insufficient stock for inventory ID {item['inventory_id']}")
                
                # Insert sale item
                cursor.execute(
                    """INSERT INTO sale_items 
                       (sale_id, inventory_id, quantity, rate, amount) 
                       VALUES (?, ?, ?, ?, ?)""",
                    (sale_id, item['inventory_id'], item['quantity'], 
                     item['rate'], item['quantity'] * item['rate'])
                )
                
                # Deduct from inventory
                cursor.execute(
                    "UPDATE inventory SET quantity = quantity - ? WHERE inventory_id = ?",
                    (item['quantity'], item['inventory_id'])
                )
            
            conn.commit()
            return {'sale_id': sale_id, 'invoice_no': invoice_no}, None
            
        except Exception as e:
            conn.rollback()
            return None, str(e)
        finally:
            conn.close()
    
    @staticmethod
    def get_all_sales():
        """Get all sales"""
        query = """
            SELECT 
                s.*,
                d.name as dealer_name,
                u.full_name as created_by_name
            FROM sales s
            JOIN dealers d ON s.dealer_id = d.dealer_id
            JOIN users u ON s.created_by = u.user_id
            ORDER BY s.sale_date DESC, s.sale_id DESC
        """
        results = db.execute_query(query)
        return dicts_from_rows(results)
    
    @staticmethod
    def get_sale_by_id(sale_id):
        """Get sale details"""
        query = """
            SELECT 
                s.*,
                d.name as dealer_name,
                d.address as dealer_address,
                d.gstin as dealer_gstin,
                d.phone as dealer_phone
            FROM sales s
            JOIN dealers d ON s.dealer_id = d.dealer_id
            WHERE s.sale_id = ?
        """
        results = db.execute_query(query, (sale_id,))
        return dict_from_row(results[0]) if results else None
    
    @staticmethod
    def get_sale_items(sale_id):
        """Get items in a sale"""
        query = """
            SELECT 
                si.*,
                i.name as item_name,
                i.code as item_code,
                i.unit as item_unit,
                inv.batch_no
            FROM sale_items si
            JOIN inventory inv ON si.inventory_id = inv.inventory_id
            JOIN items i ON inv.item_id = i.item_id
            WHERE si.sale_id = ?
        """
        results = db.execute_query(query, (sale_id,))
        return dicts_from_rows(results)
    
    @staticmethod
    def get_recent_sales(limit=10):
        """Get recent sales"""
        query = """
            SELECT 
                s.*,
                d.name as dealer_name
            FROM sales s
            JOIN dealers d ON s.dealer_id = d.dealer_id
            ORDER BY s.sale_date DESC, s.sale_id DESC
            LIMIT ?
        """
        results = db.execute_query(query, (limit,))
        return dicts_from_rows(results)
    
    @staticmethod
    def get_sales_by_date_range(start_date, end_date):
        """Get sales within date range"""
        query = """
            SELECT 
                s.*,
                d.name as dealer_name
            FROM sales s
            JOIN dealers d ON s.dealer_id = d.dealer_id
            WHERE s.sale_date BETWEEN ? AND ?
            ORDER BY s.sale_date DESC
        """
        results = db.execute_query(query, (start_date, end_date))
        return dicts_from_rows(results)
    
    @staticmethod
    def get_sales_summary():
        """Get sales summary statistics"""
        query = """
            SELECT 
                COUNT(*) as total_sales,
                SUM(total_amount) as total_revenue,
                AVG(total_amount) as avg_sale_value,
                SUM(tax_amount) as total_tax
            FROM sales
        """
        results = db.execute_query(query)
        return dict_from_row(results[0]) if results else {}
    
    @staticmethod
    def get_top_selling_items(limit=10):
        """Get top selling items"""
        query = """
            SELECT 
                i.name, i.code,
                SUM(si.quantity) as total_quantity,
                SUM(si.amount) as total_revenue,
                COUNT(DISTINCT si.sale_id) as sale_count
            FROM sale_items si
            JOIN inventory inv ON si.inventory_id = inv.inventory_id
            JOIN items i ON inv.item_id = i.item_id
            GROUP BY i.item_id
            ORDER BY total_quantity DESC
            LIMIT ?
        """
        results = db.execute_query(query, (limit,))
        return dicts_from_rows(results)
    @staticmethod
    def delete_sale(sale_id):
        """
        Delete a sale and revert inventory changes
        """
        conn = db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Get all items in this sale to revert inventory
            cursor.execute(
                "SELECT inventory_id, quantity FROM sale_items WHERE sale_id = ?",
                (sale_id,)
            )
            items = cursor.fetchall()
            
            # Revert inventory for each item (add back to stock)
            for inventory_id, quantity in items:
                cursor.execute(
                    "UPDATE inventory SET quantity = quantity + ? WHERE inventory_id = ?",
                    (quantity, inventory_id)
                )
            
            # Delete the sale (cascades to sale_items)
            cursor.execute("DELETE FROM sales WHERE sale_id = ?", (sale_id,))
            
            conn.commit()
            return True, None
            
        except Exception as e:
            conn.rollback()
            return False, str(e)
        finally:
            conn.close()
