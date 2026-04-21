import os
import django
import sys

# Add backend to path
sys.path.append(r'c:\ProjetSoutenance\civictech-ci\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import ProjetDeLoi, Petition
from django.test import RequestFactory
from core.views import global_search_view

def verify():
    print("--- Verifying ProjetDeLoi Default Status ---")
    loi = ProjetDeLoi(titre="Test Loi Workflow", description="Desc", contenu="Contenu")
    print(f"Default status: {loi.statut}")
    assert loi.statut == 'en_discussion', f"Expected 'en_discussion', got {loi.statut}"
    
    print("\n--- Verifying Global Search Endpoint ---")
    # Mock some data if needed, but let's just check if it runs without error
    rf = RequestFactory()
    request = rf.get('/recherche/', {'q': 'test'})
    response = global_search_view(request)
    print(f"Search status code: {response.status_code}")
    print(f"Search results keys: {response.data.keys()}")
    assert response.status_code == 200
    assert 'lois' in response.data
    assert 'petitions' in response.data
    
    print("\nVerification successful!")

if __name__ == "__main__":
    verify()
