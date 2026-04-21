from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny, IsAuthenticatedOrReadOnly
from django.http import HttpResponse, FileResponse, Http404
from django.contrib.auth.models import User
from django.utils.cache import patch_cache_control
from django.conf import settings
import os
import logging

logger = logging.getLogger(__name__)

from .models import (
    Profil, ProjetDeLoi, Commentaire, Petition,
    Sondage, Notification, ConversationChatbot, Preoccupation,
    ActualiteLegislative, CommentaireActualite
)
from .serializers import (
    UserSerializer, ProfilSerializer, ProjetDeLoisSerializer,
    CommentaireSerializer, PetitionSerializer, SondageSerializer,
    NotificationSerializer, ConversationChatbotSerializer, PreoccupationSerializer,
    ActualiteLegislativeSerializer, CommentaireActualiteSerializer,
    ProfilMoiSerializer, CommentaireAvecLoiSerializer
)
from .email_service import envoyer_notification_nouvelle_loi
from .pdf_service import generer_rapport_pdf
from .gemini_service import (
    chat_avec_citoyen, resumer_loi, analyser_sentiments, simuler_impact_loi,
    analyser_sondage, synthese_commentaires_petition,
    auto_categoriser_loi, analyser_commentaires_actualite
)

# ══════════════════════════════════════
# VIEWSETS
# ══════════════════════════════════════

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

class ProfilViewSet(viewsets.ModelViewSet):
    queryset = Profil.objects.all()
    serializer_class = ProfilSerializer
    permission_classes = [permissions.IsAuthenticated]

class ProjetDeLoisViewSet(viewsets.ModelViewSet):
    queryset = ProjetDeLoi.objects.all().order_by('-date_depot')
    serializer_class = ProjetDeLoisSerializer

    def get_serializer_context(self):
        return {'request': self.request}

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAuthenticated()]
        return [permissions.AllowAny()]

    def perform_create(self, serializer):
        user = self.request.user
        try:
            profil = user.profil
            if profil.role not in ['parlementaire', 'admin']:
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("Seuls les parlementaires peuvent créer des lois.")
        except Profil.DoesNotExist:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Profil non trouvé.")
        loi = serializer.save()
        emails = list(User.objects.values_list('email', flat=True))
        emails = [e for e in emails if e]
        if emails:
            envoyer_notification_nouvelle_loi(destinataires=emails, loi_titre=loi.titre, loi_description=loi.description)
        for u in User.objects.all():
            Notification.objects.create(destinataire=u, message=f"Nouvelle loi publiée : '{loi.titre}'")

    def get_queryset(self):
        queryset = ProjetDeLoi.objects.all().order_by('-date_depot')
        params = self.request.query_params
        if params.get('categorie'): queryset = queryset.filter(categorie=params.get('categorie'))
        if params.get('statut'): queryset = queryset.filter(statut=params.get('statut'))
        if params.get('date_debut'): queryset = queryset.filter(date_depot__gte=params.get('date_debut'))
        if params.get('date_fin'): queryset = queryset.filter(date_depot__lte=params.get('date_fin'))
        if params.get('recherche'): queryset = queryset.filter(titre__icontains=params.get('recherche'))
        return queryset

    @action(detail=True, methods=['get'], permission_classes=[permissions.AllowAny])
    def view_pdf(self, request, pk=None):
        return self._serve_pdf(request, pk, 'inline')

    @action(detail=True, methods=['get'], permission_classes=[permissions.AllowAny])
    def download_pdf(self, request, pk=None):
        return self._serve_pdf(request, pk, 'attachment')

    def _serve_pdf(self, request, pk, disposition):
        loi = self.get_object()
        if not loi.pdf_file:
            return Response({"error": "PDF non disponible"}, status= status.HTTP_404_NOT_FOUND)
        
        try:
            file_path = loi.pdf_file.path
            if not os.path.exists(file_path):
                logger.error(f"Fichier PDF absent du disque : {file_path}")
                return Response({"error": "Fichier physique introuvable"}, status=404)
                
            # Chargement sécurisé
            file_handle = open(file_path, 'rb')
            response = FileResponse(file_handle, content_type='application/pdf')
            
            # Forcer l'affichage ou le téléchargement
            filename = os.path.basename(file_path)
            response['Content-Disposition'] = f'{disposition}; filename="{filename}"'
            
            # Désactiver X-Frame-Options pour cette vue spécifique si nécessaire
            # (Déjà géré par SAMEORIGIN dans settings s'ils sont sur le même proxy)
            
            return response
        except Exception as e:
            logger.error(f"Erreur lors du service du PDF : {str(e)}")
            return Response({"error": str(e)}, status=500)

class CommentaireViewSet(viewsets.ModelViewSet):
    serializer_class = CommentaireSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    queryset = Commentaire.objects.all().order_by('-date_creation')
    def perform_create(self, serializer): serializer.save(auteur=self.request.user)
    def get_queryset(self):
        qs = super().get_queryset()
        projet_id = self.request.query_params.get('projet')
        if projet_id: qs = qs.filter(projet_id=projet_id)
        return qs

class PetitionViewSet(viewsets.ModelViewSet):
    queryset = Petition.objects.all().order_by('-date_creation')
    serializer_class = PetitionSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    def get_serializer_context(self): return {'request': self.request}
    def perform_create(self, serializer): serializer.save(createur=self.request.user)
    def get_queryset(self):
        qs = super().get_queryset()
        projet_id = self.request.query_params.get('projet')
        if projet_id: qs = qs.filter(projet_id=projet_id)
        return qs
    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def signer(self, request, pk=None):
        petition = self.get_object()
        if request.user in petition.signatures.all():
            petition.signatures.remove(request.user)
            return Response({'nb_signatures': petition.signatures.count(), 'a_signe': False})
        else:
            petition.signatures.add(request.user)
            return Response({'nb_signatures': petition.signatures.count(), 'a_signe': True})

class SondageViewSet(viewsets.ModelViewSet):
    queryset = Sondage.objects.all().order_by('-date_creation')
    serializer_class = SondageSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    def perform_create(self, serializer): serializer.save(cree_par=self.request.user)
    def get_queryset(self):
        qs = super().get_queryset()
        projet_id = self.request.query_params.get('projet')
        if projet_id: qs = qs.filter(projet_id=projet_id)
        return qs

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def voter(self, request, pk=None):
        sondage = self.get_object()
        choix = request.data.get('choix') # 'pour' ou 'contre'
        user = request.user

        # Retirer des deux listes au cas où (pour changer son vote)
        sondage.votants_pour.remove(user)
        sondage.votants_contre.remove(user)

        if choix == 'pour':
            sondage.votants_pour.add(user)
        elif choix == 'contre':
            sondage.votants_contre.add(user)
        
        # Mettre à jour les compteurs
        sondage.pour = sondage.votants_pour.count()
        sondage.contre = sondage.votants_contre.count()
        sondage.save()

        # Retourner les nouvelles stats et le vote actuel de l'utilisateur
        return Response({
            'pour': sondage.pour,
            'contre': sondage.contre,
            'mon_vote': choix
        })

class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self): return Notification.objects.filter(destinataire=self.request.user).order_by('-date_creation')

class ConversationChatbotViewSet(viewsets.ModelViewSet):
    serializer_class = ConversationChatbotSerializer
    permission_classes = [permissions.IsAuthenticated]
    def get_queryset(self): return ConversationChatbot.objects.filter(utilisateur=self.request.user)

class PreoccupationViewSet(viewsets.ModelViewSet):
    queryset = Preoccupation.objects.all().order_by('-date_creation')
    serializer_class = PreoccupationSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    def perform_create(self, serializer): serializer.save(citoyen=self.request.user)

class ActualiteLegislativeViewSet(viewsets.ModelViewSet):
    queryset = ActualiteLegislative.objects.all().order_by('-date_creation')
    serializer_class = ActualiteLegislativeSerializer
    def perform_create(self, serializer): serializer.save(auteur=self.request.user)

# ══════════════════════════════════════
# VUES FONCTIONNELLES
# ══════════════════════════════════════

@api_view(['POST'])
@permission_classes([AllowAny])
def chatbot_view(request):
    question = request.data.get('question', '')
    reponse = chat_avec_citoyen(question)
    if request.user.is_authenticated:
        ConversationChatbot.objects.create(utilisateur=request.user, question=question, reponse=reponse)
    return Response({'reponse': reponse})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def resumer_loi_view(request, loi_id):
    loi = ProjetDeLoi.objects.get(id=loi_id)
    resume = resumer_loi(loi.titre, loi.contenu)
    loi.resume_ia = resume
    loi.save()
    return Response({'resume': resume})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analyser_commentaires_view(request, loi_id):
    loi = ProjetDeLoi.objects.get(id=loi_id)
    textes = [c.contenu for c in loi.commentaires.all()]
    analyse = analyser_sentiments(textes) if textes else "Aucun commentaire"
    return Response({'analyse': analyse})

@api_view(['POST'])
def inscription_view(request):
    data = request.data
    user = User.objects.create_user(username=data['username'], email=data['email'], password=data['password'])
    Profil.objects.create(utilisateur=user, role=data.get('role', 'citoyen'))
    return Response({'message': 'Compte créé'}, status=201)

@api_view(['GET'])
@permission_classes([AllowAny])
def score_popularite_view(request, loi_id):
    try:
        loi = ProjetDeLoi.objects.get(id=loi_id)
        nb_commentaires = loi.commentaires.count()
        nb_signatures = sum(p.signatures.count() for p in loi.petitions.all())
        nb_votes_pour = sum(s.pour for s in loi.sondages.all())
        nb_votes_contre = sum(s.contre for s in loi.sondages.all())
        
        score_total = nb_commentaires + nb_signatures + nb_votes_pour
        total_votes = nb_votes_pour + nb_votes_contre
        pourcentage_soutien = round((nb_votes_pour / total_votes) * 100) if total_votes > 0 else 0
        
        return Response({
            'loi': loi.titre,
            'score_total': score_total,
            'pourcentage_soutien': f"{pourcentage_soutien}%",
            'details': {
                'commentaires': nb_commentaires,
                'signatures_petitions': nb_signatures,
                'votes_pour': nb_votes_pour,
                'votes_contre': nb_votes_contre,
            }
        })
    except ProjetDeLoi.DoesNotExist:
        return Response({'error': 'Loi non trouvée'}, status=404)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_parlementaire_view(request):
    from django.db.models import Count
    total_lois = ProjetDeLoi.objects.count()
    total_citoyens = User.objects.filter(profil__role='citoyen').count()
    total_commentaires = Commentaire.objects.count()
    total_petitions = Petition.objects.count()
    total_signatures = sum(p.signatures.count() for p in Petition.objects.all())
    
    # Statistiques par statut
    stats_db = dict(ProjetDeLoi.objects.values_list('statut').annotate(count=Count('statut')))
    lois_par_statut = {s[0]: stats_db.get(s[0], 0) for s in ProjetDeLoi.STATUT_CHOICES}
    
    # Statistiques par catégorie
    stats_cat_db = dict(ProjetDeLoi.objects.values_list('categorie').annotate(count=Count('categorie')))
    lois_par_categorie = {c[0]: stats_cat_db.get(c[0], 0) for c in ProjetDeLoi.CATEGORIE_CHOICES}
    
    return Response({
        'statistiques_globales': {
            'total_lois': total_lois,
            'total_citoyens': total_citoyens,
            'total_commentaires': total_commentaires,
            'total_petitions': total_petitions,
            'total_signatures': total_signatures,
        },
        'lois_par_statut': lois_par_statut,
        'lois_par_categorie': lois_par_categorie,
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_citoyen_view(request):
    return Response({
        'username': request.user.username,
        'role': 'citoyen'
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def details_statistiques_view(request):
    petitions = Petition.objects.all().order_by('-date_creation')[:10]
    details_petitions = []
    for p in petitions:
        details_petitions.append({
            'id': p.id,
            'titre': p.titre,
            'loi': p.projet.titre if p.projet else 'Générale',
            'createur': p.createur.username,
            'nb_signatures': p.signatures.count(),
            'date': p.date_creation
        })
    return Response({'details_petitions': details_petitions})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def export_pdf_view(request):
    from django.db.models import Count
    # 1. Statistiques Globales
    total_lois = ProjetDeLoi.objects.count()
    total_citoyens = User.objects.filter(profil__role='citoyen').count()
    total_commentaires = Commentaire.objects.count()
    total_petitions = Petition.objects.count()
    total_signatures = sum(p.signatures.count() for p in Petition.objects.all())
    
    # Votes (calculés à partir des sondages)
    total_votes_pour = sum(s.pour for s in Sondage.objects.all())
    total_votes_contre = sum(s.contre for s in Sondage.objects.all())

    statistiques_globales = {
        'total_lois': total_lois,
        'total_citoyens': total_citoyens,
        'total_commentaires': total_commentaires,
        'total_petitions': total_petitions,
        'total_signatures': total_signatures,
        'total_votes_pour': total_votes_pour,
        'total_votes_contre': total_votes_contre,
    }

    # 2. Préoccupations par localité
    preoccupations_par_localite = []
    localites_stats = Preoccupation.objects.values('localite').annotate(total=Count('id'))
    for loc_stat in localites_stats:
        loc_name = loc_stat['localite']
        preocs_objs = Preoccupation.objects.filter(localite=loc_name).order_by('-date_creation')[:5]
        preoccupations_par_localite.append({
            'localite': loc_name,
            'total': loc_stat['total'],
            'preoccupations': [{
                'titre': p.titre,
                'categorie': p.categorie,
                'description': p.description
            } for p in preocs_objs]
        })

    # 3. Sondages
    sondages_data = []
    for s in Sondage.objects.all().order_by('-date_creation')[:10]:
        total = s.pour + s.contre
        sondages_data.append({
            'question': s.question,
            'loi': s.projet.titre if s.projet else 'Générale',
            'votes_pour': s.pour,
            'votes_contre': s.contre,
            'total': total,
            'pct_pour': round((s.pour / total * 100)) if total > 0 else 0,
            'pct_contre': round((s.contre / total * 100)) if total > 0 else 0,
        })

    données = {
        'statistiques_globales': statistiques_globales,
        'preoccupations_par_localite': preoccupations_par_localite,
        'sondages': sondages_data,
        'top_lois_populaires': [] # Supprimé selon souhait utilisateur
    }

    buffer = generer_rapport_pdf(données)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="rapport_civictech.pdf"'
    return response

@api_view(['POST'])
@permission_classes([AllowAny])
def simuler_impact_view(request, loi_id):
    loi = ProjetDeLoi.objects.get(id=loi_id)
    simulation = simuler_impact_loi(loi, request.data.get('profil'), request.data.get('ville'))
    return Response({'simulation': simulation})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def preoccupations_par_localite_view(request):
    from django.db.models import Count
    stats = list(Preoccupation.objects.values('localite').annotate(count=Count('id')))
    return Response(stats)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def analyser_sondage_view(request, sondage_id):
    sondage = Sondage.objects.get(id=sondage_id)
    synthese = analyser_sondage(sondage.question, sondage.pour, sondage.contre)
    return Response({'synthese': synthese})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def synthese_petition_view(request, petition_id):
    petition = Petition.objects.get(id=petition_id)
    commentaires = [c.contenu for c in petition.commentaires.all()]
    synthese = synthese_commentaires_petition(petition.titre, petition.description, commentaires)
    return Response({'synthese': synthese})

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def auto_categoriser_loi_view(request, loi_id):
    loi = ProjetDeLoi.objects.get(id=loi_id)
    categorie = auto_categoriser_loi(loi.titre, loi.contenu)
    loi.categorie = categorie
    loi.save()
    return Response({'categorie': categorie})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analyser_actualite_view(request, actualite_id):
    actualite = ActualiteLegislative.objects.get(id=actualite_id)
    commentaires = [c.contenu for c in actualite.commentaires.all()]
    analyse = analyser_commentaires_actualite(actualite.titre, actualite.description, commentaires)
    return Response({'analyse': analyse})

@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def profil_moi_view(request):
    profil, _ = Profil.objects.get_or_create(utilisateur=request.user)
    if request.method == 'GET': return Response(ProfilMoiSerializer(profil).data)
    serializer = ProfilMoiSerializer(profil, data=request.data, partial=True)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)
    return Response(serializer.errors, status=400)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def changer_mot_de_passe_view(request):
    user = request.user
    if user.check_password(request.data.get('ancien_mot_de_passe')):
        user.set_password(request.data.get('nouveau_mot_de_passe'))
        user.save()
        return Response({'message': 'Succès'})
    return Response({'error': 'Ancien mot de passe incorrect'}, status=400)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mes_commentaires_view(request):
    commentaires = Commentaire.objects.filter(auteur=request.user)
    return Response(CommentaireAvecLoiSerializer(commentaires, many=True).data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mes_petitions_view(request):
    creees = Petition.objects.filter(createur=request.user)
    signees = Petition.objects.filter(signatures=request.user)
    return Response({
        'creees': PetitionSerializer(creees, many=True).data,
        'signees': PetitionSerializer(signees, many=True).data,
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mes_votes_view(request):
    # Sondages auxquels l'utilisateur a voté (statistiques seulement dans ce modèle simplifié)
    return Response({'votes': [], 'total_pour': 0, 'total_contre': 0, 'total_votes': 0})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def mes_preoccupations_view(request):
    preocs = Preoccupation.objects.filter(citoyen=request.user)
    return Response(PreoccupationSerializer(preocs, many=True).data)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def marquer_notifications_lues_view(request):
    Notification.objects.filter(destinataire=request.user, lu=False).update(lu=True)
    return Response({'message': 'OK'})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def stats_citoyen_view(request):
    user = request.user
    return Response({
        'nb_commentaires': Commentaire.objects.filter(auteur=user).count(),
        'nb_petitions_creees': Petition.objects.filter(createur=user).count(),
        'nb_petitions_signees': Petition.objects.filter(signatures=user).count(),
        'nb_preoccupations': Preoccupation.objects.filter(citoyen=user).count(),
        'nb_notifications_non_lues': Notification.objects.filter(destinataire=user, lu=False).count(),
    })

@api_view(['GET'])
@permission_classes([AllowAny])
def global_search_view(request):
    from django.db.models import Q
    query = request.query_params.get('q', '')
    if not query:
        return Response({'lois': [], 'petitions': []})
    
    lois_qs = ProjetDeLoi.objects.filter(
        Q(titre__icontains=query) | 
        Q(description__icontains=query) | 
        Q(contenu__icontains=query)
    ).order_by('-date_depot')[:10]
    
    petitions_qs = Petition.objects.filter(
        Q(titre__icontains=query) | 
        Q(description__icontains=query)
    ).order_by('-date_creation')[:10]
    
    return Response({
        'lois': ProjetDeLoisSerializer(lois_qs, many=True, context={'request': request}).data,
        'petitions': PetitionSerializer(petitions_qs, many=True, context={'request': request}).data
    })