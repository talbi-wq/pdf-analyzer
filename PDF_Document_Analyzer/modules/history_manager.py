import json
import os
from datetime import datetime


class HistoryManager:
    """Gère la sauvegarde et le chargement de l'historique dans un fichier JSON."""

    def __init__(self, chemin_fichier_json):
        self.chemin_fichier = chemin_fichier_json
        self.historique = []
        self.charger_historique()

    def charger_historique(self):
        """Charge l'historique depuis data/history.json s'il existe."""
        dossier = os.path.dirname(self.chemin_fichier)
        if dossier:
            os.makedirs(dossier, exist_ok=True)

        if not os.path.exists(self.chemin_fichier):
            self.historique = []
            return

        try:
            with open(self.chemin_fichier, "r", encoding="utf-8") as fichier:
                donnees = json.load(fichier)
                if isinstance(donnees, list):
                    self.historique = donnees
                else:
                    self.historique = []
        except Exception:
            # Si le fichier est vide ou corrompu, on repart proprement
            self.historique = []

    def sauvegarder_historique(self):
        """Enregistre la liste d'historique dans le fichier JSON."""
        try:
            dossier = os.path.dirname(self.chemin_fichier)
            if dossier:
                os.makedirs(dossier, exist_ok=True)

            with open(self.chemin_fichier, "w", encoding="utf-8") as fichier:
                json.dump(self.historique, fichier, indent=4, ensure_ascii=False)
            return True
        except Exception:
            return False

    def ajouter_entree(self, doc, stats, linguistique):
        """Ajoute une nouvelle analyse en haut de l'historique et sauvegarde."""
        langue = "Inconnue"
        if linguistique is not None:
            langue = linguistique.get("langue_nom", "Inconnue")

        nb_mots = 0
        nb_caracteres = 0
        if stats is not None:
            nb_mots = stats.get("total_mots", 0)
            nb_caracteres = stats.get("total_caracteres", 0)

        entree = {
            "date": datetime.now().strftime("%d/%m/%Y %H:%M"),
            "nom": doc["nom"],
            "chemin": doc["chemin"],
            "pages": doc["nb_pages"],
            "mots": nb_mots,
            "caracteres": nb_caracteres,
            "langue": langue,
        }

        # Insérer en position 0 pour afficher les plus récentes en premier
        self.historique.insert(0, entree)
        self.sauvegarder_historique()

    def supprimer_entree(self, index):
        """Supprime une entrée de l'historique et sauvegarde."""
        if 0 <= index < len(self.historique):
            self.historique.pop(index)
            self.sauvegarder_historique()
            return True
        return False

    def vider_historique(self):
        """Efface tout l'historique et sauvegarde."""
        self.historique = []
        self.sauvegarder_historique()