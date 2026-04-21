import os
import django
import re

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()
from core.models import ProjetDeLoi

def is_noise(text):
    if not text.strip():
        return True
    
    # Check for junk density (unusual balance of punctuation vs letters)
    letters = [c for c in text if c.isalpha()]
    total = len(text.strip())
    if total == 0: return True
    
    alpha_ratio = len(letters) / total
    # If less than 40% of the line is alphabetical, and it's not a short header like "Art. 1"
    if alpha_ratio < 0.4 and len(text) > 10:
        return True
        
    # Check for weird character clusters or typical PDF margin noise
    noise_patterns = [
        r'[~¥\$%\^\|\<\>\\/]{2,}',
        r'[\.\, \-\_\'\"]{5,}', # Streaks of dots/dashes
        r'ordm~i,~', # Specific junk from user example
        r'hllnc Ikcomf', # Specific junk from user example
        r'CAl\'"ft,A', # Specific junk from user example
        r'ABONNEMENT ET INSERTIONS', 
        r'PRIX DE VENTE',
        r'Service des Journaux officiels'
    ]
    if any(re.search(p, text, re.IGNORECASE) for p in noise_patterns):
        return True
        
    return False

def clean_law(l):
    # 1. Clean Title
    l.titre = re.sub(r'[~¥\$%\^\|\<\>\\/]', '', l.titre).strip()
    l.titre = " ".join(l.titre.split())

    # 2. Clean Content
    lines = l.contenu.split('\n')
    cleaned_lines = []
    
    found_start = False
    for line in lines:
        s = line.strip()
        if not s: continue
        
        # Detect start (don't skip real content)
        if not found_start:
             # Very specific legal markers that mean "actual content starts here"
             if re.search(r'^(TITRE\s+[I1V]|CHAPITRE\s+[I1V]|Article\s*1|Article\s*premier|L[\'’]ASSEMBLEE NATIONALE|LE PRESIDENT DE LA REPUBLIQUE(.*?)promulgue)', s, re.IGNORECASE):
                 found_start = True
             
             if not found_start:
                 continue
        
        # Skip noise lines even after start found (e.g. random OCR errors at the end of pages)
        if is_noise(s):
            continue
            
        cleaned_lines.append(s)
    
    l.contenu = "\n".join(cleaned_lines)
    
    # 3. Clean Description (Extreme one-liner)
    desc = ""
    for line in cleaned_lines:
        if len(line) > 40 and not re.search(r'^(Article|Titre|Chapitre|Section)', line, re.IGNORECASE):
            desc = line
            break
    
    if not desc and cleaned_lines:
        desc = cleaned_lines[0]
        
    if not desc:
        desc = f"Projet de loi lié à : {l.titre}"
        
    # Truncate and clean for a one-liner
    desc = desc.split('.')[0]
    desc = re.sub(r'[~¥\$%\^\|\<\>\\/]', '', desc).strip()
    if len(desc) > 100:
        desc = desc[:97] + "..."
    
    l.description = desc.strip()

def run():
    laws = ProjetDeLoi.objects.all()
    count = 0
    for l in laws:
        clean_law(l)
        l.save()
        count += 1
    print(f"✅ {count} lois ont été aseptisées et re-formatées.")

if __name__ == '__main__':
    run()
