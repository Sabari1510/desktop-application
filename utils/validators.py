"""
Input Validation Utilities
"""
import re
from datetime import datetime


def validate_email(email):
    """Validate email format"""
    if not email:
        return True  # Email is optional
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_phone(phone):
    """Validate phone number (Indian format)"""
    if not phone:
        return True  # Phone is optional
    pattern = r'^[6-9]\d{9}$'
    return re.match(pattern, phone.replace(' ', '').replace('-', '')) is not None


def validate_gstin(gstin):
    """Validate GSTIN format"""
    if not gstin:
        return True  # GSTIN is optional
    pattern = r'^\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z\d]{1}[Z]{1}[A-Z\d]{1}$'
    return re.match(pattern, gstin.upper()) is not None


def validate_positive_number(value):
    """Validate positive number"""
    try:
        num = float(value)
        return num > 0
    except (ValueError, TypeError):
        return False


def validate_non_negative_number(value):
    """Validate non-negative number"""
    try:
        num = float(value)
        return num >= 0
    except (ValueError, TypeError):
        return False


def validate_date(date_str, format='%Y-%m-%d'):
    """Validate date format"""
    try:
        datetime.strptime(date_str, format)
        return True
    except (ValueError, TypeError):
        return False


def validate_required(value):
    """Check if value is not empty"""
    if value is None:
        return False
    if isinstance(value, str):
        return len(value.strip()) > 0
    return True


def sanitize_input(text):
    """Sanitize text input"""
    if not text:
        return ""
    return text.strip()


class ValidationError(Exception):
    """Custom validation error"""
    pass
