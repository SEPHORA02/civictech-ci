<template>
  <div class="detail-page">

    <!-- NAVBAR -->
    <nav class="detail-nav">
      <div class="nav-container">
        <div class="nav-logo">
          <span class="logo-civic">Civic</span><span class="logo-tech">Tech CI</span>
        </div>
        <button @click="retourAccueil" class="btn-retour">
          ← Retour
        </button>
      </div>
    </nav>

    <!-- LOADING  -->
    <div v-if="loading" class="loading-page">
      <div class="spinner"></div>
      <p>Chargement de la loi...</p>
    </div>

    <!-- ERREUR  -->
    <div v-else-if="erreur" class="erreur-page">
      <p> {{ erreur }}</p>
      <button @click="retourAccueil" class="btn-retour">Retour à l'accueil</button>
    </div>

    <!--  CONTENU -->
    <div v-else class="detail-container">

      <!-- HEADER LOI  -->
      <div class="loi-header">
        <div class="loi-header-top">
          <div class="loi-badges">
            <span :class="['badge-statut', `statut-${loi.statut}`]">
              {{ statutLabel(loi.statut) }}
            </span>
            <span class="badge-categorie">{{ loi.categorie }}</span>
          </div>
          <span class="loi-date">{{ formatDate(loi.date_depot) }}</span>
        </div>
        <h1 class="loi-titre">{{ loi.titre }}</h1>

        <!-- Score popularité -->
        <div class="score-section">
          <div class="score-item">
            <span class="score-number">{{ score.pourcentage_soutien || '0%' }}</span>
            <span class="score-label">Soutien citoyen</span>
          </div>
          <div class="score-item">
            <span class="score-number">{{ score.details?.commentaires || 0 }}</span>
            <span class="score-label">Commentaires</span>
          </div>
          <div class="score-item">
            <span class="score-number">{{ score.details?.signatures_petitions || 0 }}</span>
            <span class="score-label">Signatures</span>
          </div>
          <div class="score-item">
            <span class="score-number">{{ score.details?.votes_pour || 0 }}</span>
            <span class="score-label">Votes pour</span>
          </div>
        </div>

        <!-- Si loi votée → résultats vote parlementaire -->
        <div v-if="loi.statut === 'adopte' || loi.statut === 'rejete'" class="vote-parlement">
          <h4 class="vote-parl-title">Résultat du vote parlementaire</h4>
          <div class="vote-parl-results">
            <div class="vote-parl-item pour">
              <span class="vote-parl-number">{{ loi.votes_pour_deputes || '—' }}</span>
              <span class="vote-parl-label">Députés Pour</span>
            </div>
            <div class="vote-parl-item contre">
              <span class="vote-parl-number">{{ loi.votes_contre_deputes || '—' }}</span>
              <span class="vote-parl-label">Députés Contre</span>
            </div>
          </div>
        </div>
      </div>

      <!--  GRILLE PRINCIPALE  -->
      <div class="detail-grid">

        <!-- COLONNE GAUCHE -->
        <div class="col-left">

          <!-- Lecture du document -->
          <div class="detail-card">
              <h3 class="detail-card-title"> Document</h3>

            <div class="pdf-container">
               <div v-if="!pdfVisible" class="pdf-placeholder" @click="chargerPdf">
                 <div class="placeholder-content">
                    <div class="document-icon">
                      <span class="icon-file">📄</span>
                      <div class="pdf-badge">PDF</div>
                    </div>
                    <p class="placeholder-text">Cliquez pour ouvrir le document</p>
                    <span class="file-name" v-if="loi.pdf_file">{{ getFilename(loi.pdf_file) }}</span>
                    <button class="btn-ouvrir">Lire le document</button>
                 </div>
               </div>
               
               <div v-else class="pdf-viewer-wrap" :class="{ 'is-fullscreen': isFullscreen }">
                 <div class="pdf-toolbar">
                   <button @click="toggleFullscreen" class="btn-tool" title="Plein écran">
                     {{ isFullscreen ? '🗗 Quitter' : '🗖 Plein écran' }}
                   </button>
                   <a :href="pdfDownloadUrl" class="btn-tool download" download title="Télécharger">
                     📥 Télécharger
                   </a>
                   <button @click="pdfVisible = false" class="btn-tool close" title="Fermer le lecteur">
                     ✕ Fermer
                   </button>
                 </div>
                 
                 <div v-if="loadingPdf" class="pdf-loading">
                   <div class="spinner-small"></div>
                   <p>Chargement du document...</p>
                   <p class="pdf-fallback">Le document met du temps à charger ? <a :href="pdfViewUrl" target="_blank">Cliquez ici pour l'ouvrir directement</a></p>
                 </div>
                 
                 <iframe 
                   v-show="!loadingPdf"
                   :src="pdfViewUrl" 
                   class="pdf-iframe"
                   @load="onPdfLoaded"
                 ></iframe>
               </div>
            </div>
          </div>

          <!-- Résumé IA -->
          <div class="detail-card">
            <h3 class="detail-card-title">🤖 Résumé IA</h3>
            
            <div v-if="loi.resume_ia">
              <div v-if="showResume" class="resume-ia-content">
                <p>{{ loi.resume_ia }}</p>
                <button @click="showResume = false" class="btn-ia-toggle">Masquer le résumé</button>
              </div>
              <div v-else class="resume-placeholder">
                <p class="placeholder-info">Un résumé généré par l'Intelligence Artificielle est disponible pour cette loi.</p>
                <button @click="showResume = true" class="btn-ia">🤖 Voir le résumé IA</button>
              </div>
            </div>
            
            <div v-else>
              <p class="no-resume">Aucun résumé disponible.</p>
              <button
                @click="genererResume"
                class="btn-ia"
                :disabled="loadingResume"
              >
                {{ loadingResume ? '⏳ Génération...' : '🤖 Générer le résumé IA' }}
              </button>
            </div>
          </div>

          <!-- Simulation impact -->
          <div class="detail-card">
            <h3 class="detail-card-title">Simuler l'impact</h3>
            <p class="sim-intro">Découvrez comment cette loi vous affecte personnellement</p>
            <div class="sim-form">
              <div class="sim-group">
                <label>Je suis...</label>
                <select v-model="simProfil" class="sim-select">
                  <option value="etudiant">Étudiant</option>
                  <option value="agriculteur">Agriculteur</option>
                  <option value="fonctionnaire">Fonctionnaire</option>
                  <option value="commercant">Commerçant</option>
                  <option value="parent">Parent</option>
                  <option value="retraite">Retraité</option>
                  <option value="entrepreneur">Entrepreneur</option>
                </select>
              </div>
              <div class="sim-group">
                <label>Ma ville...</label>
                <select v-model="simVille" class="sim-select">
                  <option value="Abidjan">Abidjan</option>
                  <option value="Bouaké">Bouaké</option>
                  <option value="Yamoussoukro">Yamoussoukro</option>
                  <option value="Daloa">Daloa</option>
                  <option value="San-Pédro">San-Pédro</option>
                  <option value="Korhogo">Korhogo</option>
                  <option value="Man">Man</option>
                  <option value="Autre">Autre</option>
                </select>
              </div>
              <button
                @click="lancerSimulation"
                class="btn-ia"
                :disabled="loadingSimulation"
              >
                {{ loadingSimulation ? '⏳ Analyse...' : 'Analyser l\'impact' }}
              </button>
            </div>
            <div v-if="resultSimulation" class="sim-result">
              <div class="sim-result-header">
                <span>🤖 Analyse IA — Impact personnalisé</span>
              </div>
              <p>{{ resultSimulation }}</p>
            </div>
          </div>

          <!-- Commentaires -->
          <div class="detail-card">
            <h3 class="detail-card-title">Commentaires citoyens ({{ commentaires.length }})</h3>

            <!-- Écrire commentaire -->
            <div v-if="isConnected" class="commentaire-write">
              <div class="com-avatar-write">
                {{ username?.charAt(0)?.toUpperCase() }}
              </div>
              <div class="com-input-wrap">
                <textarea
                  v-model="nouveauCommentaire"
                  placeholder="Donnez votre avis sur cette loi..."
                  class="com-textarea"
                  rows="3"
                ></textarea>
                <button
                  @click="envoyerCommentaire"
                  class="btn-envoyer"
                  :disabled="!nouveauCommentaire.trim() || loadingCommentaire"
                >
                  {{ loadingCommentaire ? '⏳...' : 'Publier' }}
                </button>
              </div>
            </div>
            <div v-else class="com-login-msg">
               <span @click="allerConnexion" class="link-login">Connectez-vous</span> pour commenter
            </div>

            <!-- Liste commentaires -->
            <div v-if="commentaires.length === 0" class="no-data">
              Aucun commentaire pour le moment. Soyez le premier !
            </div>
            <div v-else class="commentaires-list">
              <div
                v-for="com in commentaires"
                :key="com.id"
                class="com-item"
              >
                <div class="com-avatar">
                  {{ com.auteur?.username?.charAt(0)?.toUpperCase() || 'C' }}
                </div>
                <div class="com-content">
                  <div class="com-header">
                    <span class="com-auteur">{{ com.auteur?.username || 'Citoyen' }}</span>
                    <span class="com-date">{{ formatDate(com.date_creation) }}</span>
                  </div>
                  <p class="com-texte">{{ com.contenu }}</p>
                </div>
              </div>
            </div>
          </div>

        </div>

        <!-- COLONNE DROITE  -->
        <div class="col-right">

          <!-- Sondages -->
          <div class="detail-card">
            <h3 class="detail-card-title"> Sondages</h3>
            <div v-if="sondages.length === 0" class="no-data">
              Aucun sondage pour cette loi.
            </div>
            <div v-else class="sondages-list">
              <div v-for="sondage in sondages" :key="sondage.id" class="sondage-item">
                <p class="sondage-question">{{ sondage.question }}</p>

                <!-- Barres -->
                <div class="sondage-bars">
                  <div class="bar-row">
                    <span class="bar-label pour-label">Pour</span>
                    <div class="bar-wrap">
                      <div class="bar-fill pour-fill" :style="{ width: getPourcentagePour(sondage) + '%' }"></div>
                    </div>
                    <span class="bar-pct">{{ getPourcentagePour(sondage) }}%</span>
                  </div>
                  <div class="bar-row">
                    <span class="bar-label contre-label">Contre</span>
                    <div class="bar-wrap">
                      <div class="bar-fill contre-fill" :style="{ width: getPourcentageContre(sondage) + '%' }"></div>
                    </div>
                    <span class="bar-pct">{{ getPourcentageContre(sondage) }}%</span>
                  </div>
                </div>

                <!-- Votes -->
                <div v-if="isConnected" class="sondage-vote-btns">
                  <button
                    @click="voter(sondage, 'pour')"
                    :class="['btn-vote', { active: sondage.mon_vote === 'pour' }]"
                  >
                     Pour
                  </button>
                  <button
                    @click="voter(sondage, 'contre')"
                    :class="['btn-vote-contre', { active: sondage.mon_vote === 'contre' }]"
                  >
                     Contre
                  </button>
                </div>
                <p v-else class="vote-login-msg">
                   Connectez-vous pour voter
                </p>

                <p v-if="sondage.mon_vote" class="mon-vote-msg">
                  Votre vote : {{ sondage.mon_vote === 'pour' ? ' Pour' : ' Contre' }}
                  · Cliquez pour changer
                </p>
              </div>
            </div>
          </div>

          <!-- Pétitions -->
          <div class="detail-card">
            <h3 class="detail-card-title"> Pétitions associées</h3>
            <div v-if="petitions.length === 0" class="no-data">
              Aucune pétition pour cette loi.
            </div>
            <div v-else class="petitions-list">
              <div v-for="petition in petitions" :key="petition.id" class="petition-mini">
                <p class="petition-mini-titre">{{ petition.titre }}</p>
                <p class="petition-mini-sig">{{ petition.nombre_signatures || 0 }} signatures</p>
                <button
                  v-if="isConnected"
                  @click="signerPetition(petition)"
                  :class="['btn-signer-mini', { signed: petition.a_deja_signe }]"
                >
                  {{ petition.a_deja_signe ? '✅ Signé' : 'Signer' }}
                </button>
              </div>
            </div>
          </div>

        </div>

      </div>

    </div>

  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import api from '../services/api'

