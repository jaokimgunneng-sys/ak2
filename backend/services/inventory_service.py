"""Servicefunksjoner for varelageret."""

from backend.db import fetch_all, fetch_one


def validate_product_number(vnr) -> tuple[bool, str]:
    """Sjekker at varenummer ser gyldig ut.

    I databasen er VNr definert som CHAR(5).
    """
    if not isinstance(vnr, str):
        return False, "Varenummer må være tekst."
    if len(vnr.strip()) != 5:
        return False, "Varenummer må være nøyaktig 5 tegn."
    return True, ""


def get_all_products() -> list[dict]:
    """Henter varer som skal vises i lageroversikten."""
    query = """
        SELECT v.VNr, v.Betegnelse, v.Antall, v.Pris, k.Navn AS Kategori
        FROM vare v
        LEFT JOIN kategori k ON v.KatNr = k.KatNr
        ORDER BY v.VNr
    """
    return fetch_all(query)


def get_product_by_id(vnr: str) -> dict | None:
    """Henter detaljert informasjon om én vare."""
    is_valid, _ = validate_product_number(vnr)
    if not is_valid:
        return None

    query = """
        SELECT v.VNr, v.Betegnelse, v.Antall, v.Pris, v.KatNr, v.Hylle,
               k.Navn AS Kategori
        FROM vare v
        LEFT JOIN kategori k ON v.KatNr = k.KatNr
        WHERE v.VNr = %s
    """
    return fetch_one(query, (vnr.strip(),))
