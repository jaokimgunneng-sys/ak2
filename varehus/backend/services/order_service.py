"""Servicefunksjoner for ordre og faktura.

Denne filen håndterer:
- liste over alle ordrer
- detaljer for valgt ordre
- beregning av subtotal, MVA og totalsum
- generering av unikt fakturanummer
- lagring av fakturanummer i databasen
- generering av PDF-faktura
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
import random

from backend.db import fetch_all, fetch_one, execute_query
from backend.config import FAKTURA_MAPPE, MVA_SATS

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas as rl_canvas
    from reportlab.platypus import Table, TableStyle
    REPORTLAB_OK = True
except ImportError:
    REPORTLAB_OK = False
    A4 = None
    rl_canvas = None


def validate_order_number(ordrenr) -> tuple[bool, str]:
    """Sjekker at ordrenummer er et gyldig positivt heltall."""
    if not isinstance(ordrenr, int) or ordrenr <= 0:
        return False, "Ordrenummer må være et positivt heltall."
    return True, ""


def get_all_orders() -> list[dict]:
    """Henter en enkel oversikt over alle ordrer."""
    query = """
        SELECT o.OrdreNr, o.OrdreDato, o.SendtDato, o.BetaltDato,
               o.KNr, k.Fornavn, k.Etternavn,
               o.FakturaNr
        FROM ordre o
        JOIN kunde k ON o.KNr = k.KNr
        ORDER BY o.OrdreDato DESC, o.OrdreNr DESC
        LIMIT 200
    """
    return fetch_all(query)


def get_order_details(ordrenr: int) -> list[dict]:
    """Henter ordrelinjer og kundeinformasjon for én bestemt ordre."""
    is_valid, _ = validate_order_number(ordrenr)
    if not is_valid:
        return []

    query = """
        SELECT
            o.OrdreNr,
            o.OrdreDato,
            o.SendtDato,
            o.BetaltDato,
            k.KNr,
            k.Fornavn,
            k.Etternavn,
            k.Adresse,
            k.PostNr,
            p.Poststed,
            ol.VNr,
            v.Betegnelse,
            ol.Antall,
            ol.PrisPrEnhet,
            (ol.Antall * ol.PrisPrEnhet) AS LinjeTotal
        FROM ordre o
        JOIN kunde k ON o.KNr = k.KNr
        LEFT JOIN poststed p ON k.PostNr = p.PostNr
        JOIN ordrelinje ol ON o.OrdreNr = ol.OrdreNr
        JOIN vare v ON ol.VNr = v.VNr
        WHERE o.OrdreNr = %s
        ORDER BY v.Betegnelse
    """
    return fetch_all(query, (ordrenr,))


def get_order_summary(ordrenr: int) -> dict | None:
    """Returnerer en samlet struktur for GUI/API.

    Pakker ordrelinjer og summer i ett objekt.
    """
    order_lines = get_order_details(ordrenr)
    if not order_lines:
        return None

    totals = calculate_order_totals(order_lines)
    first_row = order_lines[0]

    return {
        "order_info": {
            "OrdreNr": first_row["OrdreNr"],
            "OrdreDato": first_row["OrdreDato"],
            "SendtDato": first_row["SendtDato"],
            "BetaltDato": first_row["BetaltDato"],
        },
        "customer_info": {
            "KNr": first_row["KNr"],
            "Fornavn": first_row["Fornavn"],
            "Etternavn": first_row["Etternavn"],
            "Adresse": first_row["Adresse"],
            "PostNr": first_row["PostNr"],
            "Poststed": first_row.get("Poststed", ""),
        },
        "lines": order_lines,
        "totals": totals,
    }


def calculate_order_totals(order_lines: list[dict]) -> dict:
    """Beregner subtotal, MVA og totalbeløp for en ordre."""
    subtotal = sum(Decimal(str(line["LinjeTotal"])) for line in order_lines)
    mva = (subtotal * Decimal(str(MVA_SATS))).quantize(Decimal("0.01"))
    total = (subtotal + mva).quantize(Decimal("0.01"))
    return {
        "subtotal": float(subtotal),
        "mva": float(mva),
        "total": float(total),
    }


def generate_invoice_number() -> str:
    """Lager et fakturanummer som er svært lite sannsynlig å kollidere."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_part = random.randint(1000, 9999)
    return f"FAK-{timestamp}-{random_part}"