const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

const isConnected = computed(() => authStore.isAuthenticated)
const username = computed(() => authStore.username)

const loiId = computed(() => route.params.id)

//  État 
const loading = ref(true)
const erreur = ref('')
const loi = ref({})
const score = ref({})
const commentaires = ref([])
const sondages = ref([])
const petitions = ref([])

//  Commentaires 
const nouveauCommentaire = ref('')
const loadingCommentaire = ref(false)

// IA 
const showResume = ref(false)
const loadingResume = ref(false)
const loadingSimulation = ref(false)
const resultSimulation = ref('')
const simProfil = ref('etudiant')
const simVille = ref('Abidjan')

// PDF & View Modes
const pdfVisible = ref(false)
const loadingPdf = ref(false)
const isFullscreen = ref(false)

const pdfViewUrl = computed(() => `/api/lois/${loiId.value}/view_pdf/`)
const pdfDownloadUrl = computed(() => `/api/lois/${loiId.value}/download_pdf/`)

function chargerPdf() {
  if (!loi.value.pdf_file) return
  pdfVisible.value = true
  loadingPdf.value = true
}

function onPdfLoaded() {
  loadingPdf.value = false
}

function toggleFullscreen() {
  isFullscreen.value = !isFullscreen.value
  if (isFullscreen.value) {
    document.body.style.overflow = 'hidden'
  } else {
    document.body.style.overflow = ''
  }
}

function getFilename(path) {
  if (!path) return ''
  return path.split('/').pop() || path.split('\\').pop()
}

// Keyboard shortcuts
function handleKeydown(e) {
  if (e.key === 'Escape' && isFullscreen.value) {
    toggleFullscreen()
  }
  if (e.key === 'F11' && pdfVisible.value && vueMode.value === 'pdf') {
     e.preventDefault()
     toggleFullscreen()
  }
}

// Detect navigation between laws
watch(() => route.params.id, (newId) => {
  if (newId) {
    pdfVisible.value = false
    loadingPdf.value = false
    isFullscreen.value = false
    chargerLoi()
  }
})

//  Chargement 
async function chargerLoi() {
  loading.value = true
  erreur.value = ''
  showResume.value = false
  try {
    const [loiRes, scoreRes, comRes, sondagesRes, petitionsRes] = await Promise.all([
      api.get(`/lois/${loiId.value}/`),
      api.get(`/gemini/score/${loiId.value}/`),
      api.get(`/commentaires/?projet=${loiId.value}`),
      api.get(`/sondages/?projet=${loiId.value}`),
      api.get(`/petitions/?projet=${loiId.value}`),
    ])

    loi.value = loiRes.data
    score.value = scoreRes.data
    commentaires.value = comRes.data
    sondages.value = sondagesRes.data
    petitions.value = petitionsRes.data

  } catch (error) {
    erreur.value = 'Impossible de charger cette loi.'
    console.error(error)
  } finally {
    loading.value = false
  }
}

//  Commentaire 
async function envoyerCommentaire() {
  if (!nouveauCommentaire.value.trim()) return
  loadingCommentaire.value = true
  try {
    const res = await api.post('/commentaires/', {
      projet: loiId,
      contenu: nouveauCommentaire.value
    })
    commentaires.value.unshift(res.data)
    nouveauCommentaire.value = ''
  } catch (error) {
    console.error('Erreur commentaire:', error)
  } finally {
    loadingCommentaire.value = false
  }
}

//  IA 
async function genererResume() {
  loadingResume.value = true
  try {
    const res = await api.post(`/gemini/resumer/${loiId.value}/`)
    loi.value.resume_ia = res.data.resume
  } catch (error) {
    console.error('Erreur résumé:', error)
  } finally {
    loadingResume.value = false
  }
}

async function lancerSimulation() {
  loadingSimulation.value = true
  resultSimulation.value = ''
  try {
    const res = await api.post(`/gemini/impact/${loiId.value}/`, {
      profil: simProfil.value,
      ville: simVille.value
    })
    resultSimulation.value = res.data.simulation
  } catch (error) {
    console.error('Erreur simulation:', error)
    resultSimulation.value = 'Service temporairement indisponible.'
  } finally {
    loadingSimulation.value = false
  }
}

//  Vote sondage 
async function voter(sondage, choix) {
  try {
    const res = await api.post(`/sondages/${sondage.id}/voter/`, { choix })
    const index = sondages.value.findIndex(s => s.id === sondage.id)
    if (index !== -1) {
      sondages.value[index].pour = res.data.pour
      sondages.value[index].contre = res.data.contre
      sondages.value[index].mon_vote = res.data.mon_vote
    }
  } catch (error) {
    console.error('Erreur vote:', error)
  }
}

// Signer pétition 
async function signerPetition(petition) {
  try {
    const res = await api.post(`/petitions/${petition.id}/signer/`)
    const index = petitions.value.findIndex(p => p.id === petition.id)
    if (index !== -1) {
      petitions.value[index].nombre_signatures = res.data.nb_signatures
      petitions.value[index].a_deja_signe = res.data.a_signe
    }
  } catch (error) {
    console.error('Erreur signature:', error)
  }
}

// Helpers 
function getPourcentagePour(sondage) {
  const total = (sondage.pour || 0) + (sondage.contre || 0)
  return total === 0 ? 0 : Math.round((sondage.pour / total) * 100)
}

function getPourcentageContre(sondage) {
  const total = (sondage.pour || 0) + (sondage.contre || 0)
  return total === 0 ? 0 : Math.round((sondage.contre / total) * 100)
}

function statutLabel(statut) {
  const labels = {
    depot: 'Dépôt', commission: 'En Commission',
    vote: 'En Vote', adopte: 'Adopté', rejete: 'Rejeté'
  }
  return labels[statut] || statut
}

function formatDate(date) {
  if (!date) return ''
  return new Date(date).toLocaleDateString('fr-FR', {
    day: 'numeric', month: 'long', year: 'numeric'
  })
}

function retourAccueil() {
  router.push('/accueil')
}

function allerConnexion() {
  router.push('/')
}

const formattedContent = computed(() => {
  if (!loi.value.contenu) return ''
  
  // 1. Échapper le HTML pour la sécurité (on va ré-insérer nos propres balises après)
  let text = loi.value.contenu
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
  
  // 2. Gérer les retours à la ligne
  let lines = text.split('\n')
  
  let processedLines = lines.map(line => {
    let s = line.trim()
    if (!s) return ''
    
    // Centrer et mettre en gras les Chapitres
    if (s.match(/^(Chapitre|Titre|Section|Partie)/i)) {
      return `<div class="law-chapter"><strong>${s}</strong></div>`
    }
    
    // Mettre en gras les Articles (en début de ligne)
    if (s.match(/^(Article|Art\.)/i)) {
      // On met en gras jusqu'au premier point ou ":"
      return s.replace(/^(Article\s*[^.:]+|Art\.\s*[^.:]+)([.:])?/i, (match, p1, p2) => {
        return `<div class="law-article"><strong>${p1}${p2 || ''}</strong></div>`
      })
    }
    
    return `<div class="law-text">${s}</div>`
  })
  
  return processedLines.join('')
})

onMounted(() => {
  chargerLoi()
  window.addEventListener('keydown', handleKeydown)
})

import { onUnmounted } from 'vue'
onUnmounted(() => {
  window.removeEventListener('keydown', handleKeydown)
  document.body.style.overflow = ''
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;800&family=DM+Sans:wght@300;400;500;600;700&display=swap');

* { box-sizing: border-box; margin: 0; padding: 0; }

.detail-page {
  min-height: 100vh;
  background: #f0f2f5;
  font-family: 'DM Sans', sans-serif;
}

/* NAVBAR */
.detail-nav {
  background: #0d1b2a;
  padding: 16px 0;
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.nav-logo {
  font-family: 'Playfair Display', serif;
  font-size: 20px;
  font-weight: 800;
}

.logo-civic { color: #F47920; }
.logo-tech { color: #009A44; }

.btn-retour {
  padding: 8px 18px;
  background: rgba(255,255,255,0.1);
  color: white;
  border: 1px solid rgba(255,255,255,0.2);
  border-radius: 8px;
  font-size: 13px;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s;
}

.btn-retour:hover {
  background: rgba(255,255,255,0.2);
}

/* LOADING */
.loading-page {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100px;
  color: #888;
  gap: 16px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid #eee;
  border-top-color: #F47920;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin { to { transform: rotate(360deg); } }

.erreur-page {
  text-align: center;
  padding: 80px;
  color: #e53e3e;
  font-size: 16px;
}

/* CONTAINER */
.detail-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 28px 24px;
}

/*  HEADER LOI */
.loi-header {
  background: white;
  border-radius: 16px;
  padding: 28px;
  margin-bottom: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}

.loi-header-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
  flex-wrap: wrap;
  gap: 8px;
}

.loi-badges {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.badge-statut {
  padding: 5px 14px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
}

.statut-depot { background: #FFF3E0; color: #F47920; }
.statut-commission { background: #E3F2FD; color: #1565C0; }
.statut-vote { background: #F3E5F5; color: #7B1FA2; }
.statut-adopte { background: #E8F5E9; color: #2E7D32; }
.statut-rejete { background: #FFEBEE; color: #C62828; }

.badge-categorie {
  padding: 5px 14px;
  background: #f5f5f5;
  color: #666;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
  text-transform: capitalize;
}

.loi-date {
  font-size: 13px;
  color: #888;
}

.loi-titre {
  font-family: 'Playfair Display', serif;
  font-size: 26px;
  font-weight: 700;
  color: #1a1a2e;
  line-height: 1.3;
  margin-bottom: 16px;
}

.loi-description {
  font-size: 14px;
  color: #666;
  line-height: 1.5;
  margin-bottom: 24px;
}

/* Score popularité */
.score-section {
  display: flex;
  justify-content: space-between;
  background: #f8fafc;
  padding: 16px 24px;
  border-radius: 12px;
  margin-bottom: 20px;
}

.score-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.score-number {
  font-size: 18px;
  font-weight: 700;
  color: #1a1a2e;
}

.score-label {
  font-size: 10px;
  color: #888;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-top: 4px;
}

/* Vote parlementaire */
.vote-parlement {
  border-top: 1px solid #eee;
  padding-top: 16px;
}

.vote-parl-title {
  font-size: 13px;
  color: #888;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 12px;
}

.vote-parl-results {
  display: flex;
  gap: 24px;
}

.vote-parl-item {
  display: flex;
  flex-direction: column;
}

.vote-parl-number {
  font-size: 20px;
  font-weight: 700;
}

.vote-parl-item.pour .vote-parl-number { color: #2E7D32; }
.vote-parl-item.contre .vote-parl-number { color: #C62828; }

.vote-parl-label {
  font-size: 11px;
  color: #999;
}

/* GRILLE */
.detail-grid {
  display: grid;
  grid-template-columns: 1fr 340px;
  gap: 24px;
}

@media (max-width: 900px) {
  .detail-grid { grid-template-columns: 1fr; }
}

.detail-card {
  background: white;
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.04);
}

.detail-card-title {
  font-family: 'Playfair Display', serif;
  font-size: 18px;
  font-weight: 700;
  color: #1a1a2e;
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.card-header-flex {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.view-modes {
  display: flex;
  background: #f1f5f9;
  padding: 4px;
  border-radius: 8px;
}

.btn-mode {
  padding: 6px 12px;
  border: none;
  background: transparent;
  font-size: 12px;
  font-weight: 600;
  color: #64748b;
  cursor: pointer;
  border-radius: 6px;
  transition: all 0.2s;
}

.btn-mode.active {
  background: white;
  color: #0d1b2a;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

/* PDF CONTAINER */
.pdf-container {
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  overflow: hidden;
  background: #f8fafc;
  min-height: 400px;
}

.pdf-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 400px;
  cursor: pointer;
  transition: background 0.3s;
}

.pdf-placeholder:hover {
  background: #f1f5f9;
}

.placeholder-content {
  text-align: center;
  color: #64748b;
}

.icon-file {
  font-size: 48px;
  display: block;
  margin-bottom: 12px;
}

.file-info {
  font-size: 12px;
  opacity: 0.7;
  display: block;
  margin-top: 8px;
}

.pdf-viewer-wrap {
  display: flex;
  flex-direction: column;
}

.pdf-viewer-wrap.is-fullscreen {
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  z-index: 1000;
  background: white;
  height: 100vh !important;
}

.pdf-toolbar {
  background: #1e293b;
  padding: 8px 16px;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.pdf-iframe {
  width: 100%;
  height: 600px;
  border: none;
}

.is-fullscreen .pdf-iframe {
  flex: 1;
  height: auto;
}

.btn-tool {
  padding: 6px 12px;
  background: rgba(255,255,255,0.1);
  color: white;
  border: 1px solid rgba(255,255,255,0.2);
  border-radius: 6px;
  font-size: 11px;
  cursor: pointer;
  text-decoration: none;
}

.btn-tool:hover {
  background: rgba(255,255,255,0.2);
}

.btn-tool.download {
  background: #F47920;
  border: none;
}

.pdf-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px;
  gap: 12px;
}

.spinner-small {
  width: 24px;
  height: 24px;
  border: 2px solid #e2e8f0;
  border-top-color: #F47920;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

.text-info {
  font-size: 12px;
  color: #64748b;
  margin-bottom: 16px;
  font-style: italic;
}

/* Contenu loi */
.loi-contenu {
  font-size: 15px;
  color: #333;
  line-height: 1.7;
  white-space: normal;
  padding-right: 8px;
}

.law-chapter {
  text-align: center;
  margin: 30px 0 20px 0;
  text-transform: uppercase;
  font-family: 'Playfair Display', serif;
  font-size: 18px;
  border-bottom: 2px solid #F47920;
  display: inline-block;
  width: 100%;
  padding-bottom: 8px;
}

.law-article {
  margin-top: 20px;
  margin-bottom: 8px;
  color: #0d1b2a;
}

.law-text {
  margin-bottom: 12px;
  text-align: justify;
}

/* Résumé IA */
.resume-ia-content p {
  font-size: 14px;
  color: #555;
  line-height: 1.7;
  white-space: pre-line;
  background: #f8f9fa;
  padding: 14px;
  border-radius: 10px;
  border-left: 3px solid #1a1a2e;
}

.no-resume {
  font-size: 13px;
  color: #aaa;
  margin-bottom: 12px;
}

.btn-ia {
  padding: 10px 20px;
  background: #1a1a2e;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s;
}

.btn-ia:hover:not(:disabled) { background: #0d1b2a; }
.btn-ia:disabled { opacity: 0.5; cursor: not-allowed; }

.btn-ia-toggle {
  margin-top: 10px;
  padding: 8px 16px;
  background: transparent;
  color: #1a1a2e;
  border: 1px solid #1a1a2e;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-ia-toggle:hover {
  background: #1a1a2e;
  color: white;
}

.resume-placeholder {
  padding: 24px;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px dashed #cbd5e1;
  text-align: center;
}

.placeholder-info {
  font-size: 13px;
  color: #64748b;
  margin-bottom: 16px;
  font-style: italic;
}

/* Simulation */
.sim-intro {
  font-size: 13px;
  color: #888;
  margin-bottom: 14px;
}

.sim-form {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  align-items: flex-end;
  margin-bottom: 14px;
}

.sim-group {
  display: flex;
  flex-direction: column;
  gap: 4px;
  flex: 1;
  min-width: 140px;
}

.sim-group label {
  font-size: 11px;
  font-weight: 600;
  color: #888;
  text-transform: uppercase;
}

.sim-select {
  padding: 9px 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 13px;
  outline: none;
  font-family: 'DM Sans', sans-serif;
  background: white;
}

.sim-select:focus { border-color: #1a1a2e; }

.sim-result {
  background: #f8f9fa;
  border-radius: 10px;
  padding: 14px;
  border-left: 3px solid #1a1a2e;
}

.sim-result-header {
  font-size: 11px;
  font-weight: 700;
  color: #1a1a2e;
  text-transform: uppercase;
  margin-bottom: 8px;
}

.sim-result p {
  font-size: 13px;
  color: #555;
  line-height: 1.6;
  white-space: pre-line;
}

/* Commentaires */
.commentaire-write {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.com-avatar-write {
  width: 36px;
  height: 36px;
  background: #1a1a2e;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 14px;
  flex-shrink: 0;
}

.com-input-wrap {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.com-textarea {
  width: 100%;
  padding: 10px 14px;
  border: 1px solid #ddd;
  border-radius: 10px;
  font-size: 14px;
  outline: none;
  font-family: 'DM Sans', sans-serif;
  resize: vertical;
  transition: border-color 0.2s;
}

.com-textarea:focus { border-color: #1a1a2e; }

.btn-envoyer {
  align-self: flex-end;
  padding: 8px 18px;
  background: #1a1a2e;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
}

.btn-envoyer:disabled { opacity: 0.5; cursor: not-allowed; }

.com-login-msg {
  font-size: 13px;
  color: #888;
  margin-bottom: 16px;
}

.link-login {
  color: #1a1a2e;
  font-weight: 600;
  cursor: pointer;
  text-decoration: underline;
}

.commentaires-list {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.com-item {
  display: flex;
  gap: 10px;
}

.com-avatar {
  width: 34px;
  height: 34px;
  background: #f0f0f0;
  color: #555;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 13px;
  flex-shrink: 0;
}

.com-content {
  flex: 1;
}

.com-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 4px;
}

.com-auteur {
  font-size: 13px;
  font-weight: 700;
  color: #1a1a2e;
}

.com-date {
  font-size: 11px;
  color: #aaa;
}

.com-texte {
  font-size: 13px;
  color: #555;
  line-height: 1.5;
  background: #f8f9fa;
  padding: 10px 14px;
  border-radius: 8px;
}

/* Sondages */
.sondages-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.sondage-item {
  padding: 14px;
  background: #f8f9fa;
  border-radius: 10px;
}

.sondage-question {
  font-size: 14px;
  font-weight: 600;
  color: #1a1a2e;
  margin-bottom: 12px;
  line-height: 1.4;
}

.sondage-bars {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 12px;
}

.bar-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.bar-label {
  font-size: 12px;
  font-weight: 600;
  width: 50px;
  flex-shrink: 0;
}

.pour-label { color: #2E7D32; }
.contre-label { color: #C62828; }

.bar-wrap {
  flex: 1;
  height: 7px;
  background: #e0e0e0;
  border-radius: 50px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: 50px;
  transition: width 0.6s ease;
}

.pour-fill { background: #2E7D32; }
.contre-fill { background: #C62828; }

.bar-pct {
  font-size: 12px;
  font-weight: 600;
  color: #333;
  width: 35px;
  text-align: right;
}

.sondage-vote-btns {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  margin-bottom: 8px;
}

.btn-vote {
  padding: 8px;
  background: white;
  color: #1a1a2e;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s;
}

.btn-vote:hover, .btn-vote.active {
  background: #1a1a2e;
  color: white;
  border-color: #1a1a2e;
}

.btn-vote-contre {
  padding: 8px;
  background: white;
  color: #C62828;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s;
}

.btn-vote-contre:hover, .btn-vote-contre.active {
  background: #C62828;
  color: white;
  border-color: #C62828;
}

.mon-vote-msg {
  font-size: 11px;
  color: #888;
  text-align: center;
  font-style: italic;
}

.vote-login-msg {
  font-size: 12px;
  color: #aaa;
  text-align: center;
  padding: 8px 0;
}

/* Pétitions */
.petitions-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.petition-mini {
  padding: 14px;
  background: #f8f9fa;
  border-radius: 10px;
}

.petition-mini-titre {
  font-size: 13px;
  font-weight: 600;
  color: #1a1a2e;
  margin-bottom: 6px;
}

.petition-mini-sig {
  font-size: 12px;
  color: #888;
  margin-bottom: 10px;
}

.btn-signer-mini {
  width: 100%;
  padding: 8px;
  background: white;
  color: #1a1a2e;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s;
}

.btn-signer-mini:hover {
  background: #1a1a2e;
  color: white;
}

.btn-signer-mini.signed {
  background: #1a1a2e;
  color: white;
  border-color: #1a1a2e;
}


.pdf-placeholder {
  padding: 60px 40px;
  background: linear-gradient(145deg, #ffffff, #f0f0f0);
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  justify-content: center;
  align-items: center;
}

.pdf-placeholder:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 25px rgba(0,0,0,0.1);
}

.placeholder-content {
  text-align: center;
  max-width: 300px;
}

.document-icon {
  position: relative;
  display: inline-block;
  margin-bottom: 20px;
}

.icon-file {
  font-size: 80px;
  line-height: 1;
}

.pdf-badge {
  position: absolute;
  bottom: 0;
  right: -10px;
  background: #e74c3c;
  color: white;
  padding: 4px 8px;
  border-radius: 4px;
  font-size: 14px;
  font-weight: 800;
  box-shadow: 0 2px 5px rgba(0,0,0,0.2);
}

.placeholder-text {
  font-size: 18px;
  font-weight: 600;
  color: #1a1a2e;
  margin-bottom: 8px;
}

.file-name {
  font-size: 13px;
  color: #888;
  display: block;
  margin-bottom: 20px;
  word-break: break-all;
}

.btn-ouvrir {
  background: #1a1a2e;
  color: white;
  border: none;
  padding: 12px 30px;
  border-radius: 25px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-ouvrir:hover {
  background: #34495e;
  transform: scale(1.05);
}

.pdf-viewer-wrap {
  position: relative;
  background: #525659;
  min-height: 800px;
}

.pdf-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100px 20px;
  background: #f9f9f9;
  color: #1a1a2e;
}

.pdf-fallback {
  margin-top: 20px;
  font-size: 13px;
  color: #666;
}

.pdf-fallback a {
  color: #3498db;
  text-decoration: underline;
  font-weight: 600;
}

.pdf-iframe {
  width: 100%;
  height: 800px;
  border: none;
  display: block;
}

.pdf-toolbar {
  display: flex;
  gap: 10px;
  padding: 10px 20px;
  background: #333;
  color: white;
}

.btn-tool.close {
  margin-left: auto;
  background: rgba(255,255,255,0.1);
}

.btn-tool.close:hover {
  background: #e74c3c;
}

.no-pdf-msg {
  text-align: center;
  padding: 60px 20px;
  background: #fdfdfd;
  color: #888;
}

.no-data {
  text-align: center;
  padding: 20px;
  color: #bbb;
  font-size: 13px;
  background: #f9f9f9;
  border-radius: 8px;
}
</style>