import os
import django
import re

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()
from core.models import ProjetDeLoi

def clean_titles():
    lois = ProjetDeLoi.objects.all()
    count = 0
    for l in lois:
        content = l.contenu[:1000].replace('\n', ' ')
        
        # Regex to find "PORTANT ..." or "RELATIVE A ..." or "INSTITUANT ..."
        # Usually followed by the title and then it stops at some point, or we grab up to 150 chars.
        match = re.search(r'(portant|relative à|relatif à|relative a|relatif a|instituant)\s+(.*?)(?:l’assemblée|le président|décrète|vu|le conseil|article|titre 1|\.$)', content, re.IGNORECASE)
        
        new_title = l.titre
        
        if match:
            mot_cle = match.group(1).lower()
            sujet = match.group(2).strip()
            # Limit length to avoid eating up the whole document
            if len(sujet) > 200:
                sujet = sujet[:200]
            
            sujet_clean = " ".join(sujet.split()).lower()
            
            # Construct beautiful title
            new_title = f"{mot_cle} {sujet_clean}".capitalize()
        else:
            # Fallback simple cleaning
            # Just lowercase everything and capitalize first word
            words = l.titre.split()
            if words:
                words = [w.lower() for w in words]
                words[0] = words[0].capitalize()
                new_title = " ".join(words)

        if new_title != l.titre:
            print(f"Ancien: {l.titre}")
            print(f"Nouveau: {new_title}\n")
            l.titre = new_title
            
        # Ensure category labels match perfectly in DB (fail-safe)
        if l.categorie == 'justice' or l.categorie == 'sécurité':
            l.categorie = 'securite'
        elif l.categorie == 'institutions':
            l.categorie = 'gouvernance'
            
        l.save()
        count += 1
    
    print(f"✅ {count} lois formatées avec beauté")

if __name__ == '__main__':
    clean_titles()
