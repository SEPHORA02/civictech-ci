from django.db import models
from django.contrib.auth.models import User

# LOCALITES 
LOCALITES_CHOICES = [
    ('abidjan', 'Abidjan'),
    ('bouake', 'Bouaké'),
    ('yamoussoukro', 'Yamoussoukro'),
    ('daloa', 'Daloa'),
    ('san_pedro', 'San-Pédro'),
    ('korhogo', 'Korhogo'),
    ('man', 'Man'),
    ('gagnoa', 'Gagnoa'),
    ('soubre', 'Soubré'),
    ('dabou', 'Dabou'),
    ('odienne', 'Odienné'),
    ('bondoukou', 'Bondoukou'),
    ('touba', 'Touba'),
    ('sinfra', 'Sinfra'),
    ('fresco', 'Fresco'),
    ('tengrela', 'Tengrela'),
    ('dimbokro', 'Dimbokro'),
    ('sassandra', 'Sassandra'),
    ('autre', 'Autre'),
]

# Profil utilisateur
class Profil(models.Model):
    ROLE_CHOICES = [
        ('citoyen', 'Citoyen'),
        ('parlementaire', 'Parlementaire'),
        ('admin', 'Administrateur'),
    ]
    utilisateur = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profil')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='citoyen')
    photo = models.ImageField(upload_to='photos/', blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    telephone = models.CharField(max_length=20, blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    localite = models.CharField(max_length=50, choices=LOCALITES_CHOICES, blank=True, null=True)
    abonnement_resume = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.utilisateur.username} - {self.role}"

# Projet de Loi
class ProjetDeLoi(models.Model):
    STATUT_CHOICES = [
        ('en_discussion', 'En discussion'),
        ('depot', 'Dépôt'),
        ('commission', 'En commission'),
        ('vote', 'En vote'),
        ('adopte', 'Adopté'),
        ('rejete', 'Rejeté'),
        ('promulgue', 'Promulgué'),
    ]
    CATEGORIE_CHOICES = [
        ('gouvernance', 'Gouvernance & Institutions'),
        ('economie', 'Économie & Finances'),
        ('social', 'Affaires Sociales & Famille'),
        ('sante', 'Santé Publique'),
        ('education', 'Éducation & Enseignement'),
        ('securite', 'Justice & Sécurité'),
        ('environnement', 'Environnement & Ressources'),
        ('autre', 'Autre'),
    ]
    titre = models.CharField(max_length=200)
    description = models.TextField()
    contenu = models.TextField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_discussion')
    categorie = models.CharField(max_length=20, choices=CATEGORIE_CHOICES, default='autre')
    resume_ia = models.TextField(blank=True, null=True)
    date_depot = models.DateField(auto_now_add=True)
    date_mise_a_jour = models.DateTimeField(auto_now=True)
    
    # NOUVEAUX CHAMPS PDF & RAG
    pdf_file = models.FileField(upload_to='pdfs/', null=True, blank=True)
    extraction_reussie = models.BooleanField(default=False)

    def __str__(self):
        return self.titre

# Commentaire
class Commentaire(models.Model):
    projet = models.ForeignKey(ProjetDeLoi, on_delete=models.CASCADE, related_name='commentaires', null=True, blank=True)
    petition = models.ForeignKey('Petition', on_delete=models.CASCADE, related_name='commentaires', null=True, blank=True)
    auteur = models.ForeignKey(User, on_delete=models.CASCADE)
    contenu = models.TextField()
    sentiment = models.CharField(max_length=20, blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Commentaire de {self.auteur}"

# Pétition
class Petition(models.Model):
    projet = models.ForeignKey(ProjetDeLoi, on_delete=models.CASCADE, related_name='petitions', null=True, blank=True)
    titre = models.CharField(max_length=200)
    description = models.TextField()
    createur = models.ForeignKey(User, on_delete=models.CASCADE)
    date_creation = models.DateTimeField(auto_now_add=True)
    signatures = models.ManyToManyField(User, related_name='petitions_signees', blank=True)

    def __str__(self):
        return self.titre

# Sondage
class Sondage(models.Model):
    projet = models.ForeignKey(ProjetDeLoi, on_delete=models.CASCADE, related_name='sondages', null=True, blank=True)
    question = models.CharField(max_length=300)
    pour = models.IntegerField(default=0)
    contre = models.IntegerField(default=0)
    date_creation = models.DateTimeField(auto_now_add=True)
    cree_par = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='sondages_crees')
    votants_pour = models.ManyToManyField(User, related_name='sondages_votes_pour', blank=True)
    votants_contre = models.ManyToManyField(User, related_name='sondages_votes_contre', blank=True)

    def __str__(self):
        return self.question

# Notification
class Notification(models.Model):
    destinataire = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    lu = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification pour {self.destinataire.username}"

# Conversation Chatbot
class ConversationChatbot(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='conversations')
    question = models.TextField()
    reponse = models.TextField()
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Conversation de {self.utilisateur.username}"

# Préoccupation
class Preoccupation(models.Model):
    citoyen = models.ForeignKey(User, on_delete=models.CASCADE)
    titre = models.CharField(max_length=200)
    description = models.TextField()
    localite = models.CharField(max_length=50, choices=LOCALITES_CHOICES)
    categorie = models.CharField(max_length=20, choices=ProjetDeLoi.CATEGORIE_CHOICES, default='autre')
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.titre} - {self.localite}"

# Actualité Législative
class ActualiteLegislative(models.Model):
    titre = models.CharField(max_length=300)
    description = models.TextField()
    projet = models.ForeignKey(ProjetDeLoi, on_delete=models.SET_NULL, related_name='actualites', null=True, blank=True)
    auteur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='actualites')
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.titre} — {self.auteur.username}"

# Commentaire sur une Actualité
class CommentaireActualite(models.Model):
    actualite = models.ForeignKey(ActualiteLegislative, on_delete=models.CASCADE, related_name='commentaires')
    auteur = models.ForeignKey(User, on_delete=models.CASCADE)
    contenu = models.TextField()
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Commentaire de {self.auteur.username} sur {self.actualite.titre}"