import os
import django
import sys

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import ProjetDeLoi

def fix():
    # 1. Update ID 1 (The law with polls/petitions)
    try:
        l1 = ProjetDeLoi.objects.get(id=1)
        old_titre = l1.titre
        l1.titre = "Loi n° 2015-365 du 17 septembre 2015 portant modification de la loi n° 95-696 sur l'enseignement"
        l1.categorie = "education"
        l1.pdf_file = "pdfs/LOI N° 2015-365 DU 17 SEPTEMBRE 2015 PORTANT MODIFICATION DE LA LOI N° 95-696 SUR EDUCATION.pdf"
        l1.save()
        print(f"Updated Law ID 1: '{old_titre}' -> '{l1.titre}'")
    except ProjetDeLoi.DoesNotExist:
        print("ERROR: Law ID 1 not found")

    # 2. Delete ID 196 (The duplicate Education law)
    try:
        l196 = ProjetDeLoi.objects.get(id=196)
        l196.delete()
        print("Deleted duplicate law ID 196.")
    except ProjetDeLoi.DoesNotExist:
        print("Law ID 196 not found.")

    # 3. Handle Biometry Law (ID 46)
    try:
        l46 = ProjetDeLoi.objects.get(id=46)
        l46.categorie = "securite"
        l46.save()
        print(f"Confirmed Law ID 46: '{l46.titre}' is in category 'securite'.")
    except ProjetDeLoi.DoesNotExist:
        # Fallback: check any biometric law
        bios = ProjetDeLoi.objects.filter(titre__icontains='biometrique')
        for b in bios:
            b.categorie = "securite"
            b.save()
            print(f"Updated Law ID {b.id}: '{b.titre}' to securite.")

if __name__ == "__main__":
    fix()
