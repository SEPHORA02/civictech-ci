import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import ProjetDeLoi
from django.conf import settings

def check_all():
    print("--- Vérification des lois et des fichiers PDF ---")
    print(f"MEDIA_ROOT: {settings.MEDIA_ROOT}")
    
    lois = ProjetDeLoi.objects.all()
    print(f"Total lois: {lois.count()}")
    
    missing_files = []
    numeric_titles = []
    
    for l in lois:
        # Check title
        if any(char.isdigit() for char in l.titre) and len(l.titre) < 10:
             numeric_titles.append(f"ID {l.id}: {l.titre}")
             
        # Check PDF
        if l.pdf_file:
            path = l.pdf_file.path
            if not os.path.exists(path):
                missing_files.append(f"ID {l.id} ({l.titre}) -> {path}")
        else:
            missing_files.append(f"ID {l.id} ({l.titre}) -> AUCUN PDF ASSIGNÉ")

    print(f"\nLois avec titres courts/numériques ({len(numeric_titles)}):")
    for nt in numeric_titles[:10]:
        print(nt)
        
    print(f"\nPDFs introuvables ou manquants ({len(missing_files)}):")
    for mf in missing_files[:20]:
        print(mf)

if __name__ == '__main__':
    check_all()
