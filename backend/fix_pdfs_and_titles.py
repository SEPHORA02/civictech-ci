import os
import django
import re

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import ProjetDeLoi
from django.conf import settings

def fix_everything():
    pdf_dir = os.path.join(settings.BASE_DIR, 'data', 'pdfs')
    files_on_disk = os.listdir(pdf_dir)
    
    # 1. Fix Missing PDFs
    lois = ProjetDeLoi.objects.all()
    fixed_paths = 0
    
    for l in lois:
        if l.pdf_file:
            path = l.pdf_file.path
            if not os.path.exists(path):
                filename = os.path.basename(str(l.pdf_file))
                # Try fuzzy matching filename
                best_match = None
                for f in files_on_disk:
                    if f.lower() == filename.lower():
                        best_match = f
                        break
                
                if not best_match:
                    # Try matching by first few words of title
                    clean_titre = l.titre.lower().replace('loi', '').strip()[:20]
                    for f in files_on_disk:
                        if clean_titre in f.lower():
                            best_match = f
                            break
                            
                if best_match:
                    l.pdf_file = os.path.join('pdfs', best_match)
                    l.save()
                    fixed_paths += 1
                    print(f"FIXED PATH: ID {l.id} | {l.titre} -> {best_match}")

    # 2. Fix Titles
    fixed_titles = 0
    for l in lois:
        # If title is just a number or very short, try to get it from PDF filename
        if (l.titre.replace('-','').replace(' ','').isdigit() or len(l.titre) < 5) and l.pdf_file:
            filename = os.path.basename(str(l.pdf_file)).replace('.pdf', '')
            # Clean filename to make it a title
            new_titre = filename.replace('_', ' ').replace('-', ' ').title()
            if new_titre != l.titre:
                print(f"FIXED TITLE: ID {l.id} | {l.titre} -> {new_titre}")
                l.titre = new_titre
                l.save()
                fixed_titles += 1

    print(f"\nRÉSUMÉ : {fixed_paths} chemins corrigés, {fixed_titles} titres améliorés.")

if __name__ == '__main__':
    fix_everything()
