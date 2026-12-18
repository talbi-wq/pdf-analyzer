import html
import re


class SearchEngine:
    """Permet de rechercher un mot ou une expression et de le surligner."""

    def surligner_texte_html(self, texte, motif):
        """
        Transforme un texte en HTML en surlignant en jaune
        toutes les correspondances trouvées par le motif regex.
        """
        morceaux_html = []
        position = 0

        for match in motif.finditer(texte):
            debut, fin = match.span()
            # Ajouter le texte normal avant le mot trouvé
            morceaux_html.append(html.escape(texte[position:debut]))
            # Ajouter le mot trouvé surligné en jaune et en gras
            mot_trouve = html.escape(texte[debut:fin])
            morceaux_html.append(
                f'<span style="background-color: #fde047; color: #000000; font-weight: bold;">{mot_trouve}</span>'
            )
            position = fin

        # Ajouter la fin du texte après la dernière correspondance
        morceaux_html.append(html.escape(texte[position:]))
        return "".join(morceaux_html)

    def rechercher(self, pages_extraites, terme, insensible_casse=True):
        """
        Recherche 'terme' dans toutes les pages extraites.
        Retourne un dictionnaire avec :
        - total_occurrences (int)
        - pages_trouvees (list[int])
        - html_resultat (str)
        """
        terme = terme.strip()
        if not terme:
            return {
                "total_occurrences": 0,
                "pages_trouvees": [],
                "html_resultat": "",
            }

        # re.escape protège les caractères spéciaux (ex: '.', '+', '?')
        drapeaux = re.IGNORECASE if insensible_casse else 0
        motif = re.compile(re.escape(terme), drapeaux)

        total_occurrences = 0
        pages_trouvees = []
        blocs_html = []

        for page in pages_extraites:
            if not page["exploitable"]:
                continue

            texte_page = page["texte"]
            occurrences = len(motif.findall(texte_page))

            if occurrences > 0:
                total_occurrences += occurrences
                pages_trouvees.append(page["numero"])

                texte_surligne = self.surligner_texte_html(texte_page, motif)
                bloc_page = (
                    f'<div style="margin-bottom: 16px;">'
                    f'<p style="color: #1d4ed8; font-weight: bold;">'
                    f'=== Page {page["numero"]} ({occurrences} occurrence(s)) ==='
                    f'</p>'
                    f'<pre style="white-space: pre-wrap; font-family: Segoe UI, sans-serif;">'
                    f'{texte_surligne}</pre>'
                    f'</div>'
                )
                blocs_html.append(bloc_page)

        return {
            "total_occurrences": total_occurrences,
            "pages_trouvees": pages_trouvees,
            "html_resultat": "".join(blocs_html),
        }