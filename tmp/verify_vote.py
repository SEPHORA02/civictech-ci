import os
import django
import sys

# Add backend to path
sys.path.append(r'c:\ProjetSoutenance\civictech-ci\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from core.models import Sondage, ProjetDeLoi
from django.contrib.auth.models import User
from django.test import RequestFactory
from core.views import SondageViewSet
import json

def verify_vote():
    print("--- Verifying Sondage Vote Action ---")
    
    # Get or create test data
    user, _ = User.objects.get_or_create(username="testvoter")
    loi, _ = ProjetDeLoi.objects.get_or_create(titre="Loi Test Vote")
    sondage, _ = Sondage.objects.get_or_create(question="Aimez-vous ce test ?", projet=loi)
    
    # Mock POST request to /api/sondages/{id}/voter/
    rf = RequestFactory()
    view = SondageViewSet.as_view({'post': 'voter'})
    
    # Vote 'pour'
    print("Voting 'pour'...")
    request = rf.post(f'/api/sondages/{sondage.id}/voter/', 
                      data=json.dumps({'choix': 'pour'}), 
                      content_type='application/json')
    django.contrib.auth.models.AnonymousUser = User # Hack for test context if needed
    request.user = user
    
    response = view(request, pk=sondage.id)
    print(f"Response data: {response.data}")
    assert response.status_code == 200
    assert response.data['pour'] >= 1
    assert response.data['mon_vote'] == 'pour'
    
    # Vote 'contre' (should switch vote)
    print("Voting 'contre' (switching)...")
    request = rf.post(f'/api/sondages/{sondage.id}/voter/', 
                      data=json.dumps({'choix': 'contre'}), 
                      content_type='application/json')
    request.user = user
    response = view(request, pk=sondage.id)
    print(f"Response data: {response.data}")
    assert response.data['pour'] == 0
    assert response.data['contre'] >= 1
    assert response.data['mon_vote'] == 'contre'
    
    print("\nPolling Verification successful!")

if __name__ == "__main__":
    verify_vote()
