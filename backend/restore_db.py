import os
import django
import json
import re

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import ProjetDeLoi
from difflib import SequenceMatcher

def clean_title(title):
    # Remove obvious trailing junk like URLs or dates added by the scraper
    title = re.sub(r't. .cha gez tous vos codes su.*', '', title, flags=re.IGNORECASE)
    title = re.sub(r'(www\.[a-zA-Z0-9-]+\.[a-zA-Z]{2,})', '', title, flags=re.IGNORECASE)
    
    # Capitalize first
    words = title.lower().split()
    if words:
        words[0] = words[0].capitalize()
    return " ".join(words)

def extract_real_content(text):
    # Look for "L'ASSEMBLEE NATIONALE", "DECRETE", "Article 1", "Article premier"
    patterns = [
        r"(L[\'’]ASSEMBLEE NATIONALE( a adopté|.*?))",
        r"(LE PRESIDENT DE LA REPUBLIQUE(.*?)DECRETE)",
        r"(Article\s*(premier|1er|1\s*)(.*?))"
    ]
    
    earliest_pos = -1
    for p in patterns:
        m = re.search(p, text, flags=re.IGNORECASE | re.DOTALL)
        if m:
            pos = m.start()
            if earliest_pos == -1 or pos < earliest_pos:
                earliest_pos = pos
                
    if earliest_pos != -1 and earliest_pos < 2000:
        return text[earliest_pos:]
        
    return text # Fallback

def run():
    print("Chargement lois_structurees.json...")
    with open('data/lois_structurees.json', 'r', encoding='utf-8') as f:
        lois_json = json.load(f)
        
    print(f"Trouvé {len(lois_json)} éléments dans le JSON.")
    
    db_lois = list(ProjetDeLoi.objects.all())
    print(f"Trouvé {len(db_lois)} lois dans la base de données.")
    
    count = 0
    for l in db_lois:
        best_match = None
        best_ratio = 0
        db_c = l.contenu[:500] if l.contenu else ""
        
        for j in lois_json:
            j_c = j.get('contenu_complet', '')[:500]
            ratio = SequenceMatcher(None, db_c, j_c).ratio()
            if ratio > best_ratio:
                best_ratio = ratio
                best_match = j
                
        if best_match and best_ratio > 0.4:
            original_title = best_match.get('titre', '')
            original_content = best_match.get('contenu_complet', '')
            
            # Clean
            l.titre = clean_title(original_title)
            l.contenu = extract_real_content(original_content)
            
            # Some titles might be extremely ugly and contain URL
            if 'ivoire-juriste' in original_content.lower() and len(l.titre) > 100:
                l.titre = "Loi " + l.titre[:50] + "..."
            
            l.save()
            count += 1
            print(f"Restauré: {l.titre}")
            
    print(f"✅ Terminé ! {count} lois réparées.")

if __name__ == '__main__':
    run()
