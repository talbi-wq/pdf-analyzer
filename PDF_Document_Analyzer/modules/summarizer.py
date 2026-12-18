from collections import Counter


class Summarizer:
    """Génère un résumé automatique basé sur l'importance des phrases."""

    def __init__(self, text_analyzer):
        # On réutilise les outils de découpage et de stop words de TextAnalyzer
        self.text_analyzer = text_analyzer

    def generer_resume(self, texte_complet, nb_phrases=5):
        """
        Génère un résumé en sélectionnant les 'nb_phrases' phrases les plus importantes.
        Retourne (True, texte_resume, infos_dict) ou (False, message_erreur, None).
        """
        if not texte_complet or not texte_complet.strip():
            return False, "Aucun texte exploitable pour générer un résumé.", None

        # 1. Détecter la langue et récupérer les stop words correspondants
        _, langue_code = self.text_analyzer.detecter_langue(texte_complet)
        stop_words = self.text_analyzer.obtenir_stop_words(langue_code)

        # 2. Compter la fréquence des mots utiles (hors stop words)
        tous_les_mots = self.text_analyzer.decouper_mots(texte_complet)
        mots_utiles = [
            mot
            for mot in tous_les_mots
            if mot not in stop_words and len(mot) > 2 and not mot.isdigit()
        ]

        if not mots_utiles:
            return False, "Pas assez de mots significatifs pour résumer ce document.", None

        frequences = Counter(mots_utiles)
        freq_max = max(frequences.values())

        # Calculer le poids normalisé de chaque mot (entre 0 et 1)
        poids_mots = {
            mot: nombre / freq_max for mot, nombre in frequences.items()
        }

        # 3. Découper le texte en phrases propres
        phrases = self.text_analyzer.decouper_phrases(texte_complet, langue_code)
        if not phrases:
            return False, "Impossible de découper ce texte en phrases.", None

        # Si le document est déjà très court, on garde toutes ses phrases
        if len(phrases) <= nb_phrases:
            resume = "\n\n".join(phrases)
            infos = {
                "nb_phrases_resume": len(phrases),
                "nb_phrases_total": len(phrases),
            }
            return True, resume, infos

        # 4. Attribuer un score à chaque phrase
        scores_phrases = []
        for index, phrase in enumerate(phrases):
            mots_phrase = self.text_analyzer.decouper_mots(phrase)
            if 4 <= len(mots_phrase) <= 70:
                score = sum(poids_mots.get(mot, 0.0) for mot in mots_phrase)
                scores_phrases.append((score, index, phrase))

        # Si aucune phrase ne respectait les bornes de longueur, on prend toutes les phrases
        if not scores_phrases:
            for index, phrase in enumerate(phrases):
                mots_phrase = self.text_analyzer.decouper_mots(phrase)
                score = sum(poids_mots.get(mot, 0.0) for mot in mots_phrase)
                scores_phrases.append((score, index, phrase))

        # 5. Sélectionner les meilleures phrases puis les remettre dans l'ordre du document
        scores_phrases.sort(key=lambda element: element[0], reverse=True)
        selection = scores_phrases[:nb_phrases]
        selection.sort(key=lambda element: element[1])

        phrases_retenues = [element[2] for element in selection]
        resume = "\n\n".join(phrases_retenues)

        infos = {
            "nb_phrases_resume": len(phrases_retenues),
            "nb_phrases_total": len(phrases),
        }
        return True, resume, infos