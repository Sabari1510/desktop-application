"""
Modern Design System - Color Palette, Typography, and Spacing
Inspired by Linear, Notion, and Stripe dashboards
"""

class Colors:
    """Modern color palette optimized for PyQt6/PySide6"""
    
    # ===== LIGHT MODE =====
    # Backgrounds
    BG_PRIMARY = "#F8FAFC"          # Main background
    BG_SECONDARY = "#FFFFFF"        # Cards, panels
    BG_TERTIARY = "#F1F5F9"         # Hover states
    
    # Dark backgrounds
    BG_DARK_PRIMARY = "#0F172A"     # Dark mode main
    BG_DARK_SECONDARY = "#1E293B"   # Dark mode elevated
    BG_DARK_TERTIARY = "#334155"    # Dark mode hover
    
    # Brand colors
    PRIMARY = "#3B82F6"             # Primary blue
    PRIMARY_HOVER = "#2563EB"       # Primary hover
    PRIMARY_PRESSED = "#1D4ED8"     # Primary pressed
    PRIMARY_LIGHT = "#EFF6FF"       # Primary background
    
    SECONDARY = "#8B5CF6"           # Purple accent
    SECONDARY_HOVER = "#7C3AED"
    SECONDARY_LIGHT = "#F5F3FF"
    
    # Status colors
    SUCCESS = "#10B981"             # Green
    SUCCESS_HOVER = "#059669"
    SUCCESS_BG = "#D1FAE5"
    SUCCESS_TEXT = "#065F46"
    
    WARNING = "#F59E0B"             # Orange
    WARNING_HOVER = "#D97706"
    WARNING_BG = "#FEF3C7"
    WARNING_TEXT = "#92400E"
    
    DANGER = "#EF4444"              # Red
    DANGER_HOVER = "#DC2626"
    DANGER_BG = "#FEE2E2"
    DANGER_TEXT = "#991B1B"
    
    INFO = "#06B6D4"                # Cyan
    INFO_HOVER = "#0891B2"
    INFO_BG = "#CFFAFE"
    INFO_TEXT = "#164E63"
    
    # Text colors
    TEXT_PRIMARY = "#0F172A"        # Main text
    TEXT_SECONDARY = "#64748B"      # Secondary text
    TEXT_MUTED = "#94A3B8"          # Disabled/placeholder
    TEXT_INVERSE = "#FFFFFF"        # Text on dark backgrounds
    
    # Border colors
    BORDER = "#E2E8F0"              # Default borders
    BORDER_LIGHT = "#F1F5F9"        # Light borders
    BORDER_DARK = "#CBD5E1"         # Dark borders
    BORDER_FOCUS = "#3B82F6"        # Focus state
    
    # Sidebar (dark)
    SIDEBAR_BG = "#1E293B"
    SIDEBAR_ITEM = "#94A3B8"
    SIDEBAR_ITEM_HOVER = "#F1F5F9"
    SIDEBAR_ITEM_ACTIVE = "#FFFFFF"
    SIDEBAR_BORDER = "#334155"


class Typography:
    """Typography system with font families, sizes, and weights"""
    
    # Font families
    FONT_FAMILY = "Segoe UI"        # Windows default
    FONT_FAMILY_MAC = "SF Pro Display"
    FONT_FAMILY_LINUX = "Ubuntu"
    FONT_MONO = "Consolas"          # For numbers, codes
    
    # Font sizes (in pixels)
    SIZE_HERO = 32
    SIZE_H1 = 24
    SIZE_H2 = 18
    SIZE_H3 = 16
    SIZE_BODY = 14
    SIZE_SMALL = 12
    SIZE_TINY = 10
    
    # Font weights
    WEIGHT_LIGHT = 300
    WEIGHT_REGULAR = 400
    WEIGHT_MEDIUM = 500
    WEIGHT_SEMIBOLD = 600
    WEIGHT_BOLD = 700
    
    # Line heights
    LINE_HEIGHT_TIGHT = 1.2
    LINE_HEIGHT_NORMAL = 1.5
    LINE_HEIGHT_RELAXED = 1.75


class Spacing:
    """Spacing scale based on 4px grid"""
    
    XS = 4      # 4px
    SM = 8      # 8px
    MD = 12     # 12px
    LG = 16     # 16px
    XL = 24     # 24px
    XXL = 32    # 32px
    XXXL = 48   # 48px
    HUGE = 64   # 64px
    MASSIVE = 96    # 96px


class BorderRadius:
    """Border radius values for different components"""
    
    SM = 6      # Small elements
    MD = 8      # Buttons, inputs
    LG = 12     # Cards
    XL = 16     # Large cards
    XXL = 24    # Hero sections
    FULL = 9999 # Fully rounded (pills)


class Shadows:
    """Shadow definitions for depth and elevation"""
    
    # Light shadows
    SM = "0 1px 2px rgba(0, 0, 0, 0.05)"
    MD = "0 4px 6px rgba(0, 0, 0, 0.07), 0 2px 4px rgba(0, 0, 0, 0.06)"
    LG = "0 10px 15px rgba(0, 0, 0, 0.1), 0 4px 6px rgba(0, 0, 0, 0.05)"
    XL = "0 20px 25px rgba(0, 0, 0, 0.15), 0 10px 10px rgba(0, 0, 0, 0.04)"
    
    # Colored shadows (for hover states)
    PRIMARY = "0 4px 12px rgba(59, 130, 246, 0.3)"
    SUCCESS = "0 4px 12px rgba(16, 185, 129, 0.3)"
    DANGER = "0 4px 12px rgba(239, 68, 68, 0.3)"


class Animations:
    """Animation timing and easing curves"""
    
    # Durations (in milliseconds)
    FAST = 150
    NORMAL = 250
    SLOW = 350
    
    # Easing curves (for QPropertyAnimation)
    EASE_IN_OUT = "cubic-bezier(0.4, 0, 0.2, 1)"
    EASE_OUT = "cubic-bezier(0, 0, 0.2, 1)"
    EASE_IN = "cubic-bezier(0.4, 0, 1, 1)"
    SPRING = "cubic-bezier(0.34, 1.56, 0.64, 1)"


class ZIndex:
    """Z-index layering system"""
    
    BASE = 0
    DROPDOWN = 1000
    STICKY = 1100
    MODAL_BACKDROP = 1200
    MODAL = 1300
    POPOVER = 1400
    TOOLTIP = 1500
    NOTIFICATION = 1600


# Helper functions for generating QSS
def rgba(hex_color, alpha):
    """Convert hex color to rgba string for QSS"""
    hex_color = hex_color.lstrip('#')
    r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    return f"rgba({r}, {g}, {b}, {alpha})"


def get_font_style(size, weight=Typography.WEIGHT_REGULAR):
    """Generate font style string for QSS"""
    return f"font-size: {size}px; font-weight: {weight};"


def get_spacing(top=0, right=0, bottom=0, left=0):
    """Generate spacing string for QSS"""
    return f"{top}px {right}px {bottom}px {left}px"
