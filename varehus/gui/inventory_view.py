"""Visning av varelager med søk og detaljvisning."""

import tkinter as tk
import customtkinter as ctk
from backend.services.inventory_service import get_all_products

#── Beskrivelse ─────────────────────────────────────────────────────

class InventoryView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self._all_items: list[dict] = []
        self._build()
        self._load()

#─ UI ─────────────────────────────────────────────────────────────

    def _build(self):
        # Topplinje
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=24, pady=(18, 8))

        ctk.CTkLabel(
            top,
            text="📦  Varelager",
            font=ctk.CTkFont(family="Georgia", size=24, weight="bold"),
        ).pack(side="left")

        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", lambda *_: self._filter())
        ctk.CTkEntry(
            top,
            textvariable=self._search_var,
            placeholder_text="🔍  Søk på varenr eller navn …",
            width=280,
            height=34,
        ).pack(side="right")

        # Kolonne-overskrifter
        header = ctk.CTkFrame(self, corner_radius=8)
        header.pack(fill="x", padx=24, pady=(0, 4))

        for text, w in [("VNr", 80), ("Betegnelse", 280), ("Antall", 80),
                         ("Pris (kr)", 100), ("Kategori", 180)]:
            ctk.CTkLabel(
                header,
                text=text,
                font=ctk.CTkFont(size=12, weight="bold"),
                width=w,
                anchor="w",
            ).pack(side="left", padx=8, pady=6)

        # Scrollbar + canvas for radene
        container = ctk.CTkScrollableFrame(self, corner_radius=8)
        container.pack(fill="both", expand=True, padx=24, pady=(0, 16))
        self._list_frame = container

        self._status = ctk.CTkLabel(
            self, text="", font=ctk.CTkFont(size=12), text_color="gray50"
        )
        self._status.pack(pady=(0, 6))

    # ── Data ───────────────────────────────────────────────────────────

    def _load(self):
        self._status.configure(text="Laster varer …")
        self.after(50, self._fetch)

    def _fetch(self):
        self._all_items = get_all_products()
        self._render(self._all_items)
        self._status.configure(
            text=f"{len(self._all_items)} varer totalt"
        )

    def _filter(self):
        term = self._search_var.get().lower()
        filtered = [
            it for it in self._all_items
            if term in str(it.get("VNr", "")).lower()
            or term in str(it.get("Betegnelse", "")).lower()
        ]
        self._render(filtered)

    def _render(self, items: list[dict]):
        for child in self._list_frame.winfo_children():
            child.destroy()

        if not items:
            ctk.CTkLabel(
                self._list_frame,
                text="Ingen varer funnet.",
                text_color="gray50",
            ).pack(pady=20)
            return

        for i, item in enumerate(items):

        # Tilpasser seg etter lyst og mørkt tema:
            if i % 2 == 0:
                bg = ("#f0f0f0", "#2b2b2b")  # lys grå i light, mørk grå i dark
            else:
                bg = ("#e6e6e6", "#242424")  # litt mørkere variant
            row = ctk.CTkFrame(
                self._list_frame,
                fg_color=bg,
                corner_radius=6,
            )
            row.pack(fill="x", pady=2)

            data = [
                (str(item.get("VNr", "")),        80),
                (str(item.get("Betegnelse", "")), 280),
                (str(item.get("Antall", "")),      80),
                (f"{float(item.get('Pris', 0)):.2f}", 100),
                (str(item.get("Kategori", "")),   180),
            ]
            for text, w in data:
                ctk.CTkLabel(
                    row,
                    text=text,
                    width=w,
                    anchor="w",
                    font=ctk.CTkFont(size=12),
                ).pack(side="left", padx=8, pady=5)
