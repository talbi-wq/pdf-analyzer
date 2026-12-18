import os
import sys
from PySide6.QtCore import QFile
from PySide6.QtUiTools import QUiLoader
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHeaderView,
    QMessageBox,
    QTableWidget,
    QTableWidgetItem,
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from modules.history_manager import HistoryManager
from modules.pdf_manager import PDFManager
from modules.report_manager import ReportManager
from modules.search_engine import SearchEngine
from modules.summarizer import Summarizer
from modules.text_analyzer import TextAnalyzer


class PDFAnalyzerApp:
    """Classe principale qui gère la fenêtre de l'application."""

    def __init__(self):
        self.dossier_projet = os.path.dirname(os.path.abspath(__file__))
        self.chemin_ui = os.path.join(self.dossier_projet, "ui", "main_window.ui")
        self.chemin_historique = os.path.join(
            self.dossier_projet, "data", "history.json"
        )

        # Gestionnaires et données du document en cours
        self.pdf_manager = PDFManager()
        self.text_analyzer = TextAnalyzer()
        self.search_engine = SearchEngine()
        self.summarizer = Summarizer(self.text_analyzer)
        self.history_manager = HistoryManager(self.chemin_historique)
        self.report_manager = ReportManager()

        self.document_actif = None
        self.pages_extraites = []
        self.texte_complet = ""
        self.resultats_stats = None
        self.resultats_linguistique = None
        self.resume_texte = ""

        # Charger l'interface graphique
        self.ui = self.charger_interface()

        if self.ui is not None:
            self.configurer_tableaux()
            self.initialiser_graphique()
            self.connecter_boutons()
            self.actualiser_tableau_historique()
            self.ui.lbl_statut_global.setText(
                "Application prête. Importez un PDF dans l'onglet 2."
            )

    def charger_interface(self):
        """Charge le fichier .ui créé avec Qt Designer."""
        if not os.path.exists(self.chemin_ui):
            QMessageBox.critical(
                None,
                "Fichier introuvable",
                f"Impossible de trouver le fichier d'interface :\n{self.chemin_ui}",
            )
            return None

        fichier_ui = QFile(self.chemin_ui)
        if not fichier_ui.open(QFile.ReadOnly):
            QMessageBox.critical(
                None,
                "Erreur d'ouverture",
                "Impossible d'ouvrir le fichier main_window.ui.",
            )
            return None

        chargeur = QUiLoader()
        fenetre = chargeur.load(fichier_ui)
        fichier_ui.close()
        return fenetre

    def configurer_tableaux(self):
        """Rend les tableaux propres et non modifiables directement à la main."""
        liste_tableaux = [
            self.ui.table_documents,
            self.ui.table_stats_generales,
            self.ui.table_mots_frequents,
            self.ui.table_mots_par_page,
            self.ui.table_mots_cles,
            self.ui.table_historique,
        ]

        for tableau in liste_tableaux:
            tableau.setEditTriggers(QTableWidget.NoEditTriggers)
            tableau.setSelectionBehavior(QTableWidget.SelectRows)
            tableau.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

    def initialiser_graphique(self):
        """Prépare la zone Matplotlib à l'intérieur de l'onglet Statistiques."""
        self.figure = Figure(figsize=(6, 3.5), dpi=100)
        self.canvas = FigureCanvas(self.figure)
        self.ui.layout_graphique.addWidget(self.canvas)

    def connecter_boutons(self):
        """Relie tous les boutons de l'interface aux fonctions Python."""
        # Onglet Accueil
        self.ui.btn_accueil_importer.clicked.connect(self.aller_onglet_documents)
        self.ui.btn_accueil_voir_stats.clicked.connect(self.aller_onglet_statistiques)

        # Onglet Documents PDF
        self.ui.btn_importer_pdf.clicked.connect(self.importer_pdfs)
        self.ui.btn_supprimer_doc.clicked.connect(self.supprimer_document_selectionne)
        self.ui.btn_analyser_doc.clicked.connect(self.analyser_document_selectionne)

        # Onglet Extraction du texte
        self.ui.btn_page_prec.clicked.connect(self.page_precedente)
        self.ui.btn_page_suiv.clicked.connect(self.page_suivante)
        self.ui.spin_page.valueChanged.connect(self.afficher_page)
        self.ui.btn_exporter_txt.clicked.connect(self.exporter_texte_txt)

        # Onglet Recherche
        self.ui.btn_rechercher.clicked.connect(self.rechercher_mot)
        self.ui.edit_recherche.returnPressed.connect(self.rechercher_mot)

        # Onglet Statistiques
        self.ui.btn_afficher_graphique.clicked.connect(self.afficher_graphique)
        self.ui.combo_type_graphique.currentIndexChanged.connect(self.afficher_graphique)

        # Onglet Analyse linguistique
        self.ui.btn_lancer_linguistique.clicked.connect(self.lancer_analyse_linguistique)

        # Onglet Résumé automatique
        self.ui.btn_generer_resume.clicked.connect(self.generer_resume)

        # Onglet Rapports et historique
        self.ui.btn_generer_rapport.clicked.connect(self.generer_apercu_rapport)
        self.ui.btn_exporter_excel.clicked.connect(self.exporter_excel)
        self.ui.btn_exporter_pdf.clicked.connect(self.exporter_pdf)
        self.ui.btn_supprimer_historique.clicked.connect(self.supprimer_entree_historique)
        self.ui.btn_vider_historique.clicked.connect(self.vider_historique)

    def aller_onglet_documents(self):
        """Affiche l'onglet 2 (Documents PDF)."""
        self.ui.tab_widget.setCurrentIndex(1)

    def aller_onglet_statistiques(self):
        """Affiche l'onglet 5 (Statistiques)."""
        self.ui.tab_widget.setCurrentIndex(4)

    def mettre_a_jour_progression(self, page_actuelle, total_pages):
        """Met à jour la barre de progression sans bloquer l'interface."""
        if total_pages > 0:
            pourcentage = int((page_actuelle / total_pages) * 100)
            self.ui.progress_bar.setValue(pourcentage)
            self.ui.lbl_statut_global.setText(
                f"Extraction en cours : page {page_actuelle} / {total_pages}..."
            )
            QApplication.processEvents()

    def importer_pdfs(self):
        """Ouvre une fenêtre pour choisir un ou plusieurs fichiers PDF."""
        chemins, _ = QFileDialog.getOpenFileNames(
            self.ui,
            "Importer un ou plusieurs documents PDF",
            self.dossier_projet,
            "Fichiers PDF (*.pdf);;Tous les fichiers (*.*)",
        )

        if not chemins:
            return

        ajoutes, erreurs = self.pdf_manager.importer_fichiers(chemins)
        self.actualiser_tableau_documents()

        total_docs = len(self.pdf_manager.documents)
        self.ui.lbl_statut_import.setText(
            f"{ajoutes} fichier(s) importé(s). Total dans la liste : {total_docs}."
        )
        self.ui.lbl_statut_global.setText(
            f"Importation terminée : {ajoutes} document(s) ajouté(s)."
        )

        if ajoutes > 0 and self.document_actif is None:
            self.ui.table_documents.selectRow(0)
            self.analyser_document_selectionne()

        if erreurs:
            QMessageBox.warning(
                self.ui,
                "Certains fichiers n'ont pas pu être importés",
                "\n".join(erreurs),
            )

    def actualiser_tableau_documents(self):
        """Remplit le tableau avec la liste actuelle des PDF importés."""
        tableau = self.ui.table_documents
        tableau.setRowCount(0)

        for index, doc in enumerate(self.pdf_manager.documents):
            tableau.insertRow(index)
            tableau.setItem(index, 0, QTableWidgetItem(doc["nom"]))
            tableau.setItem(index, 1, QTableWidgetItem(doc["taille"]))
            tableau.setItem(index, 2, QTableWidgetItem(str(doc["nb_pages"])))
            tableau.setItem(index, 3, QTableWidgetItem(doc["date_import"]))
            tableau.setItem(index, 4, QTableWidgetItem(doc["type_pdf"]))
            tableau.setItem(index, 5, QTableWidgetItem(doc["chemin"]))

    def analyser_document_selectionne(self):
        """Extrait le texte et lance toutes les analyses + sauvegarde l'historique."""
        ligne = self.ui.table_documents.currentRow()
        if ligne < 0:
            QMessageBox.information(
                self.ui,
                "Aucune sélection",
                "Veuillez d'abord cliquer sur un document dans le tableau.",
            )
            return

        doc = self.pdf_manager.obtenir_document(ligne)
        if doc is None:
            return

        self.document_actif = doc
        self.ui.progress_bar.setValue(0)

        succes, resultat = self.pdf_manager.extraire_texte_pages(
            doc["chemin"],
            callback_progression=self.mettre_a_jour_progression,
        )

        if not succes:
            self.ui.progress_bar.setValue(0)
            QMessageBox.critical(self.ui, "Erreur d'extraction", resultat)
            return

        self.pages_extraites = resultat
        self.texte_complet = "\n".join(
            p["texte"] for p in self.pages_extraites if p["exploitable"]
        )

        pages_vides = [p["numero"] for p in self.pages_extraites if not p["exploitable"]]

        # Onglet Extraction
        total_pages = len(self.pages_extraites)
        self.ui.spin_page.blockSignals(True)
        self.ui.spin_page.setMinimum(1)
        self.ui.spin_page.setMaximum(total_pages)
        self.ui.spin_page.setValue(1)
        self.ui.spin_page.blockSignals(False)

        self.ui.lbl_total_pages.setText(f"/ {total_pages}")
        self.afficher_page(1)

        # Réinitialiser la recherche précédente
        self.ui.lbl_resultat_recherche.setText("Aucune recherche effectuée.")
        self.ui.txt_resultat_recherche.clear()

        # Statistiques, Linguistique, Résumé et Aperçu du rapport
        self.resultats_stats = self.text_analyzer.analyser_statistiques(
            self.pages_extraites
        )
        self.afficher_statistiques()
        self.lancer_analyse_linguistique(afficher_alerte=False)
        self.generer_resume(afficher_alerte=False)
        self.generer_apercu_rapport(afficher_alerte=False)

        # Enregistrer l'analyse dans data/history.json
        self.history_manager.ajouter_entree(
            doc, self.resultats_stats, self.resultats_linguistique
        )
        self.actualiser_tableau_historique()

        # Onglet Accueil
        self.ui.lbl_doc_actif.setText(f"Document actif : {doc['nom']}")
        self.ui.lbl_stat_rapide_pages.setText(f"Nombre de pages : {total_pages}")
        self.ui.lbl_stat_rapide_mots.setText(
            f"Nombre total de mots : {self.resultats_stats['total_mots']}"
        )
        self.ui.lbl_stat_rapide_caracteres.setText(
            f"Nombre total de caractères : {self.resultats_stats['total_caracteres']}"
        )
        self.ui.progress_bar.setValue(100)

        if len(pages_vides) == total_pages:
            self.ui.lbl_statut_global.setText(
                f"{doc['nom']} : PDF numérisé sans texte exploitable."
            )
            QMessageBox.warning(
                self.ui,
                "Aucun texte exploitable",
                "Ce document semble être un PDF numérisé (images uniquement).\n"
                "Aucun texte sélectionnable n'a pu être extrait.",
            )
        elif pages_vides:
            self.ui.lbl_statut_global.setText(
                f"Analyse terminée ({len(pages_vides)} page(s) sans texte détectée(s))."
            )
        else:
            self.ui.lbl_statut_global.setText(
                f"Analyse terminée : {doc['nom']} ({total_pages} pages, {self.resultats_stats['total_mots']} mots)."
            )

    def lancer_analyse_linguistique(self, afficher_alerte=True):
        """Lance l'analyse linguistique (langue, mots-clés, phrases représentatives)."""
        if not self.texte_complet.strip():
            self.resultats_linguistique = None
            self.ui.lbl_langue_detectee.setText("Langue détectée : Inconnue")
            self.ui.lbl_stat_rapide_langue.setText("Langue détectée : Inconnue")
            self.ui.table_mots_cles.setRowCount(0)
            self.ui.txt_phrases_cles.setPlainText(
                "Aucun texte exploitable pour effectuer l'analyse linguistique."
            )
            if afficher_alerte:
                QMessageBox.information(
                    self.ui,
                    "Aucun texte",
                    "Importez et analysez d'abord un PDF contenant du texte.",
                )
            return

        self.resultats_linguistique = self.text_analyzer.analyser_linguistique(
            self.texte_complet, nb_phrases_cles=5
        )

        langue = self.resultats_linguistique["langue_nom"]
        nb_uniques = self.resultats_linguistique["nb_mots_uniques"]

        self.ui.lbl_langue_detectee.setText(
            f"Langue détectée : {langue}  |  Vocabulaire unique (hors stop words) : {nb_uniques} mots"
        )
        self.ui.lbl_stat_rapide_langue.setText(f"Langue détectée : {langue}")

        df_cles = self.resultats_linguistique["df_mots_cles"]
        self.ui.table_mots_cles.setRowCount(0)
        for index, ligne in df_cles.iterrows():
            self.ui.table_mots_cles.insertRow(index)
            self.ui.table_mots_cles.setItem(
                index, 0, QTableWidgetItem(str(ligne["Mot-clé"]))
            )
            self.ui.table_mots_cles.setItem(
                index, 1, QTableWidgetItem(str(ligne["Fréquence"]))
            )

        phrases = self.resultats_linguistique["phrases_cles"]
        if phrases:
            lignes_affichage = ["=== Phrases les plus représentatives ===\n"]
            for numero, phrase in enumerate(phrases, start=1):
                lignes_affichage.append(f"{numero}. {phrase}\n")
            self.ui.txt_phrases_cles.setPlainText("\n".join(lignes_affichage))
        else:
            self.ui.txt_phrases_cles.setPlainText(
                "Aucune phrase suffisamment complète n'a été détectée."
            )

    def generer_resume(self, afficher_alerte=True):
        """Génère le résumé automatique du document actif."""
        if not self.texte_complet.strip():
            self.resume_texte = ""
            self.ui.txt_resume.setPlainText(
                "Aucun texte exploitable pour générer un résumé."
            )
            if afficher_alerte:
                QMessageBox.information(
                    self.ui,
                    "Aucun texte",
                    "Veuillez d'abord importer et analyser un PDF contenant du texte.",
                )
            return

        nb_phrases = self.ui.spin_nb_phrases.value()
        succes, resultat, infos = self.summarizer.generer_resume(
            self.texte_complet, nb_phrases=nb_phrases
        )

        if not succes:
            self.resume_texte = ""
            self.ui.txt_resume.setPlainText(resultat)
            return

        self.resume_texte = resultat
        en_tete = (
            f"=== Résumé automatique ({infos['nb_phrases_resume']} phrase(s) "
            f"retenue(s) sur {infos['nb_phrases_total']}) ===\n\n"
        )
        self.ui.txt_resume.setPlainText(en_tete + resultat)
        self.ui.lbl_statut_global.setText(
            f"Résumé automatique généré ({infos['nb_phrases_resume']} phrases)."
        )

    def generer_apercu_rapport(self, afficher_alerte=True):
        """Affiche le rapport récapitulatif dans l'onglet 8."""
        if self.document_actif is None or self.resultats_stats is None:
            if afficher_alerte:
                QMessageBox.information(
                    self.ui,
                    "Aucun document",
                    "Veuillez d'abord importer et analyser un document PDF.",
                )
            return

        texte_rapport = self.report_manager.generer_apercu_texte(
            self.document_actif,
            self.resultats_stats,
            self.resultats_linguistique,
            self.resume_texte,
        )
        self.ui.txt_apercu_rapport.setPlainText(texte_rapport)

    def exporter_excel(self):
        """Exporte les statistiques au format Excel (.xlsx)."""
        if self.document_actif is None or self.resultats_stats is None:
            QMessageBox.information(
                self.ui,
                "Aucune donnée",
                "Veuillez d'abord importer et analyser un document PDF.",
            )
            return

        nom_base = os.path.splitext(self.document_actif["nom"])[0]
        chemin_defaut = os.path.join(
            self.dossier_projet, "data", f"{nom_base}_statistiques.xlsx"
        )

        chemin_sortie, _ = QFileDialog.getSaveFileName(
            self.ui,
            "Exporter les statistiques en Excel",
            chemin_defaut,
            "Fichiers Excel (*.xlsx)",
        )

        if not chemin_sortie:
            return

        succes, erreur = self.report_manager.exporter_excel(
            chemin_sortie,
            self.document_actif,
            self.resultats_stats,
            self.resultats_linguistique,
        )

        if succes:
            self.ui.lbl_statut_global.setText(
                f"Statistiques exportées en Excel : {os.path.basename(chemin_sortie)}"
            )
            QMessageBox.information(
                self.ui,
                "Exportation Excel réussie",
                f"Le classeur Excel a été enregistré dans :\n{chemin_sortie}",
            )
        else:
            QMessageBox.critical(self.ui, "Erreur Excel", erreur)

    def exporter_pdf(self):
        """Exporte le rapport d'analyse complet au format PDF avec ReportLab."""
        if self.document_actif is None or self.resultats_stats is None:
            QMessageBox.information(
                self.ui,
                "Aucune donnée",
                "Veuillez d'abord importer et analyser un document PDF.",
            )
            return

        nom_base = os.path.splitext(self.document_actif["nom"])[0]
        chemin_defaut = os.path.join(
            self.dossier_projet, "data", f"{nom_base}_rapport.pdf"
        )

        chemin_sortie, _ = QFileDialog.getSaveFileName(
            self.ui,
            "Exporter le rapport en PDF",
            chemin_defaut,
            "Fichiers PDF (*.pdf)",
        )

        if not chemin_sortie:
            return

        succes, erreur = self.report_manager.exporter_pdf(
            chemin_sortie,
            self.document_actif,
            self.resultats_stats,
            self.resultats_linguistique,
            self.resume_texte,
        )

        if succes:
            self.ui.lbl_statut_global.setText(
                f"Rapport PDF généré : {os.path.basename(chemin_sortie)}"
            )
            QMessageBox.information(
                self.ui,
                "Exportation PDF réussie",
                f"Le rapport PDF a été créé dans :\n{chemin_sortie}",
            )
        else:
            QMessageBox.critical(self.ui, "Erreur PDF", erreur)

    def actualiser_tableau_historique(self):
        """Remplit le tableau d'historique depuis HistoryManager."""
        tableau = self.ui.table_historique
        tableau.setRowCount(0)

        for index, entree in enumerate(self.history_manager.historique):
            tableau.insertRow(index)
            tableau.setItem(index, 0, QTableWidgetItem(str(entree.get("date", ""))))
            tableau.setItem(index, 1, QTableWidgetItem(str(entree.get("nom", ""))))
            tableau.setItem(index, 2, QTableWidgetItem(str(entree.get("pages", 0))))
            tableau.setItem(index, 3, QTableWidgetItem(str(entree.get("mots", 0))))
            tableau.setItem(index, 4, QTableWidgetItem(str(entree.get("langue", ""))))

    def supprimer_entree_historique(self):
        """Supprime la ligne sélectionnée dans le tableau d'historique."""
        ligne = self.ui.table_historique.currentRow()
        if ligne < 0:
            QMessageBox.information(
                self.ui,
                "Aucune sélection",
                "Cliquez sur une ligne de l'historique avant de cliquer sur Supprimer.",
            )
            return

        if self.history_manager.supprimer_entree(ligne):
            self.actualiser_tableau_historique()
            self.ui.lbl_statut_global.setText("Entrée supprimée de l'historique.")

    def vider_historique(self):
        """Supprime toutes les entrées de l'historique après confirmation."""
        if not self.history_manager.historique:
            return

        reponse = QMessageBox.question(
            self.ui,
            "Confirmation",
            "Voulez-vous vraiment effacer tout l'historique des analyses ?",
        )
        if reponse == QMessageBox.Yes:
            self.history_manager.vider_historique()
            self.actualiser_tableau_historique()
            self.ui.lbl_statut_global.setText("Historique entièrement effacé.")

    def rechercher_mot(self):
        """Recherche un mot ou une expression et met en évidence les résultats."""
        if not self.pages_extraites:
            QMessageBox.information(
                self.ui,
                "Aucun document",
                "Veuillez d'abord importer et analyser un document PDF.",
            )
            return

        terme = self.ui.edit_recherche.text().strip()
        if not terme:
            QMessageBox.information(
                self.ui,
                "Champ vide",
                "Entrez un mot ou une expression à rechercher.",
            )
            return

        insensible_casse = self.ui.chk_insensible_casse.isChecked()
        resultat = self.search_engine.rechercher(
            self.pages_extraites, terme, insensible_casse
        )

        total = resultat["total_occurrences"]
        pages = resultat["pages_trouvees"]

        if total > 0:
            liste_pages = ", ".join(str(num) for num in pages)
            self.ui.lbl_resultat_recherche.setText(
                f"{total} occurrence(s) trouvée(s) pour « {terme} » — Page(s) : {liste_pages}"
            )
            self.ui.txt_resultat_recherche.setHtml(resultat["html_resultat"])
            self.ui.lbl_statut_global.setText(
                f"Recherche « {terme} » : {total} résultat(s)."
            )
        else:
            self.ui.lbl_resultat_recherche.setText(
                f"Aucune occurrence trouvée pour « {terme} »."
            )
            self.ui.txt_resultat_recherche.setPlainText(
                "Aucun passage correspondant trouvé dans ce document."
            )
            self.ui.lbl_statut_global.setText(
                f"Recherche « {terme} » : aucun résultat."
            )

    def afficher_statistiques(self):
        """Remplit les trois tableaux de statistiques et dessine le graphique."""
        if self.resultats_stats is None:
            return

        df_gen = self.resultats_stats["df_stats_generales"]
        self.ui.table_stats_generales.setRowCount(0)
        for index, ligne in df_gen.iterrows():
            self.ui.table_stats_generales.insertRow(index)
            self.ui.table_stats_generales.setItem(
                index, 0, QTableWidgetItem(str(ligne["Indicateur"]))
            )
            self.ui.table_stats_generales.setItem(
                index, 1, QTableWidgetItem(str(ligne["Valeur"]))
            )

        df_mots = self.resultats_stats["df_mots_frequents"]
        self.ui.table_mots_frequents.setRowCount(0)
        for index, ligne in df_mots.iterrows():
            self.ui.table_mots_frequents.insertRow(index)
            self.ui.table_mots_frequents.setItem(
                index, 0, QTableWidgetItem(str(ligne["Mot"]))
            )
            self.ui.table_mots_frequents.setItem(
                index, 1, QTableWidgetItem(str(ligne["Occurrences"]))
            )

        df_pages = self.resultats_stats["df_mots_par_page"]
        self.ui.table_mots_par_page.setRowCount(0)
        for index, ligne in df_pages.iterrows():
            self.ui.table_mots_par_page.insertRow(index)
            self.ui.table_mots_par_page.setItem(
                index, 0, QTableWidgetItem(f"Page {ligne['Page']}")
            )
            self.ui.table_mots_par_page.setItem(
                index, 1, QTableWidgetItem(str(ligne["Nombre_de_mots"]))
            )

        self.afficher_graphique()

    def afficher_graphique(self):
        """Dessine le graphique choisi dans l'onglet Statistiques."""
        self.figure.clear()
        ax = self.figure.add_subplot(111)

        if self.resultats_stats is None:
            ax.text(
                0.5,
                0.5,
                "Analysez un document PDF pour afficher le graphique.",
                ha="center",
                va="center",
            )
            ax.axis("off")
            self.canvas.draw()
            return

        choix = self.ui.combo_type_graphique.currentIndex()

        if choix == 0:
            df_pages = self.resultats_stats["df_mots_par_page"]
            if df_pages.empty:
                ax.text(0.5, 0.5, "Aucune donnée disponible.", ha="center", va="center")
                ax.axis("off")
            else:
                ax.bar(df_pages["Page"], df_pages["Nombre_de_mots"], color="#3b82f6")
                ax.set_title("Répartition des mots par page")
                ax.set_xlabel("Numéro de page")
                ax.set_ylabel("Nombre de mots")
                ax.grid(axis="y", linestyle="--", alpha=0.5)
        else:
            df_top10 = self.resultats_stats["df_mots_frequents"].head(10)
            if df_top10.empty:
                ax.text(0.5, 0.5, "Aucun mot trouvé.", ha="center", va="center")
                ax.axis("off")
            else:
                ax.barh(df_top10["Mot"], df_top10["Occurrences"], color="#10b981")
                ax.invert_yaxis()
                ax.set_title("Top 10 des mots les plus fréquents")
                ax.set_xlabel("Nombre d'occurrences")
                ax.grid(axis="x", linestyle="--", alpha=0.5)

        self.figure.tight_layout()
        self.canvas.draw()

    def afficher_page(self, numero_page):
        """Affiche le texte de la page demandée dans l'onglet Extraction."""
        if not self.pages_extraites:
            return

        index = numero_page - 1
        if 0 <= index < len(self.pages_extraites):
            page = self.pages_extraites[index]
            total = len(self.pages_extraites)

            if page["exploitable"]:
                self.ui.lbl_info_page.setText(
                    f"Page {numero_page} / {total} — Texte extrait avec succès."
                )
                self.ui.txt_contenu_page.setPlainText(page["texte"])
            else:
                self.ui.lbl_info_page.setText(
                    f"Page {numero_page} / {total} — Attention : aucun texte exploitable sur cette page (page vide ou image)."
                )
                self.ui.txt_contenu_page.setPlainText(
                    "[Aucun texte exploitable détecté sur cette page]"
                )

    def page_precedente(self):
        """Affiche la page précédente."""
        page_actuelle = self.ui.spin_page.value()
        if page_actuelle > 1:
            self.ui.spin_page.setValue(page_actuelle - 1)

    def page_suivante(self):
        """Affiche la page suivante."""
        page_actuelle = self.ui.spin_page.value()
        if page_actuelle < len(self.pages_extraites):
            self.ui.spin_page.setValue(page_actuelle + 1)

    def exporter_texte_txt(self):
        """Exporte tout le texte extrait dans un fichier .txt."""
        if not self.pages_extraites or self.document_actif is None:
            QMessageBox.information(
                self.ui,
                "Aucun texte à exporter",
                "Veuillez d'abord importer et analyser un document PDF.",
            )
            return

        nom_base = os.path.splitext(self.document_actif["nom"])[0]
        chemin_defaut = os.path.join(self.dossier_projet, "data", f"{nom_base}_texte.txt")

        chemin_sortie, _ = QFileDialog.getSaveFileName(
            self.ui,
            "Exporter le texte extrait",
            chemin_defaut,
            "Fichiers texte (*.txt)",
        )

        if not chemin_sortie:
            return

        succes, erreur = self.pdf_manager.exporter_texte_txt(
            self.pages_extraites, chemin_sortie
        )
        if succes:
            self.ui.lbl_statut_global.setText(
                f"Texte exporté dans : {os.path.basename(chemin_sortie)}"
            )
            QMessageBox.information(
                self.ui,
                "Exportation réussie",
                f"Le texte a bien été enregistré dans :\n{chemin_sortie}",
            )
        else:
            QMessageBox.critical(self.ui, "Erreur d'exportation", erreur)

    def supprimer_document_selectionne(self):
        """Supprime le document sélectionné de la liste."""
        ligne = self.ui.table_documents.currentRow()
        if ligne < 0:
            QMessageBox.information(
                self.ui,
                "Aucune sélection",
                "Sélectionnez un document dans le tableau avant de cliquer sur Supprimer.",
            )
            return

        doc_supprime = self.pdf_manager.supprimer_document(ligne)
        self.actualiser_tableau_documents()

        if doc_supprime is not None:
            if self.document_actif and self.document_actif["chemin"] == doc_supprime["chemin"]:
                self.document_actif = None
                self.pages_extraites = []
                self.texte_complet = ""
                self.resultats_stats = None
                self.resultats_linguistique = None
                self.resume_texte = ""
                self.ui.lbl_doc_actif.setText("Aucun document analysé pour le moment")
                self.ui.lbl_stat_rapide_pages.setText("Nombre de pages : -")
                self.ui.lbl_stat_rapide_mots.setText("Nombre total de mots : -")
                self.ui.lbl_stat_rapide_caracteres.setText("Nombre total de caractères : -")
                self.ui.lbl_stat_rapide_langue.setText("Langue détectée : -")
                self.ui.txt_contenu_page.clear()
                self.ui.lbl_total_pages.setText("/ 0")
                self.ui.lbl_resultat_recherche.setText("Aucune recherche effectuée.")
                self.ui.txt_resultat_recherche.clear()
                self.ui.table_stats_generales.setRowCount(0)
                self.ui.table_mots_frequents.setRowCount(0)
                self.ui.table_mots_par_page.setRowCount(0)
                self.ui.lbl_langue_detectee.setText("Langue détectée : -")
                self.ui.table_mots_cles.setRowCount(0)
                self.ui.txt_phrases_cles.clear()
                self.ui.txt_resume.clear()
                self.ui.txt_apercu_rapport.clear()
                self.afficher_graphique()

            self.ui.lbl_statut_import.setText(
                f"Document retiré : {doc_supprime['nom']}."
            )
            self.ui.lbl_statut_global.setText("Document supprimé de la liste.")

    def afficher(self):
        """Affiche la fenêtre principale à l'écran."""
        if self.ui is not None:
            self.ui.show()


if __name__ == "__main__":
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)

    mon_application = PDFAnalyzerApp()
    mon_application.afficher()

    sys.exit(app.exec())
 