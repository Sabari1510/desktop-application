"""
Icon Helper - Provides simple Unicode symbols for UI
"""

class Icons:
    """Standard UI icons using Minimal Unicode symbols"""
    
    # Navigation Icons (Segoe Fluent Icons / MDL2 Assets)
    DASHBOARD = "\ue80f"     # Home
    INVENTORY = "\ue8ec"     # AllApps/Grid
    SUPPLIERS = "\ue716"     # People
    DEALERS = "\ue779"       # Contact
    PURCHASES = "\ue8d4"     # Shop
    SALES = "\ue8a5"         # Chart
    ANALYTICS = "\ue9d2"     # PieSingle
    LOGOUT = "\ue7e8"        # Power
    
    # Action Icons (Minimal versions to avoid colorful emojis)
    ADD = "+"
    EDIT = "✎"
    DELETE = "✕"        # Minimal X for delete
    VIEW = "○"          # Minimal circle for view
    SEARCH = "⌕"        # Minimal teleprinter symbol (looks like magnifying glass)
    REFRESH = "↻"
    SAVE = "💾"
    CANCEL = "✕"
    FILTER = "Y"
    SETTINGS = "⚙"
    
    # Stats Icons (Keeping these as symbols for consistency)
    ITEMS = "❑"
    WARNING = "!"
    MONEY = "$"
    CLOCK = "○"
    TRENDING_UP = "↑"
    TRENDING_DOWN = "↓"
    CHART = "📊"
    
    # Branding
    APP_LOGO = "\ue81e"      # Package/Inventory Icon
    USER = "👤"
    USERS = "👥"

    @staticmethod
    def get_styled_icon(icon, size=16, color="#000000"):
        """Get a styled icon label"""
        from PySide6.QtWidgets import QLabel
        from PySide6.QtGui import QFont
        
        label = QLabel(icon)
        label.setFont(QFont("Segoe UI Symbol", size))
        label.setStyleSheet(f"color: {color}; border: none; background: transparent;")
        return label
