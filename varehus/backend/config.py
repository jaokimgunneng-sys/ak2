"""Konfigurasjon for backend-delen av varehusprosjektet.

Denne filen skal kun inneholde konstanter og innstillinger.
Ingen SQL-logikk eller GUI-kode skal ligge her.
"""

from pathlib import Path

# Innstillinger for tilkobling til MySQL-databasen.
# Bytt brukernavn/passord hvis gruppa bruker noe annet lokalt.
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "freebandzforever56",
    "database": "varehusdb",
}

# MVA-sats som brukes ved fakturaberegning.
MVA_SATS = 0.25

# Mappe der genererte PDF-fakturaer lagres.
FAKTURA_MAPPE = Path("invoices")

# API-serverinnstillinger
API_HOST = "0.0.0.0"
API_PORT = 5000
