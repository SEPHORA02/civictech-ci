import os
import django
import sys
import time
import google.generativeai as genai

# Setup Django minimal environment
sys.path.append('c:\\ProjetSoutenance\\civictech-ci\\backend')
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "backend.settings")
django.setup()

from core.models import ProjetDeLoi
import logging

logger = logging.getLogger(__name__)

# Configure Gemini
api_key = os.environ.get('GEMINI_API_KEY')
from django.conf import settings
if not api_key and hasattr(settings, 'GEMINI_API_KEY'):
    api_key = settings.GEMINI_API_KEY

genai.configure(api_key=api_key)


def auto_categoriser_loi_strict(titre, contenu):
    categories_disponibles = [
        "institutions", "economie", "social", "sante", 
        "education", "justice", "environnement", "travail", 
        "transports", "diplomatie", "autre"
    ]
    prompt = f"""
Tu es un expert en classification législative pour la Côte d'Ivoire.

Voici une loi à classer :
Titre : {titre}
Contenu (extrait) : {contenu[:800]}

Choisis la catégorie la plus précise possible PARMI CETTE LISTE EXACTE, en suivant ces consignes :
- institutions : code électoral, constitution, lois organiques, décentralisation.
- economie : budget, finances, entreprises commerciales, impôts, monnaie.
- social : famille (ex: filiation, mariage), protection des enfants et femmes, aide sociale, retraite.
- sante : santé publique, hôpitaux, médecins, assurance maladie.
- education : enfance scolaire, université, culture, enseignement.
- justice : justice pénale, sécurité, armée, lutte contre le terrorisme, police.
- environnement : climat, énergie, forêts, écologie.
- travail : emploi, code du travail, syndicats.
- transports : routes, mer, aviation, infrastructures.
- diplomatie : affaires étrangères, traités internationaux.
- autre : UNIQUEMENT SI aucune des catégories ci-dessus n'est pertinente, ou si c'est très spécifique.

IMPORTANT : Réponds UNIQUEMENT avec le nom de la catégorie (ex: justice), en toutes minuscules, aucune ponctuation ni texte supplémentaire.
"""
    try:
        model = genai.GenerativeModel('gemini-2.5-flash')
        resp = model.generate_content(prompt)
        categorie = resp.text.strip().lower().replace(".", "").replace("\n", "").split()[0]
        if categorie in categories_disponibles:
            return categorie
        return "autre"
    except Exception as e:
        print(f"Erreur avec Gemini: {e}")
        return "autre"


def run():
    lois = ProjetDeLoi.objects.all()
    print(f"Recatégorisation de {lois.count()} lois...")
    for l in lois:
        ancienne = l.categorie
        nouvelle = auto_categoriser_loi_strict(l.titre, l.contenu)
        if nouvelle != ancienne:
            l.categorie = nouvelle
            l.save()
            print(f"[{l.id}] {l.titre[:30]}... : {ancienne} -> {nouvelle}")
        else:
            print(f"[{l.id}] {l.titre[:30]}... : {ancienne} (inchangé)")
        time.sleep(4)

if __name__ == '__main__':
    run()
