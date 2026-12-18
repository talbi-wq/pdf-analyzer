# PDF Analyzer — Analyse de documents PDF

Application de bureau en **Python** (interface créée avec **Qt Designer**) qui permet d'importer des fichiers PDF, d'en extraire le texte, de le rechercher, de calculer des statistiques, de faire une analyse linguistique, de générer un résumé automatique et d'exporter des rapports.

Projet universitaire réalisé à l'ISET de Tozeur (2ème année DSI).

## Fonctionnalités

L'application est organisée en onglets :

- **Documents PDF** : import de plusieurs fichiers, vérification (fichier valide, non vide, sans mot de passe, texte sélectionnable ou numérisé) et suppression.
- **Extraction du texte** : lecture page par page, barre de progression, export en `.txt`.
- **Recherche** : recherche d'un mot ou d'une expression avec surlignage et nombre d'occurrences par page.
- **Statistiques** : nombre de pages, de mots, de caractères, de paragraphes, moyenne de mots par page, mots les plus fréquents, graphiques Matplotlib.
- **Analyse linguistique** : détection de la langue (français, anglais, espagnol, allemand), mots-clés sans mots vides, phrases clés.
- **Résumé automatique** : résumé par extraction des phrases les plus importantes.
- **Rapports et historique** : aperçu du rapport, export **Excel** (`.xlsx`) et **PDF**, historique des analyses sauvegardé en JSON.

## Technologies

| Rôle | Bibliothèque |
|---|---|
| Interface graphique | PySide6 (fichier `.ui` chargé avec `QUiLoader`) |
| Lecture des PDF | PyMuPDF |
| Données et statistiques | pandas, NumPy |
| Graphiques | Matplotlib |
| Traitement du langage | NLTK |
| Export Excel / PDF | openpyxl, ReportLab |

## Structure du projet

```
.
├── main.py                  # Fenêtre principale et connexion des boutons
├── ui/
│   └── main_window.ui       # Interface créée avec Qt Designer
├── modules/
│   ├── pdf_manager.py       # Import, validation et extraction du texte
│   ├── text_analyzer.py     # Statistiques et analyse linguistique
│   ├── search_engine.py     # Recherche et surlignage
│   ├── summarizer.py        # Résumé automatique
│   ├── report_manager.py    # Rapports, export Excel et PDF
│   └── history_manager.py   # Historique (JSON)
├── data/                    # history.json est créé automatiquement
├── requirements.txt
└── test_installation.py     # Vérifie les bibliothèques et télécharge les données NLTK
```

## Installation et lancement


```bash
# 1. Installer les dépendances
pip install -r requirements.txt

# 2. Vérifier l'installation et télécharger les données NLTK
python test_installation.py

# 3. Lancer l'application
python main.py
```

Python 3.10 ou plus récent est recommandé.

## Comment ça marche

- **Résumé** : chaque mot utile (hors mots vides) reçoit un poids selon sa fréquence ; chaque phrase est notée par la somme des poids de ses mots ; les meilleures phrases sont gardées dans l'ordre du document.
- **Langue** : la langue retenue est celle dont les mots vides apparaissent le plus dans le texte.

## Limites connues

- Les PDF numérisés (images sans texte) ne sont pas lus : il n'y a pas d'OCR.
- L'export PDF utilise la police standard Helvetica : certains caractères spéciaux sont remplacés.
- La détection de langue est simple et peut se tromper sur de très courts textes.

## Auteur

Med Ayoub Taleb — ISET de Tozeur, 2ème DSI
