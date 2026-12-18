import os
from datetime import datetime
import fitz  # PyMuPDF


class PDFManager:
    """Gère l'importation, la validation et l'extraction de texte des PDF."""

    def __init__(self):
        # Liste qui stocke les informations de chaque PDF importé
        self.documents = []

    def formater_taille(self, taille_octets):
        """Convertit une taille en octets vers un format lisible (Ko ou Mo)."""
        if taille_octets < 1024:
            return f"{taille_octets} octets"
        elif taille_octets < 1024 * 1024:
            taille_ko = taille_octets / 1024
            return f"{taille_ko:.1f} Ko"
        else:
            taille_mo = taille_octets / (1024 * 1024)
            return f"{taille_mo:.2f} Mo"

    def verifier_et_lire_infos(self, chemin_fichier):
        """
        Vérifie qu'un fichier est un PDF valide et lit ses informations de base.
        Retourne (True, dictionnaire_infos) si tout va bien,
        ou (False, message_erreur) en cas de problème.
        """
        if not os.path.isfile(chemin_fichier):
            return False, "Le fichier n'existe pas."

        if not chemin_fichier.lower().endswith(".pdf"):
            return False, "Ce fichier n'a pas l'extension .pdf."

        taille_octets = os.path.getsize(chemin_fichier)
        if taille_octets == 0:
            return False, "Le fichier PDF est vide (0 octet)."

        for doc_existant in self.documents:
            if os.path.abspath(doc_existant["chemin"]) == os.path.abspath(chemin_fichier):
                return False, "Ce fichier est déjà présent dans la liste."

        try:
            doc = fitz.open(chemin_fichier)
        except Exception as erreur:
            return False, f"Fichier PDF invalide ou endommagé ({erreur})."

        try:
            if doc.needs_pass:
                return False, "Ce document PDF est protégé par un mot de passe."

            nb_pages = len(doc)
            if nb_pages == 0:
                return False, "Ce document PDF ne contient aucune page."

            contient_texte = False
            for page in doc:
                if page.get_text("text").strip() != "":
                    contient_texte = True
                    break

            if contient_texte:
                type_pdf = "Texte sélectionnable"
            else:
                type_pdf = "Numérisé (sans texte)"

        except Exception as erreur:
            return False, f"Erreur lors de la lecture du PDF ({erreur})."
        finally:
            doc.close()

        infos = {
            "nom": os.path.basename(chemin_fichier),
            "chemin": os.path.abspath(chemin_fichier),
            "taille_octets": taille_octets,
            "taille": self.formater_taille(taille_octets),
            "nb_pages": nb_pages,
            "date_import": datetime.now().strftime("%d/%m/%Y %H:%M"),
            "type_pdf": type_pdf,
        }
        return True, infos

    def importer_fichiers(self, liste_chemins):
        """
        Importe plusieurs fichiers PDF.
        Retourne (nombre_ajoutes, liste_erreurs).
        """
        ajoutes = 0
        erreurs = []

        for chemin in liste_chemins:
            valide, resultat = self.verifier_et_lire_infos(chemin)
            if valide:
                self.documents.append(resultat)
                ajoutes += 1
            else:
                nom_fichier = os.path.basename(chemin)
                erreurs.append(f"{nom_fichier} : {resultat}")

        return ajoutes, erreurs

    def supprimer_document(self, index):
        """Supprime un document de la liste à partir de son numéro de ligne."""
        if 0 <= index < len(self.documents):
            return self.documents.pop(index)
        return None

    def obtenir_document(self, index):
        """Retourne les informations d'un document selon son numéro de ligne."""
        if 0 <= index < len(self.documents):
            return self.documents[index]
        return None

    def extraire_texte_pages(self, chemin_fichier, callback_progression=None):
        """
        Extrait le texte de chaque page d'un fichier PDF.
        Retourne (True, liste_pages) ou (False, message_erreur).
        Chaque élément de liste_pages est un dictionnaire :
        {"numero": int, "texte": str, "exploitable": bool}
        """
        try:
            doc = fitz.open(chemin_fichier)
        except Exception as erreur:
            return False, f"Impossible d'ouvrir le PDF : {erreur}"

        pages_extraites = []
        try:
            if doc.needs_pass:
                return False, "Ce PDF est protégé par un mot de passe."

            total_pages = len(doc)
            for index, page in enumerate(doc):
                # "text" conserve la structure des lignes et paragraphes de la page
                texte_page = page.get_text("text")
                est_exploitable = texte_page.strip() != ""

                pages_extraites.append(
                    {
                        "numero": index + 1,
                        "texte": texte_page,
                        "exploitable": est_exploitable,
                    }
                )

                # Mettre à jour la barre de progression si une fonction est fournie
                if callback_progression is not None:
                    callback_progression(index + 1, total_pages)

        except Exception as erreur:
            return False, f"Erreur pendant l'extraction du texte : {erreur}"
        finally:
            doc.close()

        return True, pages_extraites

    def exporter_texte_txt(self, pages_extraites, chemin_sortie):
        """
        Enregistre le texte de toutes les pages dans un fichier .txt.
        Retourne (True, "") ou (False, message_erreur).
        """
        try:
            with open(chemin_sortie, "w", encoding="utf-8") as fichier:
                for page in pages_extraites:
                    fichier.write(f"===== PAGE {page['numero']} =====\n")
                    if page["exploitable"]:
                        fichier.write(page["texte"].strip() + "\n\n")
                    else:
                        fichier.write("[Aucun texte exploitable sur cette page]\n\n")
            return True, ""
        except Exception as erreur:
            return False, f"Impossible d'enregistrer le fichier TXT : {erreur}"