from django.core.mail import send_mail
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

def envoyer_notification_nouvelle_loi(destinataires, loi_titre, loi_description):
    """
    Envoyer email quand une nouvelle loi est publiée
    """
    try:
        sujet = f"🏛️ CivicTech CI — Nouvelle loi publiée : {loi_titre}"
        message = f"""
Bonjour,

Une nouvelle loi vient d'être publiée sur la plateforme CivicTech CI :

📜 Titre : {loi_titre}
📝 Description : {loi_description}

Connectez-vous sur la plateforme pour :
✅ Lire le résumé simplifié
✅ Donner votre avis
✅ Signer la pétition
✅ Voter dans le sondage

Votre voix compte !

CivicTech CI — Plateforme de transparence législative
        """
        send_mail(
            subject=sujet,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=destinataires,
            fail_silently=False,
        )
        logger.info(f"Email envoyé à {len(destinataires)} citoyens")
        return True
    except Exception as e:
        logger.error(f"Erreur envoi email: {e}")
        return False


def envoyer_notification_statut_loi(destinataires, loi_titre, nouveau_statut):
    """
    Envoyer email quand le statut d'une loi change
    """
    try:
        statuts = {
            'commission': 'En commission parlementaire',
            'vote': 'En cours de vote',
            'adopte': 'Adoptée ✅',
            'rejete': 'Rejetée ❌',
        }
        statut_lisible = statuts.get(nouveau_statut, nouveau_statut)

        sujet = f"🔔 CivicTech CI — Mise à jour : {loi_titre}"
        message = f"""
Bonjour,

Le statut de la loi suivante vient de changer :

📜 Titre : {loi_titre}
📊 Nouveau statut : {statut_lisible}

Connectez-vous sur la plateforme pour suivre l'évolution !

CivicTech CI — Plateforme de transparence législative
        """
        send_mail(
            subject=sujet,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=destinataires,
            fail_silently=False,
        )
        return True
    except Exception as e:
        logger.error(f"Erreur envoi email statut: {e}")
        return False