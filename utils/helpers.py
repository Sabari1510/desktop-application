"""
Helper Utility Functions
"""
from datetime import datetime, timedelta
from config.settings import DATE_FORMAT, DISPLAY_DATE_FORMAT, EXPIRY_WARNING_DAYS


def format_currency(amount):
    """Format amount as Indian currency"""
    if amount is None:
        return "₹0.00"
    return f"₹{amount:,.2f}"


def format_date(date_obj, display=True):
    """Format date object to string"""
    if date_obj is None:
        return ""
    
    if isinstance(date_obj, str):
        try:
            date_obj = datetime.strptime(date_obj, DATE_FORMAT)
        except:
            return date_obj
    
    format_str = DISPLAY_DATE_FORMAT if display else DATE_FORMAT
    return date_obj.strftime(format_str)


def parse_date(date_str):
    """Parse date string to datetime object"""
    if not date_str:
        return None
    
    try:
        return datetime.strptime(date_str, DISPLAY_DATE_FORMAT)
    except:
        try:
            return datetime.strptime(date_str, DATE_FORMAT)
        except:
            return None


def is_expiring_soon(expiry_date):
    """Check if item is expiring soon"""
    if not expiry_date:
        return False
    
    if isinstance(expiry_date, str):
        expiry_date = parse_date(expiry_date)
    
    if expiry_date is None:
        return False
    
    days_until_expiry = (expiry_date - datetime.now()).days
    return 0 <= days_until_expiry <= EXPIRY_WARNING_DAYS


def is_expired(expiry_date):
    """Check if item is expired"""
    if not expiry_date:
        return False
    
    if isinstance(expiry_date, str):
        expiry_date = parse_date(expiry_date)
    
    if expiry_date is None:
        return False
    
    return expiry_date < datetime.now()


def calculate_percentage(part, whole):
    """Calculate percentage"""
    if whole == 0:
        return 0
    return (part / whole) * 100


def truncate_text(text, length=50):
    """Truncate text to specified length"""
    if not text:
        return ""
    if len(text) <= length:
        return text
    return text[:length-3] + "..."


def generate_invoice_number(prefix, last_number):
    """Generate next invoice number"""
    next_number = (last_number or 0) + 1
    return f"{prefix}{next_number:06d}"
