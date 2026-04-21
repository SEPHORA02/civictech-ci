import os
import django
import re

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import ProjetDeLoi
from django.conf import settings

def final_cleanup():
    pdf_dir = os.path.join(settings.BASE_DIR, 'data', 'pdfs')
    files_on_disk = os.listdir(pdf_dir)
    lois = ProjetDeLoi.objects.all()
    
    print(f"Bilan initial : {lois.count()} lois.")
    
    for l in lois:
        # 1. Nettoyer les titres numériques ou moches
        if re.match(r'^[\d\s\-_]+$', l.titre) or len(l.titre) < 5:
            if l.pdf_file:
                filename = os.path.basename(str(l.pdf_file)).replace('.pdf', '')
                new_titre = filename.replace('_', ' ').replace('-', ' ').title()
                new_titre = re.sub(r'^(Loi|Decret|Arrete)\s*\d*\s*', '', new_titre, flags=re.I).strip()
                if not new_titre: new_titre = f"Loi {l.titre}"
                print(f"RE-NAMING: {l.titre} -> {new_titre}")
                l.titre = new_titre
        
        # 2. Fixer les PDFs manquants persistants
        if l.pdf_file:
            path = l.pdf_file.path
            if not os.path.exists(path):
                filename = os.path.basename(str(l.pdf_file))
                # Recherche exhaustive avec tolerance extension
                match = None
                for f in files_on_disk:
                    if f.lower().startswith(filename.lower().split('.')[0]):
                        match = f
                        break
                if match:
                    l.pdf_file = os.path.join('pdfs', match)
                    print(f"FIXED MISSING: {l.titre} -> {match}")
                else:
                    # Si vraiment introuvable, on essaye de trouver par le titre
                    for f in files_on_disk:
                         if l.titre.lower() in f.lower() or f.lower().replace('.pdf','') in l.titre.lower():
                             l.pdf_file = os.path.join('pdfs', f)
                             print(f"FUZZY FIXED: {l.titre} -> {f}")
                             break
        
        l.save()

    # Mark as extracted
    for l in ProjetDeLoi.objects.filter(pdf_file__isnull=False):
        if os.path.exists(l.pdf_file.path):
            l.extraction_reussie = True
            l.save()

if __name__ == '__main__':
    final_cleanup()
