import re
from collections import Counter
import numpy as np
import pandas as pd
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize


class TextAnalyzer:
    """Effectue l'analyse statistique et linguistique d'un document PDF."""

    def decouper_mots(self, texte):
        """Extrait tous les mots d'un texte en minuscules (sans ponctuation)."""
        if not texte:
            return []
        return re.findall(r"\b[a-zA-ZÀ-ÖØ-öø-ÿ0-9]+\b", texte.lower())

    def compter_paragraphes(self, texte_complet, nb_pages):
        """Estime le nombre de paragraphes dans le document."""
        if not texte_complet.strip():
            return 0

        blocs = [b.strip() for b in re.split(r"\n\s*\n", texte_complet) if b.strip()]

        if len(blocs) <= nb_pages:
            lignes_fin = [
                ligne.strip()
                for ligne in texte_complet.splitlines()
                if ligne.strip() and ligne.strip()[-1] in ".!?"
            ]
            if len(lignes_fin) > len(blocs):
                return len(lignes_fin)

        return len(blocs)

    def analyser_statistiques(self, pages_extraites):
        """Calcule les statistiques générales, mots fréquents et mots par page."""
        nb_pages = len(pages_extraites)
        texte_complet = "\n".join(
            p["texte"] for p in pages_extraites if p["exploitable"]
        )

        tous_les_mots = self.decouper_mots(texte_complet)
        total_mots = len(tous_les_mots)
        total_caracteres = len(texte_complet)
        total_caracteres_sans_espaces = len(
            texte_complet.replace(" ", "").replace("\n", "").replace("\t", "")
        )
        nb_paragraphes = self.compter_paragraphes(texte_complet, nb_pages)

        donnees_pages = []
        liste_nb_mots_pages = []

        for page in pages_extraites:
            mots_page = self.decouper_mots(page["texte"])
            nb_mots_page = len(mots_page)
            liste_nb_mots_pages.append(nb_mots_page)
            donnees_pages.append(
                {
                    "Page": page["numero"],
                    "Nombre_de_mots": nb_mots_page,
                }
            )

        if liste_nb_mots_pages:
            moyenne_mots_page = round(float(np.mean(liste_nb_mots_pages)), 2)
        else:
            moyenne_mots_page = 0.0

        compteur = Counter(tous_les_mots)
        top_mots = compteur.most_common(20)

        df_mots_frequents = pd.DataFrame(top_mots, columns=["Mot", "Occurrences"])
        df_mots_par_page = pd.DataFrame(donnees_pages)

        df_stats_generales = pd.DataFrame(
            [
                {"Indicateur": "Nombre total de pages", "Valeur": str(nb_pages)},
                {"Indicateur": "Nombre total de mots", "Valeur": str(total_mots)},
                {
                    "Indicateur": "Nombre total de caractères (avec espaces)",
                    "Valeur": str(total_caracteres),
                },
                {
                    "Indicateur": "Caractères (sans espaces)",
                    "Valeur": str(total_caracteres_sans_espaces),
                },
                {
                    "Indicateur": "Nombre de paragraphes",
                    "Valeur": str(nb_paragraphes),
                },
                {
                    "Indicateur": "Moyenne de mots par page",
                    "Valeur": str(moyenne_mots_page),
                },
            ]
        )

        return {
            "nb_pages": nb_pages,
            "total_mots": total_mots,
            "total_caracteres": total_caracteres,
            "total_caracteres_sans_espaces": total_caracteres_sans_espaces,
            "nb_paragraphes": nb_paragraphes,
            "moyenne_mots_page": moyenne_mots_page,
            "df_stats_generales": df_stats_generales,
            "df_mots_frequents": df_mots_frequents,
            "df_mots_par_page": df_mots_par_page,
        }

    def obtenir_stop_words(self, langue_nltk):
        """Retourne l'ensemble des stop words pour une langue donnée."""
        mots_vides = set()
        try:
            mots_vides.update(stopwords.words(langue_nltk))
        except Exception:
            # Secours si les données NLTK d'une langue sont absentes
            mots_vides.update(
                {
                    "le", "la", "les", "de", "du", "des", "un", "une", "et", "en",
                    "pour", "dans", "sur", "par", "avec", "est", "sont", "que",
                    "qui", "the", "and", "of", "to", "in", "is", "for", "that",
                }
            )

        # Ajouter quelques petits mots fréquents (élisions françaises)
        mots_vides.update({"l", "d", "c", "n", "s", "j", "m", "t", "qu", "au", "aux"})
        return mots_vides

    def detecter_langue(self, texte):
        """
        Détecte la langue probable du texte en comptant les stop words reconnus.
        Retourne (nom_affiche, code_nltk).
        """
        mots = self.decouper_mots(texte)
        if not mots:
            return "Inconnue", "french"

        langues_testees = {
            "french": "Français",
            "english": "Anglais",
            "spanish": "Espagnol",
            "german": "Allemand",
        }

        meilleur_code = "french"
        meilleur_nom = "Français"
        meilleur_score = -1

        for code_nltk, nom_affiche in langues_testees.items():
            try:
                liste_sw = set(stopwords.words(code_nltk))
            except Exception:
                continue

            # Compter combien de mots du document appartiennent à cette langue
            score = sum(1 for mot in mots if mot in liste_sw)
            if score > meilleur_score:
                meilleur_score = score
                meilleur_code = code_nltk
                meilleur_nom = nom_affiche

        if meilleur_score <= 0:
            return "Inconnue", "french"

        return meilleur_nom, meilleur_code

    def decouper_phrases(self, texte, code_nltk="french"):
        """Découpe le texte en phrases propres avec NLTK."""
        if not texte.strip():
            return []

        try:
            phrases_brutes = sent_tokenize(texte, language=code_nltk)
        except Exception:
            # Secours simple si sent_tokenize ne trouve pas le modèle de langue
            phrases_brutes = re.split(r"(?<=[.!?])\s+", texte)

        phrases_propres = []
        for phrase in phrases_brutes:
            # Remplacer les retours à la ligne multiples par un simple espace
            propre = " ".join(phrase.split())
            if len(propre) >= 25:
                phrases_propres.append(propre)

        return phrases_propres

    def analyser_linguistique(self, texte_complet, nb_phrases_cles=5):
        """
        Réalise l'analyse linguistique complète :
        - Détection de la langue
        - Élimination des stop words
        - Mots-clés importants et fréquence du vocabulaire
        - Phrases les plus représentatives
        """
        if not texte_complet.strip():
            return {
                "langue_nom": "Inconnue",
                "langue_code": "french",
                "nb_mots_uniques": 0,
                "df_mots_cles": pd.DataFrame(columns=["Mot-clé", "Fréquence"]),
                "phrases_cles": [],
            }

        # 1. Détecter la langue
        langue_nom, langue_code = self.detecter_langue(texte_complet)

        # 2. Filtrer les stop words et garder les mots utiles (> 2 lettres, pas uniquement des chiffres)
        stop_words = self.obtenir_stop_words(langue_code)
        tous_les_mots = self.decouper_mots(texte_complet)
        mots_utiles = [
            mot
            for mot in tous_les_mots
            if mot not in stop_words and len(mot) > 2 and not mot.isdigit()
        ]

        # 3. Fréquence du vocabulaire et Top 25 mots-clés
        compteur_mots_cles = Counter(mots_utiles)
        vocabulaire_unique = len(compteur_mots_cles)
        top_mots_cles = compteur_mots_cles.most_common(25)
        df_mots_cles = pd.DataFrame(top_mots_cles, columns=["Mot-clé", "Fréquence"])

        # 4. Calculer l'importance de chaque phrase selon la fréquence de ses mots-clés
        phrases = self.decouper_phrases(texte_complet, langue_code)
        scores_phrases = []

        for index, phrase in enumerate(phrases):
            mots_phrase = self.decouper_mots(phrase)
            # On évite de favoriser artificiellement des phrases géantes (> 50 mots)
            if 4 <= len(mots_phrase) <= 60:
                score = sum(
                    compteur_mots_cles[m]
                    for m in mots_phrase
                    if m in compteur_mots_cles
                )
                scores_phrases.append((score, index, phrase))

        # Trier par score décroissant pour trouver les phrases les plus représentatives
        scores_phrases.sort(key=lambda element: element[0], reverse=True)
        meilleures = scores_phrases[:nb_phrases_cles]

        # Remettre dans l'ordre d'apparition dans le texte
        meilleures.sort(key=lambda element: element[1])
        phrases_cles = [element[2] for element in meilleures]

        return {
            "langue_nom": langue_nom,
            "langue_code": langue_code,
            "nb_mots_uniques": vocabulaire_unique,
            "df_mots_cles": df_mots_cles,
            "phrases_cles": phrases_cles,
        }