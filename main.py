"""
Main Application Entry Point
Inventory Management System for Chemical Dye Trading
"""
import sys
import os
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import Qt

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.models import initialize_database
from database.seed_data import seed_all
from ui.login_window import LoginWindow
from ui.modern_main_window import ModernMainWindow as MainWindow
from services.auth_service import session


class InventoryApp:
    """Main application class"""
    
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("Inventory Management System")
        self.app.setOrganizationName("Chemical Dye Trading Co.")
        
        # Set application style
        self.load_stylesheet()
        
        # Initialize database
        self.init_database()
        
        self.main_window = None
        self.login_window = None
    
    def load_stylesheet(self):
        """Load application stylesheet"""
        try:
            stylesheet_path = os.path.join(
                os.path.dirname(__file__), 
                'resources', 'styles', 'main.qss'
            )
            
            if os.path.exists(stylesheet_path):
                with open(stylesheet_path, 'r') as f:
                    self.app.setStyleSheet(f.read())
            else:
                print("Warning: Stylesheet not found")
        except Exception as e:
            print(f"Error loading stylesheet: {e}")
    
    def init_database(self):
        """Initialize database and seed data if needed"""
        try:
            print("Initializing database...")
            initialize_database()
            
            # Check if database is empty and seed it
            from database.db_manager import db
            users = db.execute_query("SELECT COUNT(*) FROM users")
            
            if users[0][0] == 0:
                print("Database is empty. Seeding with sample data...")
                seed_all()
            else:
                print("Database already contains data.")
                
        except Exception as e:
            QMessageBox.critical(
                None, 
                "Database Error", 
                f"Failed to initialize database:\n{e}\n\nThe application will now exit."
            )
            sys.exit(1)
    
    def show_login(self):
        """Show login window"""
        self.login_window = LoginWindow()
        self.login_window.login_successful.connect(self.on_login_success)
        
        if self.login_window.exec():
            return True
        else:
            return False
    
    def on_login_success(self, user):
        """Handle successful login"""
        print(f"Login successful: {user['username']}")
        self.show_main_window()
    
    def show_main_window(self):
        """Show main application window"""
        self.main_window = MainWindow()
        self.main_window.show()
        
        # Handle main window close
        self.main_window.destroyed.connect(self.on_main_window_closed)
    
    def on_main_window_closed(self):
        """Handle main window close"""
        if not session.is_authenticated():
            # User logged out, show login again
            if not self.show_login():
                self.app.quit()
    
    def run(self):
        """Run the application"""
        # Show login window
        if self.show_login():
            # Start event loop
            return self.app.exec()
        else:
            return 0


def main():
    """Application entry point"""
    # Enable high DPI scaling
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    # Create and run application
    app = InventoryApp()
    sys.exit(app.run())


if __name__ == "__main__":
    main()
