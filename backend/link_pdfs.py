import os
import django
import re
import logging

# Configuration logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import ProjetDeLoi
from django.conf import settings

def clean_text(text):
    if not text: return ""
    text = text.lower()
    text = re.sub(r'[éèêë]', 'e', text)
    text = re.sub(r'[àâä]', 'a', text)
    text = re.sub(r'[îï]', 'i', text)
    text = re.sub(r'[ôö]', 'o', text)
    text = re.sub(r'[ûü]', 'u', text)
    text = re.sub(r'[^a-z0-9]', ' ', text)
    return " ".join(text.split())

def link_pdfs():
    # On cherche dans media/pdfs d'abord (nouveau standard)
    pdf_dir = os.path.join(settings.MEDIA_ROOT, 'pdfs')
    if not os.path.exists(pdf_dir):
        # Fallback sur data/pdfs si media_root n'est pas data
        pdf_dir = os.path.join(settings.BASE_DIR, 'data', 'pdfs')
    
    if not os.path.exists(pdf_dir):
        logger.error(f"Dossier PDF introuvable : {pdf_dir}")
        return

    logger.info(f"Scan du dossier : {pdf_dir}")
    fichiers = [f for f in os.listdir(pdf_dir) if f.lower().endswith('.pdf')]
    logger.info(f"{len(fichiers)} fichiers trouvés.")

    lois = ProjetDeLoi.objects.all()
    linked_count = 0
    
    for loi in lois:
        loi_num_match = re.search(r'(\d{4}-\d+)', loi.titre)
        loi_num = loi_num_match.group(1) if loi_num_match else None
        best_match = None
        
        if loi_num:
            for f in fichiers:
                if loi_num in f:
                    best_match = f
                    break
        
        if not best_match:
            clean_titre = clean_text(loi.titre)
            for f in fichiers:
                clean_f = clean_text(f.replace('.pdf', ''))
                if clean_titre in clean_f or clean_f in clean_titre:
                    best_match = f
                    break
        
        if best_match:
            loi.pdf_file = os.path.join('pdfs', best_match)
            if loi.contenu and len(loi.contenu) > 100:
                loi.extraction_reussie = True
            loi.save()
            linked_count += 1
            logger.info(f"✅ Lié : {loi.titre} -> {best_match}")
        else:
            logger.warning(f"❌ Aucun PDF trouvé pour : {loi.titre}")

    logger.info(f"RÉSUMÉ : {linked_count}/{lois.count()} lois liées aux PDF.")

if __name__ == '__main__':
    link_pdfs()
