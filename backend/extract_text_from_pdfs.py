import os
import json
import PyPDF2
import pdfplumber
import re
from collections import Counter

def extraire_texte_pdf(pdf_path):
    """Extrait le texte d'un PDF avec plusieurs méthodes"""
    texte = ""
    
    # Méthode 1 : pdfplumber (meilleure)
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    texte += page_text + "\n"
    except Exception as e:
        print(f"    ⚠️ pdfplumber échec : {str(e)[:50]}")
    
    # Méthode 2 : PyPDF2 (si pdfplumber échoue)
    if not texte or len(texte) < 100:
        try:
            with open(pdf_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        texte += page_text + "\n"
        except Exception as e:
            print(f"    ⚠️ PyPDF2 échec : {str(e)[:50]}")
    
    # Si toujours rien, c'est probablement un PDF scanné
    if not texte or len(texte) < 50:
        print(f"    ❌ PDF probablement scanné (image) ou protégé")
        return None
    
    return texte.strip()

def detect_categorie_amelioree(texte, filename):
    """Catégorisation AMÉLIORÉE avec plus de précision"""
    texte_lower = texte.lower()
    filename_lower = filename.lower()
    
    # Détection par nom de fichier (plus fiable)
    if any(word in filename_lower for word in ['constitution', 'electoral', 'cei']):
        return 'gouvernance'
    
    if any(word in filename_lower for word in ['civil', 'mariage', 'famille', 'succession', 'adoption']):
        return 'social'
    
    if any(word in filename_lower for word in ['penal', 'procedure-penale', 'militaire', 'securite']):
        return 'securite'
    
    if any(word in filename_lower for word in ['minier', 'petrolier', 'maritime', 'forestier', 'environnement']):
        return 'environnement'
    
    if any(word in filename_lower for word in ['travail', 'emploi']):
        return 'social'
    
    if any(word in filename_lower for word in ['sante', 'medical', 'hygiene']):
        return 'sante'
    
    if any(word in filename_lower for word in ['education', 'enseignement', 'universite']):
        return 'education'
    
    if any(word in filename_lower for word in ['finance', 'budget', 'impot', 'douane', 'investissement', 'economie']):
        return 'economie'
    
    # Détection par contenu (si nom de fichier pas clair)
    categories_contenu = {
        'gouvernance': ['constitution', 'élection', 'électoral', 'assemblée nationale', 'président', 'ministre'],
        'social': ['travail', 'emploi', 'salarié', 'syndicat', 'famille', 'mariage', 'civil', 'personne'],
        'sante': ['santé', 'médical', 'hôpital', 'cmu', 'maladie', 'hygiène'],
        'education': ['éducation', 'enseignement', 'école', 'université', 'étudiant'],
        'economie': ['économie', 'finance', 'budget', 'impôt', 'commerce', 'société', 'investissement'],
        'environnement': ['environnement', 'forêt', 'pollution', 'eau', 'minier', 'pétrolier'],
        'securite': ['sécurité', 'police', 'justice', 'pénal', 'crime', 'militaire']
    }
    
    scores = {}
    for cat, mots_cles in categories_contenu.items():
        score = sum(1 for mot in mots_cles if mot in texte_lower)
        if score > 0:
            scores[cat] = score
    
    return max(scores, key=scores.get) if scores else 'autre'

def parser_loi_amelioree(texte, filename):
    """Structuration améliorée"""
    
    # Numéro de loi (patterns multiples)
    patterns_numero = [
        r'(LOI N°[\s]?[\d\-\/]+)',
        r'(Loi n°[\s]?[\d\-\/]+)', 
        r'(loi n°[\s]?[\d\-\/]+)',
        r'(ORDONNANCE N°[\s]?[\d\-\/]+)',
        r'(Ordonnance n°[\s]?[\d\-\/]+)'
    ]
    
    numero_loi = None
    for pattern in patterns_numero:
        match = re.search(pattern, texte, re.I)
        if match:
            numero_loi = match.group(1).strip()
            break
    
    # Date (patterns multiples)
    patterns_date = [
        r'(\d{1,2})\s+(janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre)\s+(\d{4})',
        r'(\d{4}-\d{2}-\d{2})',
        r'(\d{2}/\d{2}/\d{4})'
    ]
    
    date_promulgation = None
    for pattern in patterns_date:
        match = re.search(pattern, texte, re.I)
        if match:
            if len(match.groups()) == 3:  # Format textuel
                mois_map = {
                    'janvier': '01', 'février': '02', 'mars': '03', 'avril': '04',
                    'mai': '05', 'juin': '06', 'juillet': '07', 'août': '08',
                    'septembre': '09', 'octobre': '10', 'novembre': '11', 'décembre': '12'
                }
                jour = match.group(1).zfill(2)
                mois = mois_map.get(match.group(2).lower(), '01')
                annee = match.group(3)
                date_promulgation = f"{annee}-{mois}-{jour}"
            else:  # Format numérique
                date_promulgation = match.group(1)
            break
    
    # Titre intelligent
    lignes = [l.strip() for l in texte.split('\n') if l.strip()]
    titre = ""
    
    # Chercher une ligne avec "portant", "relatif", "instituant"
    for ligne in lignes[:20]:
        if any(word in ligne.lower() for word in ['portant', 'relatif', 'instituant', 'code']):
            if len(ligne) > 20 and len(ligne) < 200:
                titre = ligne
                break
    
    # Si pas trouvé, prendre la première ligne significative
    if not titre:
        for ligne in lignes[:10]:
            if len(ligne) > 20:
                titre = ligne
                break
    
    if not titre:
        titre = filename.replace('.pdf', '').replace('_', ' ')[:200]
    
    # Catégorie améliorée
    categorie = detect_categorie_amelioree(texte, filename)
    
    return {
        'fichier_source': filename,
        'titre': titre[:200],
        'numero_loi': numero_loi,
        'date_promulgation': date_promulgation,
        'categorie': categorie,
        'statut': 'promulgue',
        'contenu_complet': texte[:20000],  # Plus de contenu
        'taille_texte': len(texte),
        'extraction_reussie': True
    }

def traiter_tous_les_pdfs():
    """Traite tous les PDF avec gestion d'erreurs améliorée"""
    
    pdf_dir = 'data/pdfs'
    output_file = 'data/lois_structurees.json'
    
    if not os.path.exists(pdf_dir):
        print(f"❌ Dossier {pdf_dir} introuvable")
        return
    
    fichiers_pdf = [f for f in os.listdir(pdf_dir) if f.endswith('.pdf')]
    
    print(f"📂 {len(fichiers_pdf)} fichiers PDF trouvés")
    print("="*60)
    
    lois_reussites = []
    erreurs = []
    
    for i, filename in enumerate(fichiers_pdf):
        pdf_path = os.path.join(pdf_dir, filename)
        print(f"\n📄 Traitement {i+1}/{len(fichiers_pdf)}: {filename[:60]}")
        
        texte = extraire_texte_pdf(pdf_path)
        
        if not texte or len(texte) < 100:
            erreurs.append({
                'fichier': filename,
                'erreur': 'Extraction impossible - PDF scanné ou protégé'
            })
            continue
        
        try:
            loi = parser_loi_amelioree(texte, filename)
            lois_reussites.append(loi)
            
            print(f"  ✅ {loi['titre'][:60]}...")
            if loi['numero_loi']:
                print(f"     🔖 {loi['numero_loi']}")
            print(f"     🏷️  {loi['categorie']}")
            
        except Exception as e:
            erreurs.append({
                'fichier': filename,
                'erreur': str(e)
            })
    
    # Sauvegarder
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(lois_reussites, f, ensure_ascii=False, indent=2)
    
    # Sauvegarder les erreurs
    with open('data/erreurs_extraction.json', 'w', encoding='utf-8') as f:
        json.dump(erreurs, f, ensure_ascii=False, indent=2)
    
    # Statistiques par catégorie
    categories = [loi['categorie'] for loi in lois_reussites]
    repartition = Counter(categories)
    
    print("\n" + "="*60)
    print(f"✅ RÉSULTAT FINAL")
    print("="*60)
    print(f"📄 Fichiers traités : {len(fichiers_pdf)}")
    print(f"✅ Lois extraites : {len(lois_reussites)}")
    print(f"❌ Erreurs : {len(erreurs)}")
    print(f"\n🏷️  RÉPARTITION PAR CATÉGORIE :")
    for cat, nb in repartition.most_common():
        print(f"   - {cat.capitalize()}: {nb}")
    print(f"\n💾 Sauvegardé dans : {output_file}")
    print(f"📋 Erreurs dans : data/erreurs_extraction.json")
    print("="*60)

if __name__ == '__main__':
    traiter_tous_les_pdfs() 