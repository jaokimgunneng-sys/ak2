"""Felles databasefunksjoner for backend.

All kontakt med databasen skal helst gå via denne filen.
Det gjør koden enklere å vedlikeholde og reduserer duplisering.
"""

from __future__ import annotations

import mysql.connector
from mysql.connector import Error
from backend.config import DB_CONFIG


def get_connection():
    """Oppretter og returnerer en ny databasekobling.

    Returnerer None hvis tilkoblingen feiler.
    """
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Error as e:
        print(f"Databasefeil: {e}")
        return None


def fetch_all(query: str, params=None) -> list[dict]:
    """Kjører en SELECT-spørring og returnerer alle rader.

    Spørringen bruker parameteriserte verdier for å hindre SQL-injection.
    """
    conn = get_connection()
    if not conn:
        return []

    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        return cursor.fetchall()
    except Error as e:
        print(f"Feil ved henting av data: {e}")
        return []
    finally:
        if cursor is not None:
            cursor.close()
        if conn.is_connected():
            conn.close()


def fetch_one(query: str, params=None) -> dict | None:
    """Kjører en SELECT-spørring og returnerer én rad."""
    conn = get_connection()
    if not conn:
        return None

    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params or ())
        return cursor.fetchone()
    except Error as e:
        print(f"Feil ved henting av data: {e}")
        return None
    finally:
        if cursor is not None:
            cursor.close()
        if conn.is_connected():
            conn.close()


def execute_query(query: str, params=None) -> bool:
    """Kjører INSERT, UPDATE eller DELETE.

    Returnerer True ved suksess og False ved feil.
    """
    conn = get_connection()
    if not conn:
        return False

    cursor = None
    try:
        cursor = conn.cursor()
        cursor.execute(query, params or ())
        conn.commit()
        return True
    except Error as e:
        conn.rollback()
        print(f"Feil ved oppdatering: {e}")
        return False
    finally:
        if cursor is not None:
            cursor.close()
        if conn.is_connected():
            conn.close()


def call_procedure(proc_name: str, args=None) -> list[dict]:
    """Kaller en stored procedure og returnerer resultatene.

    Brukes blant annet for å hente alle kunder via GetAllCustomers.
    """
    conn = get_connection()
    if not conn:
        return []

    cursor = None
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.callproc(proc_name, args or [])

        results = []
        for result in cursor.stored_results():
            results.extend(result.fetchall())
        return results
    except Error as e:
        print(f"Feil ved stored procedure: {e}")
        return []
    finally:
        if cursor is not None:
            cursor.close()
        if conn.is_connected():
            conn.close()
