# Script de vérification des bibliothèques pour le Mini-projet 10
# Ce fichier teste si Python arrive à importer chaque outil.

print("=== Vérification des bibliothèques ===")

try:
    import PySide6
    print("[OK] PySide6 est bien installé.")
except ImportError:
    print("[ERREUR] PySide6 n'est pas installé.")

try:
    import fitz  # C'est le nom utilisé par PyMuPDF dans Python
    print("[OK] PyMuPDF (fitz) est bien installé.")
except ImportError:
    print("[ERREUR] PyMuPDF n'est pas installé.")

try:
    import pandas
    print("[OK] Pandas est bien installé.")
except ImportError:
    print("[ERREUR] Pandas n'est pas installé.")

try:
    import openpyxl
    print("[OK] OpenPyXL (pour Excel) est bien installé.")
except ImportError:
    print("[ERREUR] OpenPyXL n'est pas installé.")

try:
    import numpy
    print("[OK] NumPy est bien installé.")
except ImportError:
    print("[ERREUR] NumPy n'est pas installé.")

try:
    import matplotlib
    print("[OK] Matplotlib est bien installé.")
except ImportError:
    print("[ERREUR] Matplotlib n'est pas installé.")

try:
    import reportlab
    print("[OK] ReportLab est bien installé.")
except ImportError:
    print("[ERREUR] ReportLab n'est pas installé.")

try:
    import nltk
    print("[OK] NLTK est bien installé.")
    print("Téléchargement des données NLTK (mots vides et découpage)...")
    nltk.download("stopwords")
    nltk.download("punkt")
    nltk.download("punkt_tab")
    print("[OK] Données NLTK prêtes !")
except ImportError:
    print("[ERREUR] NLTK n'est pas installé.")

print("=== Vérification terminée ===")