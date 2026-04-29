"""Visning av ordrer med detaljpanel, faktura-generering og paginering."""

import tkinter as tk
import customtkinter as ctk
import threading
import subprocess
import sys
from pathlib import Path

from backend.services.order_service import (
    get_all_orders,
    get_order_summary,
    create_invoice_pdf,
    get_saved_invoice_number,
)


PAGE_SIZE = 50  # Antall ordrer per side


class OrdersView(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self._all_orders: list[dict] = []
        self._filtered_orders: list[dict] = []
        self._current_page: int = 0
        self._selected_ordrenr: int | None = None
        self._build()
        self._load()

    # ── Layout ─────────────────────────────────────────────────────────

    def _build(self):
        self.grid_columnconfigure(0, weight=2)
        self.grid_columnconfigure(1, weight=3)
        self.grid_rowconfigure(0, weight=1)

        # ── Venstre panel: ordreliste ──
        left = ctk.CTkFrame(self, corner_radius=10)
        left.grid(row=0, column=0, sticky="nsew", padx=(16, 6), pady=16)
        left.grid_rowconfigure(1, weight=1)
        left.grid_columnconfigure(0, weight=1)

        top_left = ctk.CTkFrame(left, fg_color="transparent")
        top_left.grid(row=0, column=0, sticky="ew", padx=12, pady=(12, 6))
        top_left.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top_left,
            text="🧾  Ordrer",
            font=ctk.CTkFont(family="Georgia", size=20, weight="bold"),
            text_color=("gray10", "gray90"),
        ).grid(row=0, column=0, sticky="w")

        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", lambda *_: self._on_search())
        ctk.CTkEntry(
            top_left,
            textvariable=self._search_var,
            placeholder_text="🔍 Søk på ordrenr eller navn …",
            height=30,
        ).grid(row=1, column=0, sticky="ew", pady=(4, 0))

        # Kolonne-header for ordrelisten
        hdr = ctk.CTkFrame(left, fg_color=("#1a1a2e", "#1a1a2e"), corner_radius=6)
        hdr.grid(row=0, column=0, sticky="ew", padx=12, pady=(88, 0))
        for txt, w in [("OrdreNr", 80), ("Dato", 90), ("Kunde", 140), ("Fakt.", 60)]:
            ctk.CTkLabel(
                hdr, text=txt,
                font=ctk.CTkFont(size=11, weight="bold"),
                width=w, anchor="w",
                text_color="white",
            ).pack(side="left", padx=6, pady=4)

        self._order_scroll = ctk.CTkScrollableFrame(left, corner_radius=6)
        self._order_scroll.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 4))

        # ── Paginering ──
        page_frame = ctk.CTkFrame(left, fg_color="transparent")
        page_frame.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 4))
        page_frame.grid_columnconfigure(1, weight=1)

        self._prev_btn = ctk.CTkButton(
            page_frame, text="◀ Forrige", width=90, height=28,
            font=ctk.CTkFont(size=11),
            command=self._prev_page,
        )
        self._prev_btn.grid(row=0, column=0, padx=(0, 4))

        self._page_lbl = ctk.CTkLabel(
            page_frame, text="", font=ctk.CTkFont(size=11), text_color="gray50"
        )
        self._page_lbl.grid(row=0, column=1)

        self._next_btn = ctk.CTkButton(
            page_frame, text="Neste ▶", width=90, height=28,
            font=ctk.CTkFont(size=11),
            command=self._next_page,
        )
        self._next_btn.grid(row=0, column=2, padx=(4, 0))

        self._status_lbl = ctk.CTkLabel(
            left, text="", font=ctk.CTkFont(size=11), text_color="gray50"
        )
        self._status_lbl.grid(row=3, column=0, pady=(0, 8))

        # ── Høyre panel: detaljer ──
        self._detail_panel = ctk.CTkFrame(self, corner_radius=10)
        self._detail_panel.grid(row=0, column=1, sticky="nsew", padx=(6, 16), pady=16)
        self._show_placeholder()

    def _show_placeholder(self):
        for w in self._detail_panel.winfo_children():
            w.destroy()
        ctk.CTkLabel(
            self._detail_panel,
            text="← Velg en ordre\nfor å se detaljer",
            font=ctk.CTkFont(size=16),
            text_color="gray50",
            justify="center",
        ).place(relx=0.5, rely=0.45, anchor="center")

    # ── Data ───────────────────────────────────────────────────────────

    def _load(self):
        self._status_lbl.configure(text="Laster ordrer …")
        threading.Thread(target=self._fetch, daemon=True).start()

    def _fetch(self):
        self._all_orders = get_all_orders()
        self._filtered_orders = self._all_orders
        self.after(0, self._refresh_page)
        self.after(0, lambda: self._status_lbl.configure(
            text=f"{len(self._all_orders)} ordrer totalt"
        ))

    def _on_search(self):
        term = self._search_var.get().lower()
        if term:
            self._filtered_orders = [
                o for o in self._all_orders
                if term in str(o.get("OrdreNr", ""))
                or term in str(o.get("Fornavn", "")).lower()
                or term in str(o.get("Etternavn", "")).lower()
            ]
        else:
            self._filtered_orders = self._all_orders
        self._current_page = 0
        self._refresh_page()

    # ── Paginering ─────────────────────────────────────────────────────

    def _total_pages(self) -> int:
        return max(1, (len(self._filtered_orders) + PAGE_SIZE - 1) // PAGE_SIZE)

    def _prev_page(self):
        if self._current_page > 0:
            self._current_page -= 1
            self._refresh_page()

    def _next_page(self):
        if self._current_page < self._total_pages() - 1:
            self._current_page += 1
            self._refresh_page()

    def _refresh_page(self):
        total = self._total_pages()
        start = self._current_page * PAGE_SIZE
        end = start + PAGE_SIZE
        side_orders = self._filtered_orders[start:end]

        self._page_lbl.configure(
            text=f"Side {self._current_page + 1} av {total}  "
                 f"({len(self._filtered_orders)} ordrer)"
        )
        self._prev_btn.configure(state="normal" if self._current_page > 0 else "disabled")
        self._next_btn.configure(state="normal" if self._current_page < total - 1 else "disabled")
        self._render_list(side_orders)

    def _render_list(self, orders: list[dict]):
        for child in self._order_scroll.winfo_children():
            child.destroy()

        if not orders:
            ctk.CTkLabel(
                self._order_scroll,
                text="Ingen ordrer funnet.",
                text_color="gray50",
            ).pack(pady=20)
            return

        for i, order in enumerate(orders):
            # Tilpasser seg etter lyst og mørkt tema:
            if i % 2 == 0:
                bg = ("#f0f0f0", "#2b2b2b")
            else:
                bg = ("#e6e6e6", "#242424")

            row = ctk.CTkFrame(
                self._order_scroll,
                fg_color=bg,
                corner_radius=6,
            )
            row.pack(fill="x", pady=2)

            dato = order.get("OrdreDato", "")
            if hasattr(dato, "strftime"):
                dato = dato.strftime("%d.%m.%Y")

            navn = f"{order.get('Fornavn', '')} {order.get('Etternavn', '')}"
            har_fak = "✓" if order.get("FakturaNr") else "–"

            for txt, w in [
                (str(order.get("OrdreNr", "")), 80),
                (str(dato)[:10],                90),
                (navn[:18],                    140),
                (har_fak,                       60),
            ]:
                ctk.CTkLabel(
                    row, text=txt, width=w, anchor="w",
                    font=ctk.CTkFont(size=11),
                    text_color=("gray10", "gray90"),
                ).pack(side="left", padx=6, pady=4)

            ordrenr = int(order["OrdreNr"])
            row.bind("<Button-1>", lambda e, nr=ordrenr: self._select_order(nr))
            for child in row.winfo_children():
                child.bind("<Button-1>", lambda e, nr=ordrenr: self._select_order(nr))

    # ── Detaljpanel ────────────────────────────────────────────────────

    def _select_order(self, ordrenr: int):
        self._selected_ordrenr = ordrenr
        for w in self._detail_panel.winfo_children():
            w.destroy()

        ctk.CTkLabel(
            self._detail_panel, text="Laster …", text_color="gray50",
        ).place(relx=0.5, rely=0.5, anchor="center")

        threading.Thread(
            target=lambda: self._load_detail(ordrenr), daemon=True
        ).start()

    def _load_detail(self, ordrenr: int):
        summary = get_order_summary(ordrenr)
        self.after(0, lambda: self._render_detail(summary, ordrenr))

    def _render_detail(self, summary: dict | None, ordrenr: int):
        for w in self._detail_panel.winfo_children():
            w.destroy()

        if not summary:
            ctk.CTkLabel(
                self._detail_panel,
                text="Ingen data funnet for denne ordren.",
                text_color="gray50",
            ).place(relx=0.5, rely=0.5, anchor="center")
            return

        p = self._detail_panel
        scroll = ctk.CTkScrollableFrame(p, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=14, pady=14)

        # Overskrift
        oi = summary["order_info"]
        ctk.CTkLabel(
            scroll,
            text=f"Ordre #{oi['OrdreNr']}",
            font=ctk.CTkFont(family="Georgia", size=20, weight="bold"),
            text_color=("gray10", "gray90"),
        ).pack(anchor="w", pady=(0, 4))

        # Datoinformasjon
        dato_frame = ctk.CTkFrame(scroll, corner_radius=8)
        dato_frame.pack(fill="x", pady=(0, 10))
        for label, val in [
            ("Ordredato",   oi["OrdreDato"]),
            ("Sendt dato",  oi["SendtDato"] or "–"),
            ("Betalt dato", oi["BetaltDato"] or "–"),
        ]:
            d_row = ctk.CTkFrame(dato_frame, fg_color="transparent")
            d_row.pack(fill="x", padx=10, pady=2)
            ctk.CTkLabel(d_row, text=f"{label}:", width=100, anchor="w",
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=("gray10", "gray90")).pack(side="left")
            v = val
            if hasattr(v, "strftime"):
                v = v.strftime("%d.%m.%Y")
            ctk.CTkLabel(d_row, text=str(v), anchor="w",
                         font=ctk.CTkFont(size=12),
                         text_color=("gray10", "gray90")).pack(side="left")

        # Kundeinformasjon
        ci = summary["customer_info"]
        ctk.CTkLabel(
            scroll, text="Kunde",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=("gray10", "gray90"),
        ).pack(anchor="w", pady=(6, 2))

        kunde_frame = ctk.CTkFrame(scroll, corner_radius=8)
        kunde_frame.pack(fill="x", pady=(0, 10))
        poststed = ci.get("Poststed") or ""
        for txt in [
            f"Nr: {ci['KNr']}",
            f"{ci['Fornavn']} {ci['Etternavn']}",
            ci["Adresse"],
            f"{ci['PostNr']} {poststed}",
        ]:
            ctk.CTkLabel(
                kunde_frame, text=txt, anchor="w",
                font=ctk.CTkFont(size=12),
                text_color=("gray10", "gray90"),
            ).pack(fill="x", padx=10, pady=2)

        # Ordrelinjer
        ctk.CTkLabel(
            scroll, text="Varelinjer",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=("gray10", "gray90"),
        ).pack(anchor="w", pady=(6, 2))

        lines_frame = ctk.CTkFrame(scroll, corner_radius=8)
        lines_frame.pack(fill="x", pady=(0, 10))

        # Header
        hdr = ctk.CTkFrame(lines_frame, fg_color=("#1a1a2e", "#1a1a2e"), corner_radius=6)
        hdr.pack(fill="x", padx=4, pady=(4, 2))
        for txt, w in [("VNr", 60), ("Betegnelse", 200), ("Ant", 40), ("Pris", 70), ("Sum", 80)]:
            ctk.CTkLabel(hdr, text=txt, width=w, anchor="w",
                         font=ctk.CTkFont(size=11, weight="bold"),
                         text_color="white").pack(side="left", padx=4, pady=3)

        for i, line in enumerate(summary["lines"]):
            # Tilpasser seg etter lyst og mørkt tema:
            if i % 2 == 0:
                bg = ("#f0f0f0", "#2b2b2b")
            else:
                bg = ("#e6e6e6", "#242424")

            lr = ctk.CTkFrame(lines_frame, fg_color=bg, corner_radius=4)
            lr.pack(fill="x", padx=4, pady=1)
            for txt, w in [
                (str(line["VNr"]),                    60),
                (str(line["Betegnelse"])[:25],        200),
                (str(line["Antall"]),                  40),
                (f"{float(line['PrisPrEnhet']):.2f}",  70),
                (f"{float(line['LinjeTotal']):.2f}",   80),
            ]:
                ctk.CTkLabel(lr, text=txt, width=w, anchor="w",
                             font=ctk.CTkFont(size=11),
                             text_color=("gray10", "gray90")).pack(side="left", padx=4, pady=3)

        # Totalsum
        t = summary["totals"]
        tot_frame = ctk.CTkFrame(scroll, corner_radius=8)
        tot_frame.pack(fill="x", pady=(0, 10))
        for lbl, val in [
            ("Subtotal (eks. MVA)", f"{t['subtotal']:.2f} kr"),
            ("MVA (25 %)",          f"{t['mva']:.2f} kr"),
            ("TOTALT",              f"{t['total']:.2f} kr"),
        ]:
            r = ctk.CTkFrame(tot_frame, fg_color="transparent")
            r.pack(fill="x", padx=10, pady=2)
            weight = "bold" if lbl == "TOTALT" else "normal"
            ctk.CTkLabel(r, text=lbl, anchor="w",
                         font=ctk.CTkFont(size=12, weight=weight),
                         text_color=("gray10", "gray90")).pack(side="left", expand=True)
            ctk.CTkLabel(r, text=val, anchor="e",
                         font=ctk.CTkFont(size=12, weight=weight),
                         text_color=("gray10", "gray90")).pack(side="right")

        # Faktura-knapp
        existing_fak = get_saved_invoice_number(ordrenr)
        btn_text = (f"📄  Vis faktura ({existing_fak})" if existing_fak
                    else "📄  Generer faktura (PDF)")

        self._fak_btn = ctk.CTkButton(
            scroll, text=btn_text, height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=lambda: self._generate_invoice(ordrenr),
        )
        self._fak_btn.pack(fill="x", pady=(4, 0))

        self._fak_status = ctk.CTkLabel(
            scroll, text="", font=ctk.CTkFont(size=11), text_color="gray50"
        )
        self._fak_status.pack(pady=(4, 0))

    # ── Faktura ────────────────────────────────────────────────────────

    def _generate_invoice(self, ordrenr: int):
        self._fak_btn.configure(state="disabled", text="Genererer …")
        self._fak_status.configure(text="")
        threading.Thread(
            target=lambda: self._do_invoice(ordrenr), daemon=True
        ).start()

    def _do_invoice(self, ordrenr: int):
        pdf_path = create_invoice_pdf(ordrenr)
        if pdf_path:
            self.after(0, lambda: self._invoice_done(pdf_path, ordrenr))
        else:
            self.after(0, self._invoice_error)

    def _invoice_done(self, pdf_path: str, ordrenr: int):
        fak_nr = get_saved_invoice_number(ordrenr) or "ukjent"
        self._fak_btn.configure(
            state="normal",
            text=f"📂  Åpne faktura ({fak_nr})",
            command=lambda: self._open_pdf(pdf_path),
        )
        self._fak_status.configure(
            text=f"✓  Lagret: {pdf_path}", text_color="#4caf50"
        )

    def _invoice_error(self):
        self._fak_btn.configure(state="normal", text="📄  Prøv igjen")
        self._fak_status.configure(
            text="✗  Feil. Er ReportLab installert? (pip install reportlab)",
            text_color="#e94560",
        )

    @staticmethod
    def _open_pdf(path: str):
        try:
            if sys.platform == "win32":
                import os
                os.startfile(path)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", path])
            else:
                subprocess.Popen(["xdg-open", path])
        except Exception:
            pass