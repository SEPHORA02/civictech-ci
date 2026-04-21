import os
import django
import re
from django.db.models import Q

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import ProjetDeLoi
from django.conf import settings

def super_sync():
    pdf_dir = os.path.join(settings.BASE_DIR, 'data', 'pdfs')
    if not os.path.exists(pdf_dir):
        print(f"Error: {pdf_dir} not found")
        return
        
    files_on_disk = os.listdir(pdf_dir)
    print(f"Sync: {len(files_on_disk)} fichiers sur disque.")
    
    # 1. Collect linked files
    linked_files = set()
    for l in ProjetDeLoi.objects.all():
        if l.pdf_file:
            linked_files.add(os.path.basename(str(l.pdf_file)))

    # 2. Orphans
    orphans = [f for f in files_on_disk if f not in linked_files]
    print(f"Orphelins identifiés: {len(orphans)}")

    # 3. Ugly titles
    ugly_lois = list(ProjetDeLoi.objects.filter(Q(titre__regex=r'^[\d\s\-_]+$') | Q(titre__regex=r'^.{1,6}$')))
    
    # 4. Match orphans to ugly laws
    fixed_lois = 0
    used_orphans = set()
    
    for l in ugly_lois:
        for f in orphans:
            # Check if law title (number) is in filename
            if l.titre.strip() and l.titre.strip() in f and f not in used_orphans:
                l.pdf_file = os.path.join('pdfs', f)
                new_titre = f.replace('.pdf', '').replace('_', ' ').replace('-', ' ').title()
                new_titre = re.sub(r'^(Loi|Decret|Arrete)\s*\d*\s*', '', new_titre, flags=re.I).strip()
                if not new_titre: new_titre = f"Loi {l.titre}"
                print(f"MATCHED: {l.id} ('{l.titre}') -> '{new_titre}' ({f})")
                l.titre = new_titre
                l.save()
                used_orphans.add(f)
                fixed_lois += 1
                break

    # 5. Create new laws for remaining orphans
    created = 0
    for f in orphans:
        if f not in used_orphans:
            titre = f.replace('.pdf', '').replace('_', ' ').replace('-', ' ').title()
            titre = re.sub(r'^(Loi|Decret|Arrete)\s*n?\d*\s*', '', titre, flags=re.I).strip()
            if not titre: titre = f.replace('.pdf', '')
            
            if not ProjetDeLoi.objects.filter(titre=titre).exists():
                ProjetDeLoi.objects.create(
                    titre=titre,
                    pdf_file=os.path.join('pdfs', f),
                    statut='adopte',
                    extraction_reussie=True
                )
                created += 1
    
    # 6. Cleanup junk
    deleted = 0
    for l in ProjetDeLoi.objects.all():
        # Delete if no file and title is numeric
        if not l.pdf_file and re.match(r'^[\d\s\-_]+$', l.titre):
            l.delete()
            deleted += 1
        # Delete if file is missing and title is numeric
        elif l.pdf_file and not os.path.exists(l.pdf_file.path):
            if re.match(r'^[\d\s\-_]+$', l.titre):
                l.delete()
                deleted += 1

    print(f"\nRÉSUMÉ FINAL : {fixed_lois} lois corrigées, {created} nouvelles lois importées, {deleted} entrées inutiles supprimées.")

if __name__ == '__main__':
    super_sync()
