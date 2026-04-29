"""Servicefunksjoner for tabellen kunde.

Denne filen inneholder backend-logikk for å hente, legge til og slette kunder.
Henting bruker Stored Procedure som påkrevd i oppgaven.
"""

from backend.db import call_procedure, execute_query, fetch_one


def validate_customer_data(
    knr: int,
    fornavn: str,
    etternavn: str,
    adresse: str,
    postnr: str,
) -> tuple[bool, str]:
    """Validerer kundeinformasjon før databasen oppdateres."""
    if not isinstance(knr, int) or knr <= 0:
        return False, "Kundenummer må være et positivt heltall."
    if not fornavn or len(fornavn.strip()) < 2:
        return False, "Fornavn må inneholde minst 2 tegn."
    if not etternavn or len(etternavn.strip()) < 2:
        return False, "Etternavn må inneholde minst 2 tegn."
    if not adresse or len(adresse.strip()) < 5:
        return False, "Adresse må inneholde minst 5 tegn."
    if not isinstance(postnr, str) or len(postnr) != 4 or not postnr.isdigit():
        return False, "Postnummer må være en streng på 4 siffer."
    return True, ""


def get_all_customers() -> list[dict]:
    """Henter alle kunder ved hjelp av stored procedure.

    Oppgaven krever at akkurat denne delen bruker stored procedures.
    """
    return call_procedure("GetAllCustomers")


def get_customer_by_id(knr: int) -> dict | None:
    """Henter én kunde basert på kundenummer."""
    if not isinstance(knr, int) or knr <= 0:
        return None
    query = "SELECT KNr, Fornavn, Etternavn, Adresse, PostNr FROM kunde WHERE KNr = %s"
    return fetch_one(query, (knr,))


def add_customer(
    knr: int,
    fornavn: str,
    etternavn: str,
    adresse: str,
    postnr: str,
) -> tuple[bool, str]:
    """Legger til en ny kunde etter validering av inndata."""
    is_valid, message = validate_customer_data(knr, fornavn, etternavn, adresse, postnr)
    if not is_valid:
        return False, message

    # Sjekk om postnummer finnes i poststed-tabellen
    from backend.db import fetch_one as _fetch_one
    row = _fetch_one("SELECT PostNr FROM poststed WHERE PostNr = %s", (postnr,))
    if not row:
        return False, f"Postnummer {postnr} finnes ikke i systemet."

    # Sjekk om kundenummer allerede er i bruk
    existing = get_customer_by_id(knr)
    if existing:
        return False, f"Kundenummer {knr} er allerede i bruk."

    query = """
        INSERT INTO kunde (KNr, Fornavn, Etternavn, Adresse, PostNr)
        VALUES (%s, %s, %s, %s, %s)
    """
    success = execute_query(
        query,
        (knr, fornavn.strip(), etternavn.strip(), adresse.strip(), postnr),
    )
    if success:
        return True, "Kunde lagt til."
    return False, "Kunne ikke legge til kunde. Kontroller at postnummeret finnes."


def delete_customer(knr: int) -> tuple[bool, str]:
    """Sletter en kunde basert på kundenummer."""
    if not isinstance(knr, int) or knr <= 0:
        return False, "Kundenummer må være et positivt heltall."

    # Sjekk om kunden har tilknyttede ordrer
    from backend.db import fetch_one as _fetch_one
    row = _fetch_one("SELECT COUNT(*) AS antall FROM ordre WHERE KNr = %s", (knr,))
    if row and row.get("antall", 0) > 0:
        return False, "Kan ikke slette kunden – kunden har registrerte ordrer."

    query = "DELETE FROM kunde WHERE KNr = %s"
    success = execute_query(query, (knr,))
    if success:
        return True, "Kunde slettet."
    return False, "Kunne ikke slette kunde."
