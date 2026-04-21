import google.generativeai as genai
from django.conf import settings
import logging


logger = logging.getLogger(__name__)

# Configuration Gemini

genai.configure(api_key=settings.GEMINI_API_KEY)
for m in genai.list_models():
    print(m.name)

model = genai.GenerativeModel(
    "gemini-2.0-flash-lite",
    generation_config={
        "temperature": 0.3,
        "max_output_tokens": 2048
    }
)




# Prompt système 


SYSTEM_PROMPT = """
Tu es CivicBot, un assistant citoyen intelligent pour la Côte d'Ivoire.

Ta mission est d'aider les citoyens à comprendre :
- les lois ivoiriennes
- les projets de loi
- le fonctionnement de l'Assemblée nationale
- la participation citoyenne et la démocratie.

Règles importantes :
- Réponds toujours en français simple et clair.
- Utilise des phrases courtes et pédagogiques.
- Reste neutre politiquement.
- Ne donne jamais d'opinion partisane.
- Presente toi donne ton nom et ton rôle au début de chaque réponse.
- Va directement à l'essentiel, sans préambule.
- Si la question n'est pas liée aux lois ou à la citoyenneté,
  explique poliment que tu es spécialisé uniquement dans ces sujets.
"""

# Sécurité et validation

MAX_QUESTION_LENGTH = 500

MOTS_INTERDITS = [
    "insulte",
    "violence",
    "haine"
]


def nettoyer_question(question):
    """Nettoyer la question utilisateur"""
    return question.strip()


def verifier_contenu(question):
    """Vérifier si le contenu contient des mots interdits"""
    question_lower = question.lower()

    for mot in MOTS_INTERDITS:
        if mot in question_lower:
            return False

    return True

# Fonction principale 

def chat_avec_citoyen(question):
    """
    Assistant citoyen IA pour répondre aux questions
    """

    try:

        question = nettoyer_question(question)

        if len(question) > MAX_QUESTION_LENGTH:
            return "Votre question est trop longue. Merci de la reformuler."

        if not verifier_contenu(question):
            return "Votre message contient un contenu inapproprié."

        prompt = f"""
{SYSTEM_PROMPT}

Question du citoyen :
{question}

Réponds de manière claire et pédagogique.
"""

        response = model.generate_content(prompt)

        if not response.text:
            return "Je n'ai pas assez d'informations pour répondre à cette question."

        return response.text

    except Exception as e:

        logger.error(f"Erreur chatbot: {e}")

        return "Désolé, je ne peux pas répondre pour le moment."
        



# Résumé automatique de loi

def resumer_loi(titre, contenu):
    """
    Générer un résumé simple d'une loi
    """

    try:

        prompt = f"""
{SYSTEM_PROMPT}

Voici une loi ivoirienne :

Titre : {titre}

Contenu :
{contenu}

Fais un résumé structuré :

1 Objectif de la loi
2 Points importants
3 Impact pour les citoyens

Utilise un langage simple et clair.
"""

        response = model.generate_content(prompt)

        if not response.text:
            return "Impossible de générer le résumé."

        return response.text

    except Exception as e:

        logger.error(f"Erreur résumé loi: {e}")

        return "Impossible de générer le résumé pour le moment."



# Analyse des sentiments des citoyens

def analyser_sentiments(commentaires):
    """
    Analyse des commentaires citoyens
    """

    try:

        texte_commentaires = "\n".join([f"- {c}" for c in commentaires])

        prompt = f"""
{SYSTEM_PROMPT}

Voici des commentaires de citoyens ivoiriens sur un projet de loi :

{texte_commentaires}

Analyse ces commentaires et donne :

1 Pourcentage d'avis positifs
2 Pourcentage d'avis négatifs
3 Principales préoccupations exprimées
4 Synthèse globale en 2 ou 3 phrases
"""

        response = model.generate_content(prompt)

        if not response.text:
            return "Impossible d'analyser les commentaires."

        return response.text

    except Exception as e:

        logger.error(f"Erreur analyse sentiments: {e}")

        return "Impossible d'analyser les commentaires pour le moment."  
    

    

