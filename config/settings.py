"""
Application Configuration Settings
"""
import os

# Application Info
APP_NAME = "Inventory Management System"
APP_VERSION = "1.0.0"
COMPANY_NAME = "Chemical Dye Trading Co."

# Database Configuration
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATABASE_PATH = os.path.join(BASE_DIR, 'inventory.db')

# UI Configuration
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900
THEME = "light"  # "light" or "dark"

# Business Rules
LOW_STOCK_THRESHOLD = 10  # Alert when stock falls below this
EXPIRY_WARNING_DAYS = 30  # Alert when expiry is within this many days
DEFAULT_TAX_RATE = 18  # Default GST rate in percentage

# Invoice Configuration
INVOICE_PREFIX = "INV"  # Invoice number prefix
INVOICE_START_NUMBER = 1000  # Starting invoice number

# Date Format
DATE_FORMAT = "%Y-%m-%d"
DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"
DISPLAY_DATE_FORMAT = "%d-%m-%Y"
