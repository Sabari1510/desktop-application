"""
Supplier Service - Business Logic for Supplier Management
"""
from database.db_manager import db, dict_from_row, dicts_from_rows


class SupplierService:
    """Handle supplier operations"""
    
    @staticmethod
    def get_all_suppliers():
        """Get all suppliers"""
        query = """
            SELECT 
                s.*,
                COUNT(DISTINCT p.purchase_id) as purchase_count,
                COALESCE(SUM(p.total_amount), 0) as total_purchases
            FROM suppliers s
            LEFT JOIN purchases p ON s.supplier_id = p.supplier_id
            GROUP BY s.supplier_id
            ORDER BY s.name
        """
        results = db.execute_query(query)
        return dicts_from_rows(results)
    
    @staticmethod
    def get_supplier_by_id(supplier_id):
        """Get supplier details"""
        query = "SELECT * FROM suppliers WHERE supplier_id = ?"
        results = db.execute_query(query, (supplier_id,))
        return dict_from_row(results[0]) if results else None
    
    @staticmethod
    def create_supplier(name, contact_person, phone, email, address, gstin):
        """Create a new supplier"""
        try:
            supplier_id = db.execute_update(
                """INSERT INTO suppliers (name, contact_person, phone, email, address, gstin) 
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (name, contact_person, phone, email, address, gstin)
            )
            return supplier_id, None
        except Exception as e:
            return None, str(e)
    
    @staticmethod
    def update_supplier(supplier_id, name, contact_person, phone, email, address, gstin):
        """Update a supplier"""
        try:
            db.execute_update(
                """UPDATE suppliers 
                   SET name = ?, contact_person = ?, phone = ?, email = ?, address = ?, gstin = ?
                   WHERE supplier_id = ?""",
                (name, contact_person, phone, email, address, gstin, supplier_id)
            )
            return True, None
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def delete_supplier(supplier_id):
        """Delete a supplier (only if no purchases)"""
        # Check if supplier has purchases
        purchases = db.execute_query(
            "SELECT COUNT(*) as count FROM purchases WHERE supplier_id = ?",
            (supplier_id,)
        )
        
        if purchases[0][0] > 0:
            return False, f"Cannot delete supplier: There are {purchases[0][0]} purchases recorded for this supplier. Delete those purchases first if you want to remove the supplier."
        
        try:
            db.execute_update("DELETE FROM suppliers WHERE supplier_id = ?", (supplier_id,))
            return True, None
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def get_supplier_purchases(supplier_id):
        """Get all purchases from a supplier"""
        query = """
            SELECT * FROM purchases 
            WHERE supplier_id = ?
            ORDER BY purchase_date DESC
        """
        results = db.execute_query(query, (supplier_id,))
        return dicts_from_rows(results)
    
    @staticmethod
    def search_suppliers(search_term):
        """Search suppliers by name"""
        query = """
            SELECT * FROM suppliers 
            WHERE name LIKE ? OR contact_person LIKE ?
            ORDER BY name
        """
        search_pattern = f"%{search_term}%"
        results = db.execute_query(query, (search_pattern, search_pattern))
        return dicts_from_rows(results)
