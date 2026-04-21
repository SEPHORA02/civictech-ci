import os
import django
import re

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()
from core.models import ProjetDeLoi

def clean_text(text):
    lines = text.split('\n')
    cleaned_lines = []
    
    spam_patterns = [
        r'REPUBLIQUE DE COTE D[\'’]IVOIRE',
        r'UNION\s*-\s*DISCIPLINE\s*-\s*TRAVAIL',
        r'JOURNAL OFFICIEL',
        r'NUMERO SPECIAL',
        r'PRIX DE VENTE',
        r'ABONNEMENT',
        r'CAPTEAO',
        r'voie ordinaire',
        r'voie a.rienne',
        r'Service des Journaux officiels',
        r'La ligne d.compos.e',
        r'Mancs compris',
        r'paraissant les lundi',
        r'Adresser les demandes',
        r'¥',
        r'1 T A',
        r'Z S r lL',
        r'SOIXANTIEME ANNEE',
        r'CINQUANTE'
    ]
    regex = re.compile('|'.join(spam_patterns), re.IGNORECASE)
    
    start_index = 0
    # Try to find exactly where the actual law begins. Usually "LOI N°", "LE PRESIDENT", "L'ASSEMBLEE"
    for i, line in enumerate(lines[:120]):
        # Si on trouve LOI N° ou ORDONNANCE N°
        if re.search(r'^(LOI|ORDONNANCE)\s*N[°o]', line.strip(), re.IGNORECASE):
            if i > 2:
                start_index = max(0, i - 1)
                break

    for i in range(start_index, len(lines)):
        line = lines[i].strip()
        if not line:
            continue
        # Skip spam lines (only if they are short, to avoid skipping big paragraphs accidentally)
        if regex.search(line) and len(line) < 150:
            continue
        cleaned_lines.append(line)
        
    return '\n'.join(cleaned_lines).strip()

def clean_title(title):
    # Remove obvious spam
    title = re.sub(r'1 T A.*?[A-Z]+', '', title, flags=re.IGNORECASE)
    title = re.sub(r'¥.*?IVOIRE', '', title, flags=re.IGNORECASE)
    title = re.sub(r'JOURNAL OFFICIEL.*', '', title, flags=re.IGNORECASE)
    title = re.sub(r'NUMERO SPECIAL.*', '', title, flags=re.IGNORECASE)
    title = re.sub(r'ABONNEMENT.*', '', title, flags=re.IGNORECASE)
    title = re.sub(r'L’ASSEMBLEE NATIONALE.*', '', title, flags=re.IGNORECASE)
    title = re.sub(r'LE PRESIDENT DE LA REPUBLIQUE.*', '', title, flags=re.IGNORECASE)
    
    # Remove standalone weird characters
    title = re.sub(r'[¥|Z|S|r|lL]', ' ', title)
    
    title = ' '.join(title.split())
    if len(title) > 100:
        title = title[:100] + '...'
    
    if not title.strip() or len(title) < 5:
        return "Loi de la République de Côte d'Ivoire"
        
    # Capitalize cleanly
    return title.capitalize()

def run():
    lois = ProjetDeLoi.objects.all()
    count = 0
    for l in lois:
        old_t = l.titre
        
        # Appliquer le nettoyage
        l.titre = clean_title(l.titre)
        l.contenu = clean_text(l.contenu)
        
        l.save()
        count += 1
        
    print(f"✅ {count} lois nettoyées en profondeur (titres et contenus débarrassés de l'en-tête PDF).")

if __name__ == '__main__':
    run()
