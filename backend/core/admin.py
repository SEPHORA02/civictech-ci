from django.contrib import admin
from .models import ProjetDeLoi

@admin.register(ProjetDeLoi)
class ProjetDeLoiAdmin(admin.ModelAdmin):
    # Champs à afficher dans la liste
    list_display = (
        'titre',
        'statut',
        'categorie',
        'date_depot',
        'date_mise_a_jour',
    )
    
    # Filtres sur la droite
    list_filter = (
        'statut',
        'categorie',
        'date_depot',
    )
    
    # Champs de recherche
    search_fields = (
        'titre',
        'description',
        'contenu',
    )
    
    # Tri par défaut (du plus récent au plus ancien)
    ordering = ('-date_mise_a_jour',)
    
    # Champs en lecture seule (auto-remplis)
    readonly_fields = ('date_depot', 'date_mise_a_jour')
    
    # Organisation du formulaire d'édition
    fieldsets = (
        ('Informations générales', {
            'fields': ('titre', 'description', 'contenu')
        }),
        ('Classification', {
            'fields': ('statut', 'categorie')
        }),
        ('IA et dates', {
            'fields': ('resume_ia', 'date_depot', 'date_mise_a_jour')
        }),
    )