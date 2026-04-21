import os
import django

import sys
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import ProjetDeLoi

def run():
    # Update biometrie
    ProjetDeLoi.objects.filter(titre__icontains='biometrique').update(categorie='securite')
    print("Updated biometrie laws.")
    
    # Create education law if not exists
    if not ProjetDeLoi.objects.filter(titre="Loi portant orientation de l'Éducation Nationale").exists():
        l = ProjetDeLoi.objects.create(
            titre="Loi portant orientation de l'Éducation Nationale",
            description="Cadre législatif pour l'éducation nationale en Côte d'Ivoire.",
            contenu="Contenu du document à découvrir.",
            categorie='education',
            statut='en_discussion'
        )
        l.pdf_file = 'pdfs/LOI PORTANT EDUCATION NATIONALE - COPIE.pdf'
        l.save()
        print(f"Created Education law ID: {l.id}")
    else:
        print("Education law already exists.")

if __name__ == "__main__":
    run()
