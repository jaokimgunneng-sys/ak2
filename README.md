# Varehus- og ordresystem

Lager- og ordresystem koblet til MySQL-databasen `varehusdb`.  
Bygget med **customtkinter** (GUI) og **Flask** (REST API).

---

## Mappestruktur

```
varehus/
├── backend/
│   ├── config.py               # DB-konfig, MVA-sats, API-port
│   ├── db.py                   # Felles databasefunksjoner
│   └── services/
│       ├── customer_service.py # Kunder (stored procedure + CRUD)
│       ├── inventory_service.py# Varelager
│       └── order_service.py    # Ordrer + PDF-faktura
├── gui/
│   ├── main_window.py          # Hovedvindu med sidebar
│   ├── home_view.py            # Velkomstskjerm
│   ├── inventory_view.py       # Varelagervisning
│   ├── orders_view.py          # Ordrevisning + faktura
│   └── customers_view.py       # Kundevisning + administrasjon
├── app_gui.py                  # Start GUI-appen her
├── api_server.py               # Start REST API-server her
├── stored_procedures.sql       # Kjør i MySQL én gang
└── requirements.txt
```

---

## Installasjon

### 1. Python-pakker

```bash
pip install -r requirements.txt
```

### 2. MySQL-database

Importer databasen:
```bash
mysql -u root -p < varehusdb.sql
```

Legg til fakturanummer-kolonnen (hvis den mangler):
```sql
ALTER TABLE ordre ADD FakturaNr VARCHAR(30) UNIQUE;
```

Opprett stored procedure:
```bash
mysql -u root -p varehusdb < stored_procedures.sql
```

### 3. Konfigurasjon

Åpne `backend/config.py` og oppdater passord hvis nødvendig:
```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "DittPassord",
    "database": "varehusdb",
}
```

---

## Kjøring

### GUI-applikasjonen

```bash
python app_gui.py
```

### REST API-server (for nettleser-visning)

```bash
python api_server.py
```

Åpne deretter i nettleser:
- `http://localhost:5000/` – API-oversikt
- `http://localhost:5000/inventory` – Varelager (JSON)
- `http://localhost:5000/orders` – Alle ordrer
- `http://localhost:5000/customers` – Alle kunder

---

## Funksjoner

| Funksjon | Beskrivelse |
|---|---|
| Varelager | Viser VNr, navn, antall, pris og kategori. Søkefelt. |
| Ordrer | Liste over alle ordrer. Klikk for å se detaljer med kunde, varelinjer, MVA og totalsum. |
| PDF-faktura | Genererer profesjonell faktura-PDF. Fakturanummer lagres i DB med UNIQUE-begrensning. |
| Kunder | Hentes via `GetAllCustomers` stored procedure. Legg til og slett kunder med validering. |
| REST API | Flask-server som eksponerer data via HTTP til nettleser. |

---

## Sikkerhet

- **SQL-injection**: Alle spørringer bruker parameteriserte verdier (`%s`).
- **Validering**: Alle inndata sjekkes (type, lengde, format) før databaseoperasjon.
- **Feilhåndtering**: try/except rundt alle databasekall – appen krasjer ikke.
- **Stored procedure**: `GetAllCustomers` brukes for kundehenting som påkrevd.
- **Unike fakturanummer**: `UNIQUE`-begrensning i DB hindrer duplikater.

---

## Valg av GUI-rammeverk

Vi valgte **customtkinter** fordi:
- Moderne, mørkt design uten ekstra konfigurasjon
- Bygger direkte på tkinter (standard Python-bibliotek)
- Enkel å installere og distribuere
- God støtte for scrollbare lister, knapper og skjemaer
