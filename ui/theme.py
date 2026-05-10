"""Centralised colour palette and font sizes for the application."""
import customtkinter as ctk


class Theme:
    # Backgrounds
    BG_DARK   = '#0d1117'
    BG_MEDIUM = '#161b22'
    BG_LIGHT  = '#21262d'
    BG_CARD   = '#1c2128'

    # Accents
    ACCENT_BLUE   = '#58a6ff'
    ACCENT_GREEN  = '#3fb950'
    ACCENT_ORANGE = '#e3b341'
    ACCENT_RED    = '#f85149'
    ACCENT_PURPLE = '#bc8cff'

    # Text
    TEXT_PRIMARY   = '#e6edf3'
    TEXT_SECONDARY = '#8b949e'
    TEXT_MUTED     = '#484f58'

    # Borders
    BORDER = '#30363d'

    # Fonts — initialised lazily by Theme.setup() once the root window exists
    FONT_TITLE:   ctk.CTkFont = None  # type: ignore[assignment]
    FONT_HEADING: ctk.CTkFont = None  # type: ignore[assignment]
    FONT_BODY:    ctk.CTkFont = None  # type: ignore[assignment]
    FONT_SMALL:   ctk.CTkFont = None  # type: ignore[assignment]
    FONT_MONO:    ctk.CTkFont = None  # type: ignore[assignment]
    FONT_MONO_SM: ctk.CTkFont = None  # type: ignore[assignment]

    @classmethod
    def setup(cls) -> None:
        """Create CTkFont objects. Must be called AFTER the root CTk window exists."""
        cls.FONT_TITLE   = ctk.CTkFont(family='Segoe UI', size=22, weight='bold')
        cls.FONT_HEADING = ctk.CTkFont(family='Segoe UI', size=14, weight='bold')
        cls.FONT_BODY    = ctk.CTkFont(family='Segoe UI', size=12)
        cls.FONT_SMALL   = ctk.CTkFont(family='Segoe UI', size=10)
        cls.FONT_MONO    = ctk.CTkFont(family='Consolas', size=11)
        cls.FONT_MONO_SM = ctk.CTkFont(family='Consolas', size=9)

    # Corner radii
    RADIUS_SM = 6
    RADIUS_MD = 10
    RADIUS_LG = 14

    @classmethod
    def card(cls, master, **kwargs):
        """Return a styled card frame."""
        return ctk.CTkFrame(
            master,
            fg_color=cls.BG_CARD,
            border_color=cls.BORDER,
            border_width=1,
            corner_radius=cls.RADIUS_MD,
            **kwargs,
        )

    @classmethod
    def section_label(cls, master, text: str):
        return ctk.CTkLabel(
            master,
            text=text,
            font=cls.FONT_HEADING,
            text_color=cls.TEXT_SECONDARY,
        )
