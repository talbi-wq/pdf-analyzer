import html
from datetime import datetime
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


class ReportManager:
    """Génère les aperçus de rapports et les exports Excel et PDF."""

    def generer_apercu_texte(self, doc, stats, linguistique, resume_texte):
        """Construit un rapport récapitulatif lisible sous forme de texte."""
        lignes = []
        lignes.append("====================================================")
        lignes.append("          RAPPORT D'ANALYSE DE DOCUMENT PDF         ")
        lignes.append("====================================================")
        lignes.append(f"Date du rapport : {datetime.now().strftime('%d/%m/%Y %H:%M')}")
        lignes.append(f"Document        : {doc['nom']}")
        lignes.append(f"Taille          : {doc['taille']}")
        lignes.append(f"Type            : {doc['type_pdf']}")
        lignes.append("")

        if stats is not None:
            lignes.append("--- 1. STATISTIQUES GENERALES ---")
            lignes.append(f"- Total de pages        : {stats['nb_pages']}")
            lignes.append(f"- Total de mots         : {stats['total_mots']}")
            lignes.append(f"- Total de caractères   : {stats['total_caracteres']}")
            lignes.append(f"- Nombre de paragraphes : {stats['nb_paragraphes']}")
            lignes.append(f"- Moyenne mots / page   : {stats['moyenne_mots_page']}")
            lignes.append("")

        if linguistique is not None:
            lignes.append("--- 2. ANALYSE LINGUISTIQUE ---")
            lignes.append(f"- Langue détectée       : {linguistique['langue_nom']}")
            lignes.append(
                f"- Vocabulaire unique    : {linguistique['nb_mots_uniques']} mots (hors stop words)"
            )
            df_cles = linguistique["df_mots_cles"].head(10)
            if not df_cles.empty:
                mots_top = ", ".join(
                    f"{row['Mot-clé']} ({row['Fréquence']})"
                    for _, row in df_cles.iterrows()
                )
                lignes.append(f"- Top 10 mots-clés      : {mots_top}")
            lignes.append("")

        if resume_texte:
            lignes.append("--- 3. RESUME AUTOMATIQUE ---")
            lignes.append(resume_texte)
            lignes.append("")

        return "\n".join(lignes)

    def exporter_excel(self, chemin_sortie, doc, stats, linguistique):
        """Exporte toutes les statistiques vers un classeur Excel (.xlsx) multi-feuilles."""
        try:
            df_doc = pd.DataFrame(
                [
                    {"Propriété": "Nom du fichier", "Valeur": doc["nom"]},
                    {"Propriété": "Taille", "Valeur": doc["taille"]},
                    {"Propriété": "Type", "Valeur": doc["type_pdf"]},
                    {"Propriété": "Date d'importation", "Valeur": doc["date_import"]},
                    {
                        "Propriété": "Langue détectée",
                        "Valeur": linguistique["langue_nom"] if linguistique else "Inconnue",
                    },
                ]
            )

            with pd.ExcelWriter(chemin_sortie, engine="openpyxl") as writer:
                df_doc.to_excel(writer, sheet_name="Informations", index=False)

                if stats is not None:
                    stats["df_stats_generales"].to_excel(
                        writer, sheet_name="Statistiques générales", index=False
                    )
                    stats["df_mots_par_page"].to_excel(
                        writer, sheet_name="Mots par page", index=False
                    )
                    stats["df_mots_frequents"].to_excel(
                        writer, sheet_name="Mots fréquents", index=False
                    )

                if linguistique is not None and not linguistique["df_mots_cles"].empty:
                    linguistique["df_mots_cles"].to_excel(
                        writer, sheet_name="Mots-clés NLP", index=False
                    )

            return True, ""
        except Exception as erreur:
            return False, f"Erreur lors de l'exportation Excel : {erreur}"

    def nettoyer_pour_pdf(self, texte):
        """Prépare un texte pour les polices standard de ReportLab et échappe le XML."""
        remplacements = {
            "’": "'",
            "‘": "'",
            "«": '"',
            "»": '"',
            "—": "-",
            "–": "-",
            "…": "...",
            "•": "-",
        }
        for ancien, nouveau in remplacements.items():
            texte = texte.replace(ancien, nouveau)

        # Assurer la compatibilité avec la police Helvetica (latin-1)
        texte = texte.encode("latin-1", "replace").decode("latin-1")
        return html.escape(texte)

    def exporter_pdf(self, chemin_sortie, doc, stats, linguistique, resume_texte):
        """Génère un rapport PDF structuré avec tableaux grâce à ReportLab."""
        try:
            document_pdf = SimpleDocTemplate(chemin_sortie, pagesize=A4)
            styles = getSampleStyleSheet()
            elements = []

            # Titre principal
            titre = self.nettoyer_pour_pdf(f"Rapport d'analyse : {doc['nom']}")
            elements.append(Paragraph(titre, styles["Title"]))
            elements.append(Spacer(1, 12))

            # Informations générales du fichier
            langue = linguistique["langue_nom"] if linguistique else "Inconnue"
            infos_texte = (
                f"<b>Date du rapport :</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}<br/>"
                f"<b>Nom du fichier :</b> {self.nettoyer_pour_pdf(doc['nom'])}<br/>"
                f"<b>Taille :</b> {self.nettoyer_pour_pdf(doc['taille'])}<br/>"
                f"<b>Type :</b> {self.nettoyer_pour_pdf(doc['type_pdf'])}<br/>"
                f"<b>Langue détectée :</b> {self.nettoyer_pour_pdf(langue)}"
            )
            elements.append(Paragraph(infos_texte, styles["Normal"]))
            elements.append(Spacer(1, 16))

            # Tableau 1 : Statistiques générales
            if stats is not None:
                elements.append(Paragraph("1. Statistiques générales", styles["Heading2"]))
                elements.append(Spacer(1, 6))

                donnees_table_stats = [["Indicateur", "Valeur"]]
                for _, ligne in stats["df_stats_generales"].iterrows():
                    donnees_table_stats.append(
                        [
                            self.nettoyer_pour_pdf(str(ligne["Indicateur"])),
                            self.nettoyer_pour_pdf(str(ligne["Valeur"])),
                        ]
                    )

                tableau_stats = Table(donnees_table_stats, colWidths=[300, 150])
                tableau_stats.setStyle(
                    TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563eb")),
                            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
                        ]
                    )
                )
                elements.append(tableau_stats)
                elements.append(Spacer(1, 16))

            # Tableau 2 : Top 10 mots-clés (sans stop words)
            if linguistique is not None and not linguistique["df_mots_cles"].empty:
                elements.append(
                    Paragraph("2. Top 10 des mots-clés importants", styles["Heading2"])
                )
                elements.append(Spacer(1, 6))

                donnees_cles = [["Mot-clé", "Fréquence"]]
                for _, ligne in linguistique["df_mots_cles"].head(10).iterrows():
                    donnees_cles.append(
                        [
                            self.nettoyer_pour_pdf(str(ligne["Mot-clé"])),
                            str(ligne["Fréquence"]),
                        ]
                    )

                tableau_cles = Table(donnees_cles, colWidths=[300, 150])
                tableau_cles.setStyle(
                    TableStyle(
                        [
                            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#059669")),
                            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
                        ]
                    )
                )
                elements.append(tableau_cles)
                elements.append(Spacer(1, 16))

            # Section 3 : Résumé automatique
            if resume_texte:
                elements.append(Paragraph("3. Résumé automatique", styles["Heading2"]))
                elements.append(Spacer(1, 6))
                for paragraphe in resume_texte.split("\n\n"):
                    if paragraphe.strip():
                        elements.append(
                            Paragraph(self.nettoyer_pour_pdf(paragraphe), styles["Normal"])
                        )
                        elements.append(Spacer(1, 8))

            document_pdf.build(elements)
            return True, ""
        except Exception as erreur:
            return False, f"Erreur lors de la création du rapport PDF : {erreur}"