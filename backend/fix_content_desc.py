import os
import django
import re

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()
from core.models import ProjetDeLoi

def clean_content_and_desc(l):
    lines = l.contenu.split('\n')
    new_lines = []
    found_start = False
    
    # We want to skip all lines until we find a real paragraph or an Article.
    # We especially want to skip all-caps blocks at the beginning.
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
            
        if not found_start:
            # If line is mostly uppercase and short-medium length, it's likely part of the header.
            letters = [c for c in stripped if c.isalpha()]
            if not letters:
                continue
            
            upper_ratio = sum(1 for c in letters if c.isupper()) / len(letters)
            
            # If we find "Article", "Titre", etc., we definitely found the start.
            if re.search(r'^(Article|Titre|Chapitre|Section)', stripped, re.IGNORECASE):
                found_start = True
            # Or if we find a long line that is mostly lowercase, it's a real paragraph.
            elif len(stripped) > 50 and upper_ratio < 0.5:
                found_start = True
            
            if not found_start:
                continue
        
        new_lines.append(stripped)
        
    contenu_propre = '\n'.join(new_lines).strip()
    l.contenu = contenu_propre
    
    # Description: the user wants it "petite".
    # We'll take the first 150 chars of the cleaned content, or use a generic one if it's still ugly.
    if not contenu_propre:
        l.description = f"Détails du projet de loi : {l.titre}"
        return

    # Take the first 2-3 lines for a short preview
    preview_lines = []
    current_len = 0
    for line in new_lines:
        if re.search(r'^(Article|Titre|Chapitre|Section)', line, re.IGNORECASE) and current_len > 0:
            break
        preview_lines.append(line)
        current_len += len(line)
        if current_len > 150:
            break
            
    short_desc = " ".join(preview_lines).strip()
    if len(short_desc) > 160:
        short_desc = short_desc[:157] + "..."
    
    # Final check: if description is still mostly uppercase, clean it.
    desc_letters = [c for c in short_desc if c.isalpha()]
    if desc_letters and (sum(1 for c in desc_letters if c.isupper()) / len(desc_letters)) > 0.5:
        short_desc = short_desc.capitalize()

    l.description = short_desc

def run():
    lois = ProjetDeLoi.objects.all()
    count = 0
    for l in lois:
        clean_content_and_desc(l)
        l.save()
        count += 1
    print(f"✅ {count} contenus allégés et descriptions réduites avec succès !")

if __name__ == '__main__':
    run()
