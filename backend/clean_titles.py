import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import ProjetDeLoi

def clean_title(title):
    # Remove excessive newlines and normalize spaces
    title = " ".join(title.split())
    # If it is mostly uppercase, make it capitalize instead of ALL CAPS
    if sum(1 for c in title if c.isupper()) > len(title) * 0.4:
        title = title.capitalize()
    
    # Remove weird fragments at the beginning like "LOI " or "PORTANT " if it's too repetitive
    if title.lower().startswith('loi '):
        # We assume they already have the number elsewhere, but let's keep it clean
        pass
        
    return title

def clean_all_titles():
    lois = ProjetDeLoi.objects.all()
    count = 0
    for l in lois:
        new_title = clean_title(l.titre)
        if new_title != l.titre:
            l.titre = new_title
            
        # Update specific miscategorized values strictly mapped
        if l.categorie == 'justice':
            l.categorie = 'securite'
        elif l.categorie == 'institutions':
            l.categorie = 'gouvernance'
            
        l.save()
        count += 1
    print(f"{count} titres nettoyés et mis à jour !")

if __name__ == '__main__':
    clean_all_titles()
