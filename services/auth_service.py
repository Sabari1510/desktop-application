"""
Authentication Service
"""
import bcrypt
from database.db_manager import db, dict_from_row


class AuthService:
    """Handle user authentication and authorization"""
    
    @staticmethod
    def hash_password(password):
        """Hash a password using bcrypt"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    @staticmethod
    def verify_password(password, password_hash):
        """Verify a password against its hash"""
        try:
            return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
        except:
            return False
    
    @staticmethod
    def authenticate(username, password):
        """Authenticate a user"""
        query = "SELECT * FROM users WHERE username = ?"
        results = db.execute_query(query, (username,))
        
        if not results:
            return None, "Invalid username or password"
        
        user = dict_from_row(results[0])
        
        if not AuthService.verify_password(password, user['password_hash']):
            return None, "Invalid username or password"
        
        # Remove password hash from returned user object
        del user['password_hash']
        
        return user, None
    
    @staticmethod
    def create_user(username, password, role, full_name):
        """Create a new user"""
        # Check if username already exists
        existing = db.execute_query("SELECT user_id FROM users WHERE username = ?", (username,))
        if existing:
            return None, "Username already exists"
        
        # Validate role
        if role not in ['admin', 'user']:
            return None, "Invalid role"
        
        # Hash password and insert user
        password_hash = AuthService.hash_password(password)
        
        try:
            user_id = db.execute_update(
                "INSERT INTO users (username, password_hash, role, full_name) VALUES (?, ?, ?, ?)",
                (username, password_hash, role, full_name)
            )
            
            return {
                'user_id': user_id,
                'username': username,
                'role': role,
                'full_name': full_name
            }, None
        except Exception as e:
            return None, str(e)
    
    @staticmethod
    def get_user_by_id(user_id):
        """Get user by ID"""
        query = "SELECT user_id, username, role, full_name FROM users WHERE user_id = ?"
        results = db.execute_query(query, (user_id,))
        
        if not results:
            return None
        
        return dict_from_row(results[0])
    
    @staticmethod
    def get_all_users():
        """Get all users"""
        query = "SELECT user_id, username, role, full_name, created_at FROM users ORDER BY username"
        results = db.execute_query(query)
        return [dict_from_row(row) for row in results]
    
    @staticmethod
    def update_password(user_id, new_password):
        """Update user password"""
        password_hash = AuthService.hash_password(new_password)
        
        try:
            db.execute_update(
                "UPDATE users SET password_hash = ? WHERE user_id = ?",
                (password_hash, user_id)
            )
            return True, None
        except Exception as e:
            return False, str(e)
    
    @staticmethod
    def delete_user(user_id):
        """Delete a user"""
        try:
            db.execute_update("DELETE FROM users WHERE user_id = ?", (user_id,))
            return True, None
        except Exception as e:
            return False, str(e)


# Session management
class Session:
    """Simple session management"""
    
    def __init__(self):
        self.current_user = None
    
    def login(self, user):
        """Set current user"""
        self.current_user = user
    
    def logout(self):
        """Clear current user"""
        self.current_user = None
    
    def is_authenticated(self):
        """Check if user is authenticated"""
        return self.current_user is not None
    
    def is_admin(self):
        """Check if current user is admin"""
        return self.current_user and self.current_user.get('role') == 'admin'
    
    def get_user_id(self):
        """Get current user ID"""
        return self.current_user.get('user_id') if self.current_user else None
    
    def get_username(self):
        """Get current username"""
        return self.current_user.get('username') if self.current_user else None
    
    def get_full_name(self):
        """Get current user's full name"""
        return self.current_user.get('full_name') if self.current_user else None


# Global session instance
session = Session()
