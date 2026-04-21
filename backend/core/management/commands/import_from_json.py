from django.core.management.base import BaseCommand
from core.models import ProjetDeLoi
import json
import os

class Command(BaseCommand):
    help = 'Importe les lois depuis le JSON extrait des PDF'
    
    def handle(self, *args, **options):
        json_file = 'data/lois_structurees.json'
        
        if not os.path.exists(json_file):
            self.stdout.write(self.style.ERROR(f'❌ Fichier non trouvé : {json_file}'))
            return
        
        with open(json_file, 'r', encoding='utf-8') as f:
            lois = json.load(f)
        
        self.stdout.write(f' Import de {len(lois)} lois...\n')
        
        count = 0
        for loi in lois:
            try:
                obj, created = ProjetDeLoi.objects.update_or_create(
                    titre=loi['titre'],
                    defaults={
                        'description': loi['contenu_complet'][:500] if loi['contenu_complet'] else 'Description non disponible',
                        'contenu': loi['contenu_complet'][:10000] if loi['contenu_complet'] else 'Contenu non disponible',
                        'categorie': loi['categorie'],
                        'statut': 'promulgue',
                    }
                )
                if created:
                    count += 1
                    self.stdout.write(f"  {loi['titre'][:60]}...")
            except Exception as e:
                self.stdout.write(f"  Erreur : {e}")
        
        self.stdout.write(self.style.SUCCESS(f'\n {count} nouvelles lois importées !'))
        
        total = ProjetDeLoi.objects.filter(statut='promulgue').count()
        self.stdout.write(f' Total lois promulguées dans la base : {total}')