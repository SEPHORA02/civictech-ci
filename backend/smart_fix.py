import os
import django
import re
from difflib import SequenceMatcher

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import ProjetDeLoi
from django.conf import settings

def clean_name(name):
    if not name: return ""
    name = name.lower().replace('.pdf', '')
    name = re.sub(r'[^a-z0-9]', ' ', name)
    return " ".join(name.split())

def match_score(a, b):
    return SequenceMatcher(None, clean_name(a), clean_name(b)).ratio()

def fix_all():
    pdf_dir = os.path.join(settings.BASE_DIR, 'data', 'pdfs')
    files = os.listdir(pdf_dir)
    lois = ProjetDeLoi.objects.all()
    
    print(f"Audit: {len(files)} fichiers, {lois.count()} lois.")
    
    for l in lois:
        current_title = l.titre
        best_match = None
        best_score = 0
        
        # Priority 1: Exact numeric match (often laws have a number like 2014-138)
        numbers_in_title = re.findall(r'(\d+)', current_title)
        if numbers_in_title:
            for f in files:
                for num in numbers_in_title:
                    if len(num) >= 3 and num in f:
                        best_match = f
                        best_score = 0.9 # Good enough for numeric match
                        break
        
        # Priority 2: Fuzzy match if Priority 1 failed or to confirm
        if best_score < 0.8:
            for f in files:
                score = match_score(current_title, f)
                if score > best_score:
                    best_score = score
                    best_match = f
        
        # Apply Fixes
        if best_match and best_score > 0.4:
            # Update PDF path
            l.pdf_file = os.path.join('pdfs', best_match)
            
            # Improve Title if current is poor
            current_is_poor = (len(current_title) < 6 or current_title.isdigit() or '-' in current_title and len(current_title) < 10)
            if current_is_poor:
                new_title = best_match.replace('.pdf', '').replace('_', ' ').replace('-', ' ').title()
                # Remove common prefixes like 'Loi N' or 'Decret'
                new_title = re.sub(r'^(Loi|Decret|Arrete)\s*N\s*\d*\s*', '', new_title, flags=re.I).strip()
                if len(new_title) > len(current_title):
                    print(f"UPGRADING ID {l.id}: '{current_title}' -> '{new_title}' (via {best_match})")
                    l.titre = new_title
                else:
                    print(f"LINKING ID {l.id}: '{current_title}' -> {best_match}")
            else:
                print(f"LINKING ID {l.id}: '{current_title}' -> {best_match}")
            
            l.save()
        else:
             print(f"WARNING: No match for ID {l.id} ({current_title})")

    print("\nExtraction réussie pour les nouvelles lois...")
    # Update extraction_reussie if PDF is now linked and exists
    for l in ProjetDeLoi.objects.filter(pdf_file__isnull=False):
        if os.path.exists(l.pdf_file.path):
             l.extraction_reussie = True
             l.save()

if __name__ == '__main__':
    fix_all()
