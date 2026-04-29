"""Inngangspunkt for varehus-GUI-applikasjonen.

Kjøres med:
    python app_gui.py

Sørger for at rotkatalogen er i sys.path slik at
alle relative importer (backend.*, gui.*) fungerer.
"""

import sys
from pathlib import Path

# Legg til prosjektmappen i sys.path slik at
# "from backend.x import y" fungerer uansett fra hvilken
# katalog man starter scriptet.
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import customtkinter as ctk
from gui.main_window import MainWindow

# Utseende-innstillinger for customtkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

if __name__ == "__main__":
    app = MainWindow()
    app.mainloop()
