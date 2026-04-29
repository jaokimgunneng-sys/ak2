"""Hjemvisning – velkomstskjerm med navigasjonsknapper."""

import customtkinter as ctk
from datetime import datetime

#─ Beskrivelse ─────────────────────────────────────────────────────
class HomeView(ctk.CTkFrame):
    def __init__(self, parent, callbacks: dict):
        super().__init__(parent, fg_color="transparent")
        self._callbacks = callbacks
        self._build()

    def _build(self):
        # Sentreringsbeholder
        center = ctk.CTkFrame(self, fg_color="transparent")
        center.place(relx=0.5, rely=0.45, anchor="center")

        ctk.CTkLabel(
            center,
            text="Lager- og ordresystem",
            font=ctk.CTkFont(family="Georgia", size=34, weight="bold"),
            text_color=("gray10", "gray90"),
        ).pack(pady=(0, 6))

        ctk.CTkLabel(
            center,
            text="Administrasjon · Faktura · Kunder",
            font=ctk.CTkFont(size=14),
            text_color="gray60",
        ).pack(pady=(0, 4))

        ctk.CTkLabel(
            center,
            text=f"Dagens dato: {datetime.now().strftime('%d.%m.%Y')}",
            font=ctk.CTkFont(size=13),
            text_color="gray50",
        ).pack(pady=(0, 30))

        buttons = [
            ("📦  Varelager",  self._callbacks.get("inventory")),
            ("🧾  Ordrer",     self._callbacks.get("orders")),
            ("👤  Kunder",     self._callbacks.get("customers")),
        ]
        for label, cmd in buttons:
            ctk.CTkButton(
                center,
                text=label,
                width=260,
                height=52,
                font=ctk.CTkFont(size=15, weight="bold"),
                corner_radius=10,
                command=cmd,
            ).pack(pady=8)

        # Statuslinje nederst
        ctk.CTkLabel(
            self,
            text="● Systemstatus: Klar",
            font=ctk.CTkFont(size=12),
            text_color="#4caf50",
        ).place(relx=0.5, rely=0.96, anchor="center")
