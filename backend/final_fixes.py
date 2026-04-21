import os
import django
import json
import re

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()
from core.models import ProjetDeLoi
from difflib import SequenceMatcher

def clean_filename_to_title(filename):
    name = filename.replace('.pdf', '')
    name = name.replace('_', ' ')
    
    # Remove leading dates "2014-03-24" or "24-03-2014"
    name = re.sub(r'^\d{4}-\d{2}-\d{2}\s+', '', name)
    name = re.sub(r'^\d{2}-\d{2}-\d{4}\s+', '', name)
    
    # Format "L2014-138" or "LOI N 2014" -> "Loi n° 2014-138 :"
    name = re.sub(r'^L(\d{4}-\d+)', r'Loi n° \1 :', name, flags=re.IGNORECASE)
    name = re.sub(r'LOI\s*N\s*(\d{4}-\d+)', r'Loi n° \1 :', name, flags=re.IGNORECASE)
    
    # Lowercase everything then titlecase the first word
    name = " ".join(name.split())
    if not name:
        return "Loi de Côte d'Ivoire"
        
    part_1 = name[0].upper()
    part_2 = name[1:].lower()
    name = part_1 + part_2
    
    # Fix roman numerals e.g. "code civil  ii" -> "Code civil II"
    name = re.sub(r'\bi\b', 'I', name, flags=re.IGNORECASE)
    name = re.sub(r'\bii\b', 'II', name, flags=re.IGNORECASE)
    name = re.sub(r'\biii\b', 'III', name, flags=re.IGNORECASE)
    
    return name

def run():
    with open('data/lois_structurees.json', 'r', encoding='utf-8') as f:
        lois_json = json.load(f)
        
    db_lois = list(ProjetDeLoi.objects.all())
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
                
        if best_match:
            # TIRE LE TITRE DU NOM DU FICHIER ORIGINAL AVEC ZERO FAUTE !
            filename = best_match.get('fichier_source', '')
            if filename:
                l.titre = clean_filename_to_title(filename)
                
            # SUPPRESSION AGRESSIVE DU SPAM JO ET DES CARACTERES WEIRD DU CONTENU
            content = l.contenu
            spam_words = [
                "1 T A ¥", "Z S r lL", "REPUBLIQUE DE COTE D’IVOIRE", 
                "REPUBLIQUE DE COTE D'IVOIRE", "JOURNAL OFFICIEL", "PRIX DE VENTE", 
                "ABONNEMENT", "CAPTEAO", "Voie ordinaire", "Voie aérienne",
                "SOIXANTIEME ANNEE", "Service des Journaux", "Mancs compris",
                "lundi et jeudi de chaque semaine", "UNION - DISCIPLINE-travail"
            ]
            
            clean_lines = []
            for line in content.split('\n'):
                # Ignore spam lines completely
                line_lower = line.lower()
                if any(s.lower() in line_lower for s in spam_words):
                    continue
                clean_lines.append(line)
                
            l.contenu = "\n".join(clean_lines).strip()
            l.save()
            count += 1
            print(f"✅ {l.titre}")
            
if __name__ == '__main__':
    run()
