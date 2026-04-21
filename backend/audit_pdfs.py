import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import ProjetDeLoi
from django.conf import settings

def audit_pdfs():
    pdf_dir = os.path.join(settings.BASE_DIR, 'data', 'pdfs')
    if not os.path.exists(pdf_dir):
        print(f"ERROR: Directory not found: {pdf_dir}")
        return

    files_on_disk = set(os.listdir(pdf_dir))
    print(f"Files on disk: {len(files_on_disk)}")

    lois = ProjetDeLoi.objects.all()
    
    total = 0
    ok = 0
    missing = 0
    no_file = 0
    
    for l in lois:
        total += 1
        if not l.pdf_file:
            no_file += 1
            continue
            
        # Extract relative path from db (usually 'pdfs/filename.pdf')
        db_path = str(l.pdf_file)
        filename = os.path.basename(db_path)
        
        if filename in files_on_disk:
            ok += 1
        else:
            missing += 1
            print(f"MISSING: ID {l.id} | Titre: {l.titre} | DB: {db_path} | Expected: {filename}")

    print("\n--- AUDIT RÉSUMÉ ---")
    print(f"Total lois: {total}")
    print(f"PDFs OK: {ok}")
    print(f"PDFs Manquants (en DB mais pas sur disque): {missing}")
    print(f"Lois sans PDF: {no_file}")

if __name__ == '__main__':
    audit_pdfs()
