"""Visning av kunder med legg-til og slett-funksjonalitet.

OBS: Henting av kunder bruker Stored Procedure (GetAllCustomers),
som påkrevd i oppgaveteksten.
"""

import tkinter as tk
import customtkinter as ctk
import threading

from backend.services.customer_service import (
    get_all_customers,
    add_customer,
    delete_customer,
)


class CustomersView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self._customers: list[dict] = []
        self._build()
        self._load()

    # ── Layout ─────────────────────────────────────────────────────────

    def _build(self):
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        # ── Venstre: kundeliste ──
        left = ctk.CTkFrame(self, corner_radius=10)
        left.grid(row=0, column=0, sticky="nsew", padx=(16, 6), pady=16)
        left.grid_rowconfigure(1, weight=1)
        left.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(left, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 4))
        top.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top,
            text="👤  Kunder  (via Stored Procedure)",
            font=ctk.CTkFont(family="Georgia", size=20, weight="bold"),
            text_color=("gray10", "gray90"),
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            top,
            text="Hentes med GetAllCustomers-prosedyren i MySQL",
            font=ctk.CTkFont(size=11),
            text_color="gray50",
        ).grid(row=1, column=0, sticky="w")

        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", lambda *_: self._filter())
        ctk.CTkEntry(
            top,
            textvariable=self._search_var,
            placeholder_text="🔍 Søk på navn eller nr …",
            height=30,
        ).grid(row=2, column=0, sticky="ew", pady=(6, 0))

        # Kolonne-header
        hdr = ctk.CTkFrame(left, fg_color=("#1a1a2e", "#1a1a2e"), corner_radius=6)
        hdr.grid(row=0, column=0, sticky="ew", padx=12, pady=(88, 0))
        for txt, w in [("KNr", 70), ("Fornavn", 120), ("Etternavn", 130),
                        ("Adresse", 200), ("PostNr", 70)]:
            ctk.CTkLabel(hdr, text=txt, width=w, anchor="w",
                         font=ctk.CTkFont(size=11, weight="bold"),
                         text_color="white").pack(
                side="left", padx=6, pady=4
            )

        self._list_scroll = ctk.CTkScrollableFrame(left, corner_radius=6)
        self._list_scroll.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 4))

        self._status_lbl = ctk.CTkLabel(
            left, text="", font=ctk.CTkFont(size=11), text_color="gray50"
        )
        self._status_lbl.grid(row=2, column=0, pady=(0, 8))

        # ── Høyre: skjema for legg til / slett ──
        right = ctk.CTkFrame(self, corner_radius=10)
        right.grid(row=0, column=1, sticky="nsew", padx=(6, 16), pady=16)
        self._build_form(right)

    def _build_form(self, parent):
        ctk.CTkLabel(
            parent,
            text="Administrer kunder",
            font=ctk.CTkFont(family="Georgia", size=16, weight="bold"),
            text_color=("gray10", "gray90"),
        ).pack(padx=16, pady=(16, 4), anchor="w")

        # ── Legg til ──
        add_box = ctk.CTkFrame(parent, corner_radius=8)
        add_box.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(
            add_box, text="Legg til ny kunde",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=("gray10", "gray90"),
        ).pack(padx=12, pady=(10, 6), anchor="w")

        fields = [
            ("Kundenummer (heltall)", "knr"),
            ("Fornavn",               "fornavn"),
            ("Etternavn",             "etternavn"),
            ("Adresse",               "adresse"),
            ("Postnummer (4 siffer)", "postnr"),
        ]
        self._entries: dict[str, ctk.CTkEntry] = {}
        for placeholder, key in fields:
            e = ctk.CTkEntry(add_box, placeholder_text=placeholder, height=32)
            e.pack(fill="x", padx=12, pady=3)
            self._entries[key] = e

        ctk.CTkButton(
            add_box,
            text="➕  Legg til kunde",
            height=36,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._add_customer,
        ).pack(fill="x", padx=12, pady=(6, 10))

        self._add_msg = ctk.CTkLabel(
            add_box, text="", font=ctk.CTkFont(size=11), wraplength=240
        )
        self._add_msg.pack(padx=12, pady=(0, 8))

        # ── Slett ──
        del_box = ctk.CTkFrame(parent, corner_radius=8)
        del_box.pack(fill="x", padx=16, pady=(0, 12))

        ctk.CTkLabel(
            del_box, text="Slett kunde",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=("gray10", "gray90"),
        ).pack(padx=12, pady=(10, 6), anchor="w")

        self._del_entry = ctk.CTkEntry(
            del_box,
            placeholder_text="Kundenummer som skal slettes",
            height=32,
        )
        self._del_entry.pack(fill="x", padx=12, pady=3)

        ctk.CTkButton(
            del_box,
            text="🗑️  Slett kunde",
            height=36,
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="#c0392b",
            hover_color="#e74c3c",
            command=self._delete_customer,
        ).pack(fill="x", padx=12, pady=(6, 10))

        self._del_msg = ctk.CTkLabel(
            del_box, text="", font=ctk.CTkFont(size=11), wraplength=240
        )
        self._del_msg.pack(padx=12, pady=(0, 8))

    # ── Data ───────────────────────────────────────────────────────────

    def _load(self):
        self._status_lbl.configure(text="Laster kunder via stored procedure …")
        threading.Thread(target=self._fetch, daemon=True).start()

    def _fetch(self):
        self._customers = get_all_customers()
        self.after(0, lambda: self._render(self._customers))
        self.after(0, lambda: self._status_lbl.configure(
            text=f"{len(self._customers)} kunder (hentet med GetAllCustomers)"
        ))

    def _filter(self):
        term = self._search_var.get().lower()
        filtered = [
            c for c in self._customers
            if term in str(c.get("KNr", ""))
            or term in str(c.get("Fornavn", "")).lower()
            or term in str(c.get("Etternavn", "")).lower()
        ]
        self._render(filtered)

    def _render(self, customers: list[dict]):
        for child in self._list_scroll.winfo_children():
            child.destroy()

        if not customers:
            ctk.CTkLabel(
                self._list_scroll,
                text="Ingen kunder funnet.",
                text_color="gray50",
            ).pack(pady=20)
            return

        for i, c in enumerate(customers):
            # Tilpasser seg etter lyst og mørkt tema:
            if i % 2 == 0:
                bg = ("#f0f0f0", "#2b2b2b")
            else:
                bg = ("#e6e6e6", "#242424")

            row = ctk.CTkFrame(
                self._list_scroll,
                fg_color=bg,
                corner_radius=6,
            )
            row.pack(fill="x", pady=2)

            for txt, w in [
                (str(c.get("KNr", "")),       70),
                (str(c.get("Fornavn", "")),   120),
                (str(c.get("Etternavn", "")),130),
                (str(c.get("Adresse", ""))[:28], 200),
                (str(c.get("PostNr", "")),     70),
            ]:
                ctk.CTkLabel(
                    row, text=txt, width=w, anchor="w",
                    font=ctk.CTkFont(size=11),
                    text_color=("gray10", "gray90"),
                ).pack(side="left", padx=6, pady=4)

    # ── Handlinger ─────────────────────────────────────────────────────

    def _add_customer(self):
        try:
            knr = int(self._entries["knr"].get().strip())
        except ValueError:
            self._set_msg(self._add_msg, "Kundenummer må være et heltall.", False)
            return

        ok, msg = add_customer(
            knr,
            self._entries["fornavn"].get(),
            self._entries["etternavn"].get(),
            self._entries["adresse"].get(),
            self._entries["postnr"].get().strip(),
        )
        self._set_msg(self._add_msg, msg, ok)
        if ok:
            for e in self._entries.values():
                e.delete(0, "end")
            self._load()

    def _delete_customer(self):
        try:
            knr = int(self._del_entry.get().strip())
        except ValueError:
            self._set_msg(self._del_msg, "Skriv inn et gyldig kundenummer.", False)
            return

        ok, msg = delete_customer(knr)
        self._set_msg(self._del_msg, msg, ok)
        if ok:
            self._del_entry.delete(0, "end")
            self._load()

    @staticmethod
    def _set_msg(label: ctk.CTkLabel, text: str, success: bool):
        color = "#4caf50" if success else "#e94560"
        label.configure(text=text, text_color=color)