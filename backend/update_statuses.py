import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import ProjetDeLoi

def update_data():
    # 1. Renommer la loi spécifique
    lois_a_renommer = ProjetDeLoi.objects.filter(titre__icontains="Ceci est une copie")
    for l in lois_a_renommer:
        print(f"Renommé: '{l.titre}' -> 'Loi sur les douanes'")
        l.titre = "Loi sur les douanes"
        l.save()

    # 2. Mettre toutes les lois en 'promulgue'
    updated = ProjetDeLoi.objects.all().update(statut='promulgue')
    print(f"Mis à jour {updated} lois avec le statut 'promulgue'.")

if __name__ == '__main__':
    update_data()
