from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Preoccupation, Profil, ProjetDeLoi, Commentaire, Petition,
    Sondage, Notification, ConversationChatbot,
    ActualiteLegislative, CommentaireActualite
)

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']

class ProfilSerializer(serializers.ModelSerializer):
    utilisateur = UserSerializer(read_only=True)
    class Meta:
        model = Profil
        fields = '__all__'

class ProjetDeLoisSerializer(serializers.ModelSerializer):
    nb_commentaires = serializers.SerializerMethodField()
    nb_signatures = serializers.SerializerMethodField()
    nb_votes_pour = serializers.SerializerMethodField()
    nb_votes_contre = serializers.SerializerMethodField()
    nb_petitions = serializers.SerializerMethodField()
    pourcentage_soutien = serializers.SerializerMethodField()

    def get_nb_commentaires(self, obj):
        return obj.commentaires.count()

    def get_nb_signatures(self, obj):
        return sum(p.signatures.count() for p in obj.petitions.all())

    def get_nb_votes_pour(self, obj):
        return sum(s.pour for s in obj.sondages.all())

    def get_nb_votes_contre(self, obj):
        return sum(s.contre for s in obj.sondages.all())

    def get_nb_petitions(self, obj):
        return obj.petitions.count()

    def get_pourcentage_soutien(self, obj):
        votes_pour = sum(s.pour for s in obj.sondages.all())
        votes_contre = sum(s.contre for s in obj.sondages.all())
        total = votes_pour + votes_contre
        if total == 0:
            return 0
        return round((votes_pour / total) * 100)

    class Meta:
        model = ProjetDeLoi
        fields = [
            'id', 'titre', 'description', 'contenu', 'statut', 'categorie',
            'resume_ia', 'date_depot', 'date_mise_a_jour',
            'pdf_file', 'extraction_reussie',
            'nb_commentaires', 'nb_signatures', 'nb_votes_pour', 
            'nb_votes_contre', 'nb_petitions', 'pourcentage_soutien'
        ]

class CommentaireSerializer(serializers.ModelSerializer):
    auteur = UserSerializer(read_only=True)
    class Meta:
        model = Commentaire
        fields = '__all__'

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = '__all__'

class ConversationChatbotSerializer(serializers.ModelSerializer):
    class Meta:
        model = ConversationChatbot
        fields = '__all__'

class PreoccupationSerializer(serializers.ModelSerializer):
    citoyen = UserSerializer(read_only=True)
    class Meta:
        model = Preoccupation
        fields = '__all__'

class SondageSerializer(serializers.ModelSerializer):
    loi_titre = serializers.SerializerMethodField()
    loi_id = serializers.SerializerMethodField()
    mon_vote = serializers.SerializerMethodField()

    def get_loi_titre(self, obj):
        return obj.projet.titre if obj.projet else None
    def get_loi_id(self, obj):
        return obj.projet.id if obj.projet else None
    def get_mon_vote(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return None
        if request.user in obj.votants_pour.all():
            return 'pour'
        if request.user in obj.votants_contre.all():
            return 'contre'
        return None

    class Meta:
        model = Sondage
        fields = '__all__'

class CommentairePetitionSerializer(serializers.ModelSerializer):
    auteur_nom = serializers.SerializerMethodField()
    def get_auteur_nom(self, obj):
        return obj.auteur.username if obj.auteur else 'Anonyme'
    class Meta:
        model = Commentaire
        fields = ['id', 'auteur', 'auteur_nom', 'contenu', 'date_creation', 'petition']

class PetitionSerializer(serializers.ModelSerializer):
    createur = UserSerializer(read_only=True)
    nombre_signatures = serializers.SerializerMethodField()
    a_deja_signe = serializers.SerializerMethodField()
    commentaires = CommentairePetitionSerializer(many=True, read_only=True)
    loi_titre = serializers.SerializerMethodField()
    createur_nom = serializers.SerializerMethodField()

    class Meta:
        model = Petition
        fields = '__all__'

    def get_nombre_signatures(self, obj):
        return obj.signatures.count()
    def get_a_deja_signe(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return request.user in obj.signatures.all()
    def get_loi_titre(self, obj):
        return obj.projet.titre if obj.projet else None
    def get_createur_nom(self, obj):
        return obj.createur.username if obj.createur else 'Anonyme'

class ProfilMoiSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='utilisateur.username', read_only=True)
    email = serializers.EmailField(source='utilisateur.email')
    first_name = serializers.CharField(source='utilisateur.first_name', allow_blank=True)
    last_name = serializers.CharField(source='utilisateur.last_name', allow_blank=True)

    class Meta:
        model = Profil
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'role', 'telephone', 'bio', 'localite', 'abonnement_resume',
            'date_creation'
        ]

    def update(self, instance, validated_data):
        user_data = validated_data.pop('utilisateur', {})
        user = instance.utilisateur
        if 'email' in user_data: user.email = user_data['email']
        if 'first_name' in user_data: user.first_name = user_data['first_name']
        if 'last_name' in user_data: user.last_name = user_data['last_name']
        user.save()
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        return instance

class CommentaireAvecLoiSerializer(serializers.ModelSerializer):
    loi_titre = serializers.SerializerMethodField()
    loi_id = serializers.SerializerMethodField()
    petition_titre = serializers.SerializerMethodField()

    def get_loi_titre(self, obj):
        return obj.projet.titre if obj.projet else None
    def get_loi_id(self, obj):
        return obj.projet.id if obj.projet else None
    def get_petition_titre(self, obj):
        return obj.petition.titre if obj.petition else None

    class Meta:
        model = Commentaire
        fields = ['id', 'contenu', 'date_creation', 'loi_titre', 'loi_id', 'petition_titre']

class CommentaireActualiteSerializer(serializers.ModelSerializer):
    auteur_nom = serializers.SerializerMethodField()
    def get_auteur_nom(self, obj):
        return obj.auteur.username if obj.auteur else 'Anonyme'
    class Meta:
        model = CommentaireActualite
        fields = ['id', 'actualite', 'auteur', 'auteur_nom', 'contenu', 'date_creation']
        read_only_fields = ['auteur']

class ActualiteLegislativeSerializer(serializers.ModelSerializer):
    auteur_nom = serializers.SerializerMethodField()
    loi_titre = serializers.SerializerMethodField()
    nb_commentaires = serializers.SerializerMethodField()
    commentaires = CommentaireActualiteSerializer(many=True, read_only=True)

    def get_auteur_nom(self, obj):
        return obj.auteur.username if obj.auteur else 'Anonyme'
    def get_loi_titre(self, obj):
        return obj.projet.titre if obj.projet else None
    def get_nb_commentaires(self, obj):
        return obj.commentaires.count()

    class Meta:
        model = ActualiteLegislative
        fields = [
            'id', 'titre', 'description', 'projet',
            'loi_titre', 'auteur', 'auteur_nom',
            'date_creation', 'nb_commentaires', 'commentaires'
        ]
        read_only_fields = ['auteur']