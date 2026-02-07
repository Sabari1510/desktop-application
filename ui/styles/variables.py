"""
UI Design System Variables
Color palette, spacing, typography constants for the application
"""

# ============================================================================
# COLOR SYSTEM
# ============================================================================

# Primary Palette - Professional Blue
PRIMARY_500 = "#2563EB"
PRIMARY_600 = "#1D4ED8"
PRIMARY_700 = "#1E40AF"
PRIMARY_50 = "#EFF6FF"
PRIMARY_100 = "#DBEAFE"

# Secondary Palette - Slate Gray (Neutral)
SECONDARY_500 = "#64748B"
SECONDARY_600 = "#475569"
SECONDARY_700 = "#334155"
SECONDARY_50 = "#F8FAFC"
SECONDARY_100 = "#F1F5F9"

# Semantic Colors
# Success - Green
SUCCESS_500 = "#10B981"
SUCCESS_600 = "#059669"
SUCCESS_50 = "#ECFDF5"

# Warning - Amber
WARNING_500 = "#F59E0B"
WARNING_600 = "#D97706"
WARNING_50 = "#FFFBEB"

# Danger - Red
DANGER_500 = "#EF4444"
DANGER_600 = "#DC2626"
DANGER_50 = "#FEF2F2"

# Info - Blue
INFO_500 = "#3B82F6"
INFO_50 = "#EFF6FF"

# Text Colors
TEXT_PRIMARY = "#1E293B"
TEXT_SECONDARY = "#475569"
TEXT_TERTIARY = "#94A3B8"
TEXT_INVERSE = "#FFFFFF"

# Background & Borders
BG_PRIMARY = "#FFFFFF"
BG_SECONDARY = "#F8FAFC"
BG_TERTIARY = "#F1F5F9"

BORDER_LIGHT = "#E2E8F0"
BORDER_MEDIUM = "#CBD5E1"
BORDER_DARK = "#94A3B8"

# ============================================================================
# SPACING SCALE (8pt grid system)
# ============================================================================

SPACE_1 = 4   # Extra tight
SPACE_2 = 8   # Tight
SPACE_3 = 12  # Compact
SPACE_4 = 16  # Default
SPACE_5 = 20  # Comfortable
SPACE_6 = 24  # Spacious
SPACE_8 = 32  # Section divider
SPACE_10 = 40 # Large section divider
SPACE_12 = 48 # Page section
SPACE_16 = 64 # Major divisions

# ============================================================================
# TYPOGRAPHY
# ============================================================================

# Font Families
FONT_PRIMARY = "'Inter', 'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "'SF Mono', 'Monaco', 'Consolas', monospace"

# Font Sizes (Qt point sizes)
TEXT_3XL = 24  # Page titles
TEXT_2XL = 20  # Section headers
TEXT_XL = 18   # Card titles
TEXT_LG = 16   # Large emphasis
TEXT_BASE = 11 # Default body text
TEXT_SM = 10   # Secondary text
TEXT_XS = 9    # Labels, hints
TEXT_MONO_LG = 14   # Large numbers (dashboard stats)
TEXT_MONO_BASE = 11 # Table data

# Font Weights
FONT_LIGHT = 300
FONT_REGULAR = 400
FONT_MEDIUM = 500
FONT_SEMIBOLD = 600
FONT_BOLD = 700

# ============================================================================
# COMPONENT SIZES
# ============================================================================

# Buttons
BUTTON_HEIGHT = 36
BUTTON_PADDING_H = 16
BUTTON_PADDING_V = 8
BUTTON_RADIUS = 6
ICON_BUTTON_SIZE = 32

# Inputs
INPUT_HEIGHT = 36
INPUT_PADDING_H = 12
INPUT_PADDING_V = 8
INPUT_RADIUS = 6

# Cards
CARD_RADIUS = 8
CARD_PADDING = 20
STAT_CARD_RADIUS = 12
STAT_CARD_HEIGHT = 120

# Tables
TABLE_ROW_HEIGHT = 52
TABLE_HEADER_HEIGHT = 44
TABLE_RADIUS = 8

# Modals
MODAL_RADIUS = 12
MODAL_SMALL = 500
MODAL_MEDIUM = 700
MODAL_LARGE = 900

# Layout
HEADER_HEIGHT = 64
SIDEBAR_WIDTH = 240
SIDEBAR_COLLAPSED_WIDTH = 64

# ============================================================================
# SHADOWS
# ============================================================================

SHADOW_SM = "0 1px 2px rgba(0,0,0,0.05)"
SHADOW_BASE = "0 1px 3px rgba(0,0,0,0.1)"
SHADOW_MD = "0 4px 6px rgba(0,0,0,0.1)"
SHADOW_LG = "0 10px 15px rgba(0,0,0,0.1)"
SHADOW_XL = "0 20px 25px rgba(0,0,0,0.15)"

# ============================================================================
# TRANSITIONS
# ============================================================================

TRANSITION_FAST = "150ms"
TRANSITION_BASE = "250ms"
TRANSITION_SLOW = "350ms"
TRANSITION_PAGE = "500ms"

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_status_colors(status_type):
    """Get background, text, and border colors for status badges"""
    colors = {
        'success': {'bg': SUCCESS_50, 'text': SUCCESS_600, 'border': SUCCESS_500},
        'warning': {'bg': WARNING_50, 'text': WARNING_600, 'border': WARNING_500},
        'danger': {'bg': DANGER_50, 'text': DANGER_600, 'border': DANGER_500},
        'info': {'bg': INFO_50, 'text': INFO_500, 'border': INFO_500},
        'default': {'bg': SECONDARY_100, 'text': SECONDARY_600, 'border': SECONDARY_500}
    }
    return colors.get(status_type, colors['default'])


def rgba(hex_color, alpha):
    """Convert hex color to rgba with alpha"""
    hex_color = hex_color.lstrip('#')
    r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    return f"rgba({r}, {g}, {b}, {alpha})"