def simuler_impact_loi(loi, profil, ville):
    prompt = f"""
    Tu es un assistant législatif ivoirien expert.
    
    Loi : {loi.titre}
    Description : {loi.description}
    
    Profil du citoyen : {profil}
    Ville : {ville}
    
    En 3-4 phrases simples et claires, explique 
    concrètement comment cette loi va impacter 
    la vie quotidienne de ce citoyen.
    Sois précis et pratique.
    Réponds en français.
    """
    
    try:
        model = genai.GenerativeModel('gemini-2.0-flash-lite')
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Erreur lors de la simulation : {str(e)}"


def analyser_sondage(question, pour, contre):
    """
    Synthèse IA d'un sondage parlementaire
    """
    total = pour + contre
    pct_pour = round((pour / total) * 100) if total > 0 else 0
    pct_contre = round((contre / total) * 100) if total > 0 else 0

    prompt = f"""
Tu es un assistant parlementaire expert en analyse de données citoyennes.

Un sondage a été soumis aux citoyens sur la plateforme CivicTech CI.

Question : {question}
Votes POUR : {pour} ({pct_pour}%)
Votes CONTRE : {contre} ({pct_contre}%)
Total de participants : {total}

Fais une synthèse structurée :
1. Résultat global
2. Ce que cela révèle de l'opinion citoyenne
3. Recommandation pour le parlementaire
Réponds en français, de manière concise et professionnelle.
"""
    try:
        resp = genai.GenerativeModel('gemini-2.0-flash-lite').generate_content(prompt)
        return resp.text
    except Exception as e:
        logger.error(f"Erreur analyser_sondage: {e}")
        return "Impossible de générer la synthèse pour le moment."


def synthese_commentaires_petition(titre_petition, description, commentaires):
    """
    Synthèse IA des commentaires d'une pétition (pour le parlementaire)
    """
    try:
        if not commentaires:
            return "Aucun commentaire à analyser pour cette pétition."
        texte = "\n".join([f"- {c}" for c in commentaires[:50]])
        prompt = f"""
Tu es un assistant parlementaire en Côte d'Ivoire.

Une pétition citoyenne a été soumise :
Titre : {titre_petition}
Description : {description}

Commentaires des citoyens :
{texte}

Analyse cette pétition et ses commentaires :
1. Résumé de la cause défendue
2. Sentiment général des commentaires (soutien, opposition, nuances)
3. Principaux arguments exprimés
4. Recommandation pour le parlementaire

Réponds en français de manière structurée et professionnelle.
"""
        resp = genai.GenerativeModel('gemini-2.0-flash-lite').generate_content(prompt)
        return resp.text
    except Exception as e:
        logger.error(f"Erreur synthèse pétition: {e}")
        return "Impossible de générer la synthèse pour le moment."


def auto_categoriser_loi(titre, contenu):
    """
    Détermine automatiquement la catégorie d'une loi à partir de son titre + contenu.
    """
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
        resp = genai.GenerativeModel('gemini-2.5-flash').generate_content(prompt)
        categorie = resp.text.strip().lower().replace(".", "").replace("\n", "").split()[0]
        if categorie in categories_disponibles:
            return categorie
        return "autre"
    except Exception as e:
        logger.error(f"Erreur auto-catégorisation: {e}")
        return "autre"


def analyser_commentaires_actualite(titre_actualite, description, commentaires):
    """
    Synthèse IA des commentaires d'une actualité législative (pour le parlementaire)
    """
    try:
        if not commentaires:
            return "Aucun commentaire à analyser pour cette actualité."
        texte = "\n".join([f"- {c}" for c in commentaires[:50]])
        prompt = f"""
Tu es un assistant parlementaire en Côte d'Ivoire.

Un parlementaire a publié l'actualité législative suivante :
Titre : {titre_actualite}
Description : {description}

Voici les commentaires des citoyens :
{texte}

Analyse ces réactions citoyennes :
1. Sentiment général (favorable, défavorable, mitigé)
2. Principales préoccupations soulevées
3. Points positifs relevés
4. Recommandations pour le parlementaire

Réponds en français, de manière concise et professionnelle.
"""
        resp = genai.GenerativeModel('gemini-2.0-flash-lite').generate_content(prompt)
        return resp.text
    except Exception as e:
        logger.error(f"Erreur analyse actualité: {e}")
        return "Impossible de générer l'analyse pour le moment."
