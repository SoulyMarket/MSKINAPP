"""Design system — Nebula Dark (violet / indigo palette)."""
import customtkinter as ctk


class Theme:
    # ── Backgrounds ──────────────────────────────────────────────────────
    BG_BASE   = '#0b0b1e'
    BG_PANEL  = '#10102a'
    BG_CARD   = '#15153a'
    BG_RAISED = '#1c1c44'
    BG_INPUT  = '#1e1e4e'
    BG_HOVER  = '#26264e'

    # ── Accents ──────────────────────────────────────────────────────────
    VIOLET    = '#7c3aed'
    VIOLET_LT = '#8b5cf6'
    INDIGO    = '#4f46e5'
    BLUE      = '#3b82f6'
    CYAN      = '#06b6d4'
    GREEN     = '#059669'
    GREEN_LT  = '#10b981'
    AMBER     = '#d97706'
    AMBER_LT  = '#f59e0b'
    RED       = '#dc2626'

    # ── Text ─────────────────────────────────────────────────────────────
    TEXT_1 = '#ede9fe'
    TEXT_2 = '#8888bb'
    TEXT_3 = '#44446a'

    # ── Borders ──────────────────────────────────────────────────────────
    BORDER     = '#22224e'
    BORDER_LIT = '#44449a'

    # ── Radii ────────────────────────────────────────────────────────────
    R_SM = 6
    R_MD = 10
    R_LG = 14

    # ── Fonts ────────────────────────────────────────────────────────────
    FONT_TITLE   = None
    FONT_HEADING = None
    FONT_BODY    = None
    FONT_SMALL   = None
    FONT_LABEL   = None
    FONT_MONO    = None
    FONT_MONO_SM = None

    # legacy aliases
    ACCENT_BLUE    = VIOLET
    ACCENT_GREEN   = GREEN_LT
    ACCENT_ORANGE  = AMBER_LT
    ACCENT_RED     = RED
    ACCENT_PURPLE  = VIOLET_LT
    TEXT_PRIMARY   = TEXT_1
    TEXT_SECONDARY = TEXT_2
    TEXT_MUTED     = TEXT_3
    BORDER_LIT_OLD = BORDER_LIT
    RADIUS_SM = R_SM
    RADIUS_MD = R_MD
    RADIUS_LG = R_LG
    BG_DARK   = BG_BASE
    BG_MEDIUM = BG_PANEL
    BG_LIGHT  = BG_RAISED

    @classmethod
    def setup(cls) -> None:
        cls.FONT_TITLE   = ctk.CTkFont(family='Segoe UI', size=13, weight='bold')
        cls.FONT_HEADING = ctk.CTkFont(family='Segoe UI', size=10, weight='bold')
        cls.FONT_BODY    = ctk.CTkFont(family='Segoe UI', size=11)
        cls.FONT_SMALL   = ctk.CTkFont(family='Segoe UI', size=10)
        cls.FONT_LABEL   = ctk.CTkFont(family='Segoe UI', size=9,  weight='bold')
        cls.FONT_MONO    = ctk.CTkFont(family='Consolas',  size=11)
        cls.FONT_MONO_SM = ctk.CTkFont(family='Consolas',  size=9)

    @classmethod
    def card(cls, master, **kw):
        return ctk.CTkFrame(
            master,
            fg_color=cls.BG_CARD,
            border_color=cls.BORDER,
            border_width=1,
            corner_radius=cls.R_MD,
            **kw,
        )

    @classmethod
    def section_label(cls, master, text: str, color: str = None):
        return ctk.CTkLabel(
            master, text=text,
            font=cls.FONT_HEADING,
            text_color=color or cls.TEXT_2,
        )
