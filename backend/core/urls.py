from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    chatbot_view, resumer_loi_view, analyser_commentaires_view,
    inscription_view, simuler_impact_view, score_popularite_view,
    dashboard_citoyen_view, dashboard_parlementaire_view,
    details_statistiques_view, export_pdf_view,
    preoccupations_par_localite_view, analyser_sondage_view,
    profil_moi_view, changer_mot_de_passe_view,
    mes_commentaires_view, mes_petitions_view, mes_votes_view,
    mes_preoccupations_view, marquer_notifications_lues_view,
    stats_citoyen_view,
    # Nouveaux
    synthese_petition_view,
    auto_categoriser_loi_view,
    analyser_actualite_view,
    global_search_view,
)

from .views import (
    UserViewSet, ProfilViewSet, ProjetDeLoisViewSet,
    CommentaireViewSet, PetitionViewSet, SondageViewSet,
    NotificationViewSet, ConversationChatbotViewSet,
    PreoccupationViewSet, ActualiteLegislativeViewSet,
)


router = DefaultRouter()
router.register(r'utilisateurs', UserViewSet)
router.register(r'profils', ProfilViewSet)
router.register(r'lois', ProjetDeLoisViewSet)
router.register(r'petitions', PetitionViewSet)
router.register(r'sondages', SondageViewSet)
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'chatbot', ConversationChatbotViewSet, basename='chatbot')
router.register(r'commentaires', CommentaireViewSet)
router.register(r'preoccupations', PreoccupationViewSet)
router.register(r'actualites', ActualiteLegislativeViewSet)

urlpatterns = [
    path('', include(router.urls)),

    # Gemini IA
    path('gemini/chat/', chatbot_view, name='chatbot'),
    path('gemini/resumer/<int:loi_id>/', resumer_loi_view, name='resumer_loi'),
    path('gemini/analyser/<int:loi_id>/', analyser_commentaires_view, name='analyser_commentaires'),
    path('gemini/score/<int:loi_id>/', score_popularite_view, name='score_popularite'),
    path('gemini/impact/<int:loi_id>/', simuler_impact_view, name='simuler_impact'),
    path('gemini/sondage/<int:sondage_id>/', analyser_sondage_view, name='analyser_sondage'),
    path('gemini/categoriser/<int:loi_id>/', auto_categoriser_loi_view, name='auto_categoriser_loi'),
    path('gemini/synthese-petition/<int:petition_id>/', synthese_petition_view, name='synthese_petition'),
    path('gemini/analyser-actualite/<int:actualite_id>/', analyser_actualite_view, name='analyser_actualite'),

    # Dashboards
    path('inscription/', inscription_view, name='inscription'),
    path('dashboard/parlementaire/', dashboard_parlementaire_view, name='dashboard_parlementaire'),
    path('dashboard/citoyen/', dashboard_citoyen_view, name='dashboard_citoyen'),
    path('dashboard/details/', details_statistiques_view, name='details_statistiques'),
    path('export/pdf/', export_pdf_view, name='export_pdf'),
    path('preoccupations/par-localite/', preoccupations_par_localite_view, name='preoccupations_localite'),

    # Profil citoyen
    path('moi/profil/', profil_moi_view, name='profil_moi'),
    path('moi/mot-de-passe/', changer_mot_de_passe_view, name='changer_mdp'),
    path('moi/commentaires/', mes_commentaires_view, name='mes_commentaires'),
    path('moi/petitions/', mes_petitions_view, name='mes_petitions'),
    path('moi/votes/', mes_votes_view, name='mes_votes'),
    path('moi/preoccupations/', mes_preoccupations_view, name='mes_preoccupations'),
    path('moi/stats/', stats_citoyen_view, name='stats_citoyen'),
    path('notifications/marquer-lues/', marquer_notifications_lues_view, name='notifs_lues'),
    path('recherche/', global_search_view, name='global_search'),
]
