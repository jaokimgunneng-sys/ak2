"""Hovedvindu for varehusapplikasjonen.

Bygget med customtkinter. Inneholder:
- Sidebar med navigasjonsknapper
- Content-frame som byttes ut når bruker navigerer
- Aktiv-markering på valgt sidebarknapp
"""

import customtkinter as ctk
from gui.home_view import HomeView
from gui.inventory_view import InventoryView
from gui.orders_view import OrdersView
from gui.customers_view import CustomersView

class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Lager- og ordresystem")
        self.geometry("1280x760")
        # Maksimerer vinduet etter at alt er klart (Windows)
        self.after(100, lambda: self.state("zoomed"))

        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._active_btn: ctk.CTkButton | None = None
    
    #Legger til mørkt tema og bygger opp GUI-strukturen
        self._theme_mode = "dark"
        ctk.set_appearance_mode(self._theme_mode)
        self._build_sidebar()
        self._build_content()

        # Vis hjemvisning ved oppstart og mulghet for mørkt tema
        ctk.set_appearance_mode(self._theme_mode)
        self.show_home()

    # ── Sidebar ────────────────────────────────────────────────────────

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_rowconfigure(6, weight=1)  # Tøm plass nederst

        # Logo / appnavn
        ctk.CTkLabel(
            sidebar,
            text="🏭",
            font=ctk.CTkFont(size=36),
        ).grid(row=0, column=0, pady=(28, 0), padx=20, sticky="w")

        ctk.CTkLabel(
            sidebar,
            text="Varehus\nSystem",
            font=ctk.CTkFont(family="Georgia", size=16, weight="bold"),
            justify="left",
        ).grid(row=1, column=0, pady=(4, 24), padx=20, sticky="w")

        # Navigasjonsknapper
        nav_items = [
            ("🏠  Hjem",         self.show_home),
            ("📦  Varelager",    self.show_inventory),
            ("🧾  Ordrer",       self.show_orders),
            ("👤  Kunder",       self.show_customers),
        ]
        self._nav_buttons: list[ctk.CTkButton] = []
        for i, (label, cmd) in enumerate(nav_items):
            btn = ctk.CTkButton(
                sidebar,
                text=label,
                anchor="w",
                width=174,
                height=40,
                corner_radius=8,
                fg_color="transparent",
                hover_color=("gray85", "gray25"),
                text_color=("gray10", "gray90"),
                font=ctk.CTkFont(size=13),
                command=lambda c=cmd, b=None: self._nav_click(c, b),
            )
            btn.grid(row=i + 2, column=0, padx=12, pady=3, sticky="w")
            self._nav_buttons.append(btn)
            # Lagre referanse til knapp i kommandoen
            btn.configure(command=lambda c=cmd, b=btn: self._nav_click(c, b))

        # Separator
        ctk.CTkFrame(sidebar, height=1, fg_color="gray30").grid(
            row=7, column=0, sticky="ew", padx=12, pady=8
        )

        self.theme_button = ctk.CTkButton(
            sidebar,
            text="🌙 Dark Mode",
            width=174,
            height=36,
            corner_radius=8,
            command=self.toggle_theme,
        )
        self.theme_button.grid(row=8, column=0, padx=12, pady=(0, 10), sticky="w")

        # Bunninfo
        ctk.CTkLabel(
            sidebar,
            text="v1.0 · MySQL + CTk",
            font=ctk.CTkFont(size=10),
            text_color="gray50",
        ).grid(row=9, column=0, pady=(0, 16), padx=20, sticky="w")

    def _set_active_button(self, index: int):
        """Setter aktiv knapp basert på indeks (0=Hjem, 1=Varelager, 2=Ordrer, 3=Kunder)."""
        # Tilbakestill alle knapper
        for btn in self._nav_buttons:
            btn.configure(
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                font=ctk.CTkFont(size=13),
            )
        
        # Marker valgt knapp
        if 0 <= index < len(self._nav_buttons):
            btn = self._nav_buttons[index]
            btn.configure(
                fg_color=("gray75", "gray30"),
                text_color=("gray5", "white"),
                font=ctk.CTkFont(size=13, weight="bold"),
            )
            self._active_btn = btn

    def _nav_click(self, command, button: ctk.CTkButton | None):
        """Oppdaterer aktiv-markering og kaller visningskommandoen."""
        command()

    #Knapp for å bytte mellom mørkt og lyst tema
    def toggle_theme(self):
        if self._theme_mode == "dark":
            self._theme_mode = "light"
            ctk.set_appearance_mode("light")
            self.theme_button.configure(text="☀️ Light Mode")
        else:
            self._theme_mode = "dark"
            ctk.set_appearance_mode("dark")
            self.theme_button.configure(text="🌙 Dark Mode")

    # ── Content-frame ───────────────────────────────────────────────
    def _build_content(self):
        self._content = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self._content.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self._content.grid_rowconfigure(0, weight=1)
        self._content.grid_columnconfigure(0, weight=1)

    def _clear_content(self):
        for widget in self._content.winfo_children():
            widget.destroy()

    # ── Visningsmetoder ────────────────────────────────────────────────

    def show_home(self):
        self._set_active_button(0)  # ← Marker "Hjem" som aktiv
        self._clear_content()
        callbacks = {
            "inventory": self.show_inventory,
            "orders":    self.show_orders,
            "customers": self.show_customers,
        }
        HomeView(self._content, callbacks).grid(row=0, column=0, sticky="nsew")

    def show_inventory(self):
        self._set_active_button(1)  # ← Marker "Varelager" som aktiv
        self._clear_content()
        InventoryView(self._content).grid(row=0, column=0, sticky="nsew")

    def show_orders(self):
        self._set_active_button(2)  # ← Marker "Ordrer" som aktiv
        self._clear_content()
        OrdersView(self._content).grid(row=0, column=0, sticky="nsew")

    def show_customers(self):
        self._set_active_button(3)  # ← Marker "Kunder" som aktiv
        self._clear_content()
        CustomersView(self._content).grid(row=0, column=0, sticky="nsew")