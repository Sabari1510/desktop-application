"""
Dealer Service - Business Logic for Dealer/Customer Management
"""
from database.db_manager import db, dict_from_row, dicts_from_rows


class DealerService:
    """Handle dealer operations"""
    
    @staticmethod
    def get_all_dealers():
        """Get all dealers"""
        query = """
            SELECT 
                d.*,
                COUNT(DISTINCT s.sale_id) as sale_count,
                COALESCE(SUM(s.total_amount), 0) as total_sales
            FROM dealers d
            LEFT JOIN sales s ON d.dealer_id = s.dealer_id
            GROUP BY d.dealer_id
            ORDER BY d.name
        """
        results = db.execute_query(query)
        return dicts_from_rows(results)
    
    @staticmethod
    def get_dealer_by_id(dealer_id):
        """Get dealer details"""
        query = "SELECT * FROM dealers WHERE dealer_id = ?"
        results = db.execute_query(query, (dealer_id,))
        return dict_from_row(results[0]) if results else None
    
    @staticmethod
    def create_dealer(name, contact_person, phone, email, address, gstin, credit_limit=0):
        """Create a new dealer"""
        try:
            dealer_id = db.execute_update(
                """INSERT INTO dealers 
                   (name, contact_person, phone, email, address, gstin, credit_limit, outstanding_balance) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, 0)""",
                (name, contact_person, phone, email, address, gstin, credit_limit)
            )
            return dealer_id, None
        except Exception as e:
            return None, str(e)
    
    @staticmethod
    def update_dealer(dealer_id, name, contact_person, phone, email, address, gstin, credit_limit):
        """Update a dealer"""
        try:
            db.execute_update(
                """UPDATE dealers 
                   SET name = ?, contact_person = ?, phone = ?, email = ?, 
                       address = ?, gstin = ?, credit_limit = ?
                   WHERE dealer_id = ?""",
                (name, contact_person, phone, email, address, gstin, credit_limit, dealer_id)
            )
            return True, None
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def delete_dealer(dealer_id):
        """Delete a dealer (only if no sales)"""
        # Check if dealer has sales
        sales = db.execute_query(
            "SELECT COUNT(*) as count FROM sales WHERE dealer_id = ?",
            (dealer_id,)
        )
        
        if sales[0][0] > 0:
            return False, "Cannot delete dealer with existing sales"
        
        try:
            db.execute_update("DELETE FROM dealers WHERE dealer_id = ?", (dealer_id,))
            return True, None
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def get_dealer_sales(dealer_id):
        """Get all sales to a dealer"""
        query = """
            SELECT * FROM sales 
            WHERE dealer_id = ?
            ORDER BY sale_date DESC
        """
        results = db.execute_query(query, (dealer_id,))
        return dicts_from_rows(results)
    
    @staticmethod
    def update_outstanding_balance(dealer_id, amount):
        """Update dealer's outstanding balance"""
        try:
            db.execute_update(
                "UPDATE dealers SET outstanding_balance = outstanding_balance + ? WHERE dealer_id = ?",
                (amount, dealer_id)
            )
            return True, None
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def search_dealers(search_term):
        """Search dealers by name"""
        query = """
            SELECT * FROM dealers 
            WHERE name LIKE ? OR contact_person LIKE ?
            ORDER BY name
        """
        search_pattern = f"%{search_term}%"
        results = db.execute_query(query, (search_pattern, search_pattern))
        return dicts_from_rows(results)