def save_invoice_number(ordrenr: int, fakturanr: str) -> bool:
    """Lagrer fakturanummer på ordren.

    Krever at tabellen ordre har kolonnen FakturaNr med UNIQUE-begrensning.
    """
    is_valid, _ = validate_order_number(ordrenr)
    if not is_valid or not fakturanr:
        return False

    query = """
        UPDATE ordre
        SET FakturaNr = %s
        WHERE OrdreNr = %s
    """
    return execute_query(query, (fakturanr, ordrenr))


def get_saved_invoice_number(ordrenr: int) -> str | None:
    """Henter lagret fakturanummer hvis ordren allerede har fått ett."""
    is_valid, _ = validate_order_number(ordrenr)
    if not is_valid:
        return None

    query = "SELECT FakturaNr FROM ordre WHERE OrdreNr = %s"
    row = fetch_one(query, (ordrenr,))
    return row["FakturaNr"] if row and row.get("FakturaNr") else None


def create_invoice_pdf(ordrenr: int) -> str | None:
    """Genererer PDF-faktura for en ordre.

    Returnerer stien til PDF-filen ved suksess, ellers None.
    """
    if not REPORTLAB_OK:
        print("ReportLab er ikke installert. Kjør: pip install reportlab")
        return None

    summary = get_order_summary(ordrenr)
    if not summary:
        return None

    # Gjenbruk eksisterende fakturanummer eller generer nytt
    fakturanr = get_saved_invoice_number(ordrenr)
    if not fakturanr:
        fakturanr = generate_invoice_number()
        if not save_invoice_number(ordrenr, fakturanr):
            return None

    FAKTURA_MAPPE.mkdir(parents=True, exist_ok=True)
    pdf_path = FAKTURA_MAPPE / f"faktura_{fakturanr}.pdf"

    c = rl_canvas.Canvas(str(pdf_path), pagesize=A4)
    width, height = A4

    # ── Farger og konstanter ─────────────────────────────────────────
    DARK   = colors.HexColor("#1a1a2e")
    ACCENT = colors.HexColor("#16213e")
    BLUE   = colors.HexColor("#0f3460")
    GOLD   = colors.HexColor("#3974bc")
    LIGHT  = colors.HexColor("#f8f9fa")
    GRAY   = colors.HexColor("#6c757d")

    margin = 20 * mm

    # ── Header-boks ──────────────────────────────────────────────────
    c.setFillColor(DARK)
    c.rect(0, height - 55 * mm, width, 55 * mm, fill=1, stroke=0)

    c.setFillColor(GOLD)
    c.rect(0, height - 58 * mm, width, 4 * mm, fill=1, stroke=0)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 28)
    c.drawString(margin, height - 28 * mm, "FAKTURA")

    c.setFont("Helvetica", 10)
    c.setFillColor(GOLD)
    c.drawString(margin, height - 38 * mm, f"Nr: {fakturanr}")

    # Ordreinfo øverst til høyre
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 9)
    right_x = width - margin - 60 * mm
    c.drawString(right_x, height - 22 * mm, "ORDRENUMMER")
    c.setFont("Helvetica", 11)
    c.drawString(right_x, height - 29 * mm, str(summary["order_info"]["OrdreNr"]))

    c.setFont("Helvetica-Bold", 9)
    c.drawString(right_x, height - 37 * mm, "ORDREDATO")
    c.setFont("Helvetica", 11)
    ordredato = summary["order_info"]["OrdreDato"]
    if hasattr(ordredato, "strftime"):
        ordredato = ordredato.strftime("%d.%m.%Y")
    c.drawString(right_x, height - 44 * mm, str(ordredato))

    # ── Kunde-seksjon ────────────────────────────────────────────────
    y = height - 70 * mm
    c.setFillColor(DARK)
    c.setFont("Helvetica-Bold", 9)
    c.drawString(margin, y, "FAKTURERES TIL")

    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 12)
    customer = summary["customer_info"]
    y -= 7 * mm
    c.drawString(margin, y, f"{customer['Fornavn']} {customer['Etternavn']}")
    c.setFont("Helvetica", 10)
    y -= 5 * mm
    c.drawString(margin, y, customer["Adresse"])
    y -= 5 * mm
    poststed = customer.get("Poststed") or ""
    c.drawString(margin, y, f"{customer['PostNr']} {poststed}")
    c.setFont("Helvetica", 9)
    c.setFillColor(colors.black)
    y -= 5 * mm
    c.drawString(margin, y, f"Kundenr: {customer['KNr']}")

    # ── Tabell-overskrift ────────────────────────────────────────────
    y -= 12 * mm
    c.setFillColor(BLUE)
    c.rect(margin, y - 2 * mm, width - 2 * margin, 8 * mm, fill=1, stroke=0)

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 9)
    col_vnr   = margin + 2 * mm
    col_navn  = margin + 22 * mm
    col_antall = width - margin - 60 * mm
    col_pris  = width - margin - 38 * mm
    col_sum   = width - margin - 18 * mm

    c.drawString(col_vnr,   y + 1.5 * mm, "VNR")
    c.drawString(col_navn,  y + 1.5 * mm, "BETEGNELSE")
    c.drawString(col_antall, y + 1.5 * mm, "ANT")
    c.drawString(col_pris,  y + 1.5 * mm, "PRIS/ENH")
    c.drawString(col_sum,   y + 1.5 * mm, "LINJESUM")

    # ── Ordrelinjer ──────────────────────────────────────────────────
    y -= 10 * mm
    c.setFont("Helvetica", 9)
    row_height = 7 * mm
    odd = True

    for line in summary["lines"]:
        if y < 60 * mm:
            c.showPage()
            y = height - 30 * mm
            c.setFont("Helvetica", 9)

        if odd:
            c.setFillColor(colors.HexColor("#f0f4f8"))
            c.rect(margin, y - 2 * mm, width - 2 * margin, row_height, fill=1, stroke=0)
        odd = not odd

        c.setFillColor(colors.black)
        c.drawString(col_vnr,   y + 1.5 * mm, str(line["VNr"]))
        betegnelse = str(line["Betegnelse"])[:35]
        c.drawString(col_navn,  y + 1.5 * mm, betegnelse)
        c.drawRightString(col_antall + 12 * mm, y + 1.5 * mm, str(line["Antall"]))
        c.drawRightString(col_pris + 16 * mm,   y + 1.5 * mm, f"{float(line['PrisPrEnhet']):.2f}")
        c.drawRightString(col_sum  + 16 * mm,   y + 1.5 * mm, f"{float(line['LinjeTotal']):.2f}")
        y -= row_height

    # ── Totalsum-boks ────────────────────────────────────────────────
    y -= 6 * mm
    totals = summary["totals"]
    box_x = width - margin - 75 * mm
    box_w = 75 * mm

    c.setFillColor(colors.HexColor("#f8f9fa"))
    c.rect(box_x, y - 22 * mm, box_w, 28 * mm, fill=1, stroke=0)

    c.setFillColor(colors.black)
    c.setFont("Helvetica", 10)
    c.drawString(box_x + 3 * mm, y + 1.5 * mm, "Subtotal (eks. MVA):")
    c.drawRightString(box_x + box_w - 3 * mm, y + 1.5 * mm,
                      f"{totals['subtotal']:.2f} kr")

    y -= 7 * mm
    c.drawString(box_x + 3 * mm, y + 1.5 * mm,
                 f"MVA ({int(MVA_SATS * 100)} %):")
    c.drawRightString(box_x + box_w - 3 * mm, y + 1.5 * mm,
                      f"{totals['mva']:.2f} kr")

    y -= 8 * mm
    c.setFillColor(GOLD)
    c.rect(box_x, y - 2 * mm, box_w, 9 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(box_x + 3 * mm, y + 1.5 * mm, "TOTALT:")
    c.drawRightString(box_x + box_w - 3 * mm, y + 1.5 * mm,
                      f"{totals['total']:.2f} kr")

    # ── Bunntekst ────────────────────────────────────────────────────
    c.setFillColor(GOLD)
    c.rect(0, 10 * mm, width, 1 * mm, fill=1, stroke=0)
    c.setFillColor(GRAY)
    c.setFont("Helvetica", 8)
    c.drawCentredString(width / 2, 6 * mm,
                        f"Fakturanummer: {fakturanr}  |  Generert: "
                        f"{datetime.now().strftime('%d.%m.%Y %H:%M')}")

    c.save()
    return str(pdf_path)
