<template>
  <div class="dashboard-citoyen">

    <!-- SIDEBAR  -->
    <aside class="sidebar">
      <div class="sidebar-logo">
        <router-link to="/accueil">
          <span class="logo-civic">Civic</span><span class="logo-tech">Tech CI</span>
        </router-link>
      </div>

      <div class="sidebar-user">
        <div class="user-avatar">
          {{ usernameInitiale }}
        </div>
        <p class="user-name">{{ nomAffiche }}</p>
        <p class="user-role">{{ roleAffiche }}</p>
      </div>

      <nav class="sidebar-nav">
        <button
          v-for="item in menuItems"
          :key="item.id"
          :class="['sidebar-item', { active: sectionActive === item.id }]"
          @click="sectionActive = item.id"
        >
          <span class="sidebar-icon">{{ item.icon }}</span>
          <span class="sidebar-label">{{ item.label }}</span>
          <span v-if="item.id === 'notifications' && nbNotifsNonLues > 0" class="notif-badge">
            {{ nbNotifsNonLues }}
          </span>
        </button>
      </nav>

      <div class="sidebar-footer">
        <router-link to="/accueil" class="btn-retour">
          ← Retour à l'accueil
        </router-link>
        <button @click="seDeconnecter" class="btn-logout">
          Déconnexion
        </button>
      </div>
    </aside>

    <!-- CONTENU PRINCIPAL -->
    <main class="dashboard-main">

      <!-- HEADER  -->
      <div class="dashboard-header">
        <div>
          <h1 class="dashboard-title">{{ titreSection }}</h1>
          <p class="dashboard-subtitle">{{ sousTitreSection }}</p>
        </div>
        <div class="header-date">
          {{ dateAujourdhui }}
        </div>
      </div>

      <!--VUE D'ENSEMBLE -->
      <section v-if="sectionActive === 'overview'">

        <div v-if="loadingStats" class="loading-center">
          <div class="spinner"></div>
        </div>

        <div v-else class="stats-grid">
          <div class="stat-card orange">
            <div class="stat-info">
              <p class="stat-number">{{ stats.nb_commentaires || 0 }}</p>
              <p class="stat-label">Commentaires</p>
            </div>
          </div>
          <div class="stat-card green">
            <div class="stat-info">
              <p class="stat-number">{{ stats.nb_petitions_creees || 0 }}</p>
              <p class="stat-label">Pétitions créées</p>
            </div>
          </div>
          <div class="stat-card blue">
            <div class="stat-info">
              <p class="stat-number">{{ stats.nb_petitions_signees || 0 }}</p>
              <p class="stat-label">Pétitions signées</p>
            </div>
          </div>
          <div class="stat-card purple">
            <div class="stat-info">
              <p class="stat-number">{{ stats.nb_votes || 0 }}</p>
              <p class="stat-label">Votes</p>
            </div>
          </div>
          <div class="stat-card teal">
            <div class="stat-info">
              <p class="stat-number">{{ stats.nb_preoccupations || 0 }}</p>
              <p class="stat-label">Préoccupations</p>
            </div>
          </div>
          <div class="stat-card red">
            <div class="stat-info">
              <p class="stat-number">{{ stats.nb_notifications_non_lues || 0 }}</p>
              <p class="stat-label">Notifications non lues</p>
            </div>
          </div>
        </div>

        <!-- Raccourcis -->
        <div class="shortcuts">
          <h3 class="section-sub-title">Accès rapide</h3>
          <div class="shortcuts-grid">
            <button @click="sectionActive = 'commentaires'" class="shortcut-card">
              <span>Mes commentaires</span>
            </button>
            <button @click="sectionActive = 'petitions'" class="shortcut-card">
              <span>Mes pétitions</span>
            </button>
            <button @click="sectionActive = 'votes'" class="shortcut-card">
              <span>Mes votes</span>
            </button>
            <button @click="sectionActive = 'notifications'" class="shortcut-card">
              <span>Notifications</span>
            </button>
          </div>
        </div>
      </section>

      <!-- MES COMMENTAIRES -->
      <section v-if="sectionActive === 'commentaires'">
        <div v-if="loadingCommentaires" class="loading-center">
          <div class="spinner"></div>
        </div>

        <div v-else-if="commentaires.length === 0" class="empty-state">
          <p>Vous n'avez encore posté aucun commentaire.</p>
          <router-link to="/accueil" class="btn-action">
            Explorer les lois
          </router-link>
        </div>

        <div v-else class="liste-items">
          <div
            v-for="com in commentaires"
            :key="com.id"
            class="item-card"
          >
            <div class="item-card-header">
              <span class="item-tag orange">
                {{ com.loi_titre || com.petition_titre || 'Commentaire' }}
              </span>
              <span class="item-date">{{ formatDate(com.date_creation) }}</span>
            </div>
            <p class="item-contenu">{{ com.contenu }}</p>
            <div v-if="com.loi_id" class="item-actions">
              <router-link :to="`/lois/${com.loi_id}`" class="btn-voir-loi">
                Voir la loi →
              </router-link>
            </div>
          </div>
        </div>
      </section>

      <!-- MES PÉTITIONS -->
      <section v-if="sectionActive === 'petitions'">
        <div v-if="loadingPetitions" class="loading-center">
          <div class="spinner"></div>
        </div>

        <div v-else>
          <!-- Pétitions créées -->
          <div class="sub-section">
            <h3 class="section-sub-title">
              Pétitions que j'ai créées
              <span class="count-badge">{{ mesPetitions.creees?.length || 0 }}</span>
            </h3>

            <div v-if="mesPetitions.creees?.length === 0" class="empty-state-small">
              Vous n'avez pas encore créé de pétition.
            </div>

            <div v-else class="liste-items">
              <div
                v-for="p in mesPetitions.creees"
                :key="'c-' + p.id"
                class="item-card"
              >
                <div class="item-card-header">
                  <span class="item-tag green">Créée par moi</span>
                  <span class="item-date">{{ formatDate(p.date_creation) }}</span>
                </div>
                <h4 class="item-titre">{{ p.titre }}</h4>
                <p class="item-contenu">{{ p.description?.substring(0, 100) }}...</p>
                <div class="item-footer">
                  <span class="sig-count"> {{ p.nombre_signatures }} signature(s)</span>
                  <span v-if="p.loi_titre" class="loi-badge">{{ p.loi_titre }}</span>
                </div>
              </div>
            </div>
          </div>

          <!-- Pétitions signées -->
          <div class="sub-section">
            <h3 class="section-sub-title">
              Pétitions que j'ai signées
              <span class="count-badge">{{ mesPetitions.signees?.length || 0 }}</span>
            </h3>

            <div v-if="mesPetitions.signees?.length === 0" class="empty-state-small">
              Vous n'avez signé aucune pétition pour le moment.
            </div>

            <div v-else class="liste-items">
              <div
                v-for="p in mesPetitions.signees"
                :key="'s-' + p.id"
                class="item-card"
              >
                <div class="item-card-header">
                  <span class="item-tag blue"> Signée</span>
                  <span class="item-date">{{ formatDate(p.date_creation) }}</span>
                </div>
                <h4 class="item-titre">{{ p.titre }}</h4>
                <p class="item-contenu">{{ p.description?.substring(0, 100) }}...</p>
                <div class="item-footer">
                  <span class="sig-count"> {{ p.nombre_signatures }} signature(s)</span>
                  <span v-if="p.loi_titre" class="loi-badge">{{ p.loi_titre }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- MES VOTES -->
      <section v-if="sectionActive === 'votes'">
        <div v-if="loadingVotes" class="loading-center">
          <div class="spinner"></div>
        </div>

        <div v-else-if="mesVotes.votes?.length === 0" class="empty-state">
          <p>Vous n'avez encore voté à aucun sondage.</p>
          <router-link to="/accueil" class="btn-action">
            Voir les sondages
          </router-link>
        </div>

        <div v-else>
          <div class="votes-summary">
            <div class="vote-sum-card pour">
              <p class="vs-number">{{ mesVotes.total_pour || 0 }}</p>
              <p class="vs-label">Votes POUR</p>
            </div>
            <div class="vote-sum-card contre">
              <p class="vs-number">{{ mesVotes.total_contre || 0 }}</p>
              <p class="vs-label">Votes CONTRE</p>
            </div>
            <div class="vote-sum-card total">
              <p class="vs-number">{{ mesVotes.total_votes || 0 }}</p>
              <p class="vs-label">Total votes</p>
            </div>
          </div>

          <div class="liste-items">
            <div
              v-for="vote in mesVotes.votes"
              :key="vote.id"
              class="item-card"
            >
              <div class="item-card-header">
                <span :class="['item-tag', vote.mon_vote === 'pour' ? 'green' : 'red']">
                  {{ vote.mon_vote === 'pour' ? 'Voté POUR' : ' Voté CONTRE' }}
                </span>
                <span class="item-date">{{ formatDate(vote.date_creation) }}</span>
              </div>
              <h4 class="item-titre">{{ vote.question }}</h4>
              <div class="vote-bars">
                <div class="mini-bar-row">
                  <span class="mini-label">Pour</span>
                  <div class="mini-bar">
                    <div
                      class="mini-fill pour-fill"
                      :style="{ width: getPourcentage(vote.pour, vote.contre) + '%' }"
                    ></div>
                  </div>
                  <span class="mini-pct">{{ getPourcentage(vote.pour, vote.contre) }}%</span>
                </div>
                <div class="mini-bar-row">
                  <span class="mini-label">Contre</span>
                  <div class="mini-bar">
                    <div
                      class="mini-fill contre-fill"
                      :style="{ width: getPourcentage(vote.contre, vote.pour) + '%' }"
                    ></div>
                  </div>
                  <span class="mini-pct">{{ getPourcentage(vote.contre, vote.pour) }}%</span>
                </div>
              </div>
              <div v-if="vote.loi_id" class="item-actions">
                <router-link :to="`/lois/${vote.loi_id}`" class="btn-voir-loi">
                  Voir la loi →
                </router-link>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!--MES PRÉOCCUPATIONS -->
      <section v-if="sectionActive === 'preoccupations'">
        <div class="section-top-actions">
          <button @click="showFormPreoc = !showFormPreoc" class="btn-primary">
            {{ showFormPreoc ? '✕ Annuler' : '+ Nouvelle préoccupation' }}
          </button>
        </div>

        <!-- Formulaire -->
        <div v-if="showFormPreoc" class="form-card">
          <h3 class="form-title">Soumettre une préoccupation</h3>
          <div class="form-grid">
            <div class="form-group">
              <label>Titre *</label>
              <input v-model="newPreoc.titre" type="text" placeholder="Titre de votre préoccupation" />
            </div>
            <div class="form-group">
              <label>Localité *</label>
              <select v-model="newPreoc.localite">
                <option value="">Choisir...</option>
                <option v-for="loc in localites" :key="loc.value" :value="loc.value">
                  {{ loc.label }}
                </option>
              </select>
            </div>
            <div class="form-group">
              <label>Catégorie *</label>
              <select v-model="newPreoc.categorie" required class="dashboard-input">
                <option value="" disabled>Sélectionnez une catégorie...</option>
                <option value="education">Éducation & Enseignement</option>
                <option value="sante">Santé Publique</option>
                <option value="securite">Justice & Sécurité</option>
                <option value="social">Affaires Sociales & Famille</option>
                <option value="environnement">Environnement & Ressources</option>
                <option value="economie">Économie & Finances</option>
                <option value="gouvernance">Gouvernance & Institutions</option>
                <option value="autre">Autre</option>
              </select>
            </div>
            <div class="form-group full-width">
              <label>Description *</label>
              <textarea v-model="newPreoc.description" rows="4" placeholder="Décrivez le problème..."></textarea>
            </div>
          </div>
          <p v-if="preocSuccess" class="msg-success">Préoccupation envoyée !</p>
          <p v-if="preocError" class="msg-error"> {{ preocError }}</p>
          <button @click="soumettrePreoc" :disabled="loadingPreoc" class="btn-submit">
            {{ loadingPreoc ? 'Envoi...' : 'Soumettre' }}
          </button>
        </div>

        <!-- Liste -->
        <div v-if="loadingPreoccupations" class="loading-center">
          <div class="spinner"></div>
        </div>

        <div v-else-if="mesPreoccupations.length === 0 && !showFormPreoc" class="empty-state">
          <p>Vous n'avez soumis aucune préoccupation.</p>
        </div>

        <div v-else class="liste-items">
          <div
            v-for="p in mesPreoccupations"
            :key="p.id"
            class="item-card"
          >
            <div class="item-card-header">
              <span class="item-tag teal"> {{ p.localite }}</span>
              <span class="item-tag orange">{{ categorieLabel(p.categorie) }}</span>
              <span class="item-date">{{ formatDate(p.date_creation) }}</span>
            </div>
            <h4 class="item-titre">{{ p.titre }}</h4>
            <p class="item-contenu">{{ p.description }}</p>
          </div>
        </div>
      </section>

      <!-- NOTIFICATIONS -->
      <section v-if="sectionActive === 'notifications'">
        <div class="section-top-actions">
          <button
            v-if="nbNotifsNonLues > 0"
            @click="marquerToutesLues"
            class="btn-secondary"
          >
            ✓ Tout marquer comme lu
          </button>
        </div>

        <div v-if="loadingNotifications" class="loading-center">
          <div class="spinner"></div>
        </div>

        <div v-else-if="notifications.length === 0" class="empty-state">
          <p>Aucune notification pour le moment.</p>
        </div>

        <div v-else class="liste-items">
          <div
            v-for="notif in notifications"
            :key="notif.id"
            :class="['item-card notif-card', { unread: !notif.lu }]"
            @click="cliquerNotification(notif)"
            style="cursor: pointer;"
          >
            <div class="item-card-header">
              <span :class="['notif-dot', { unread: !notif.lu }]"></span>
              <span class="item-date">{{ formatDate(notif.date_creation) }}</span>
            </div>
            <p class="notif-message">{{ notif.message }}</p>
            <p v-if="notif.message.includes('actualité législative')" style="font-size:12px;color:#F47920;margin-top:6px;">→ Cliquez pour voir et commenter</p>
          </div>
        </div>
      </section>

      <!--  MON PROFIL -->
      <section v-if="sectionActive === 'profil'">
        <div v-if="loadingProfil" class="loading-center">
          <div class="spinner"></div>
        </div>

        <div v-else class="profil-container">

          <!-- Infos générales -->
          <div class="profil-card">
            <h3 class="profil-section-title">Informations personnelles</h3>

            <div class="form-grid">
              <div class="form-group">
                <label>Prénom</label>
                <input v-model="profilEdit.first_name" type="text" placeholder="Votre prénom" />
              </div>
              <div class="form-group">
                <label>Nom</label>
                <input v-model="profilEdit.last_name" type="text" placeholder="Votre nom" />
              </div>
              <div class="form-group">
                <label>Email</label>
                <input v-model="profilEdit.email" type="email" placeholder="votre@email.com" />
              </div>
              <div class="form-group">
                <label>Téléphone</label>
                <input v-model="profilEdit.telephone" type="tel" placeholder="+225 00 00 00 00" />
              </div>
              <div class="form-group">
                <label>Localité</label>
                <select v-model="profilEdit.localite">
                  <option value="">Choisir votre localité</option>
                  <option v-for="loc in localites" :key="loc.value" :value="loc.value">
                    {{ loc.label }}
                  </option>
                </select>
              </div>
            </div>

            <p v-if="profilSuccessMsg" class="msg-success"> {{ profilSuccessMsg }}</p>
            <p v-if="profilErrorMsg" class="msg-error"> {{ profilErrorMsg }}</p>

            <button @click="sauvegarderProfil" :disabled="loadingSaveProfil" class="btn-submit">
              {{ loadingSaveProfil ? 'Sauvegarde...' : 'Sauvegarder' }}
            </button>
          </div>

          <!-- Changer mot de passe -->
          <div class="profil-card">
            <h3 class="profil-section-title">Changer le mot de passe</h3>
            <div class="form-grid">
              <div class="form-group full-width">
                <label>Ancien mot de passe</label>
                <input v-model="mdp.ancien" type="password" placeholder="Ancien mot de passe" />
              </div>
              <div class="form-group">
                <label>Nouveau mot de passe</label>
                <input v-model="mdp.nouveau" type="password" placeholder="Nouveau mot de passe" />
              </div>
              <div class="form-group">
                <label>Confirmer</label>
                <input v-model="mdp.confirmer" type="password" placeholder="Confirmer le mot de passe" />
              </div>
            </div>
            <p v-if="mdpSuccessMsg" class="msg-success"> {{ mdpSuccessMsg }}</p>
            <p v-if="mdpErrorMsg" class="msg-error"> {{ mdpErrorMsg }}</p>
            <button @click="changerMotDePasse" :disabled="loadingMdp" class="btn-submit">
              {{ loadingMdp ? 'Modification...' : 'Modifier le mot de passe' }}
            </button>
          </div>

        </div>
      </section>

      <!-- RÉSUMÉ HEBDOMADAIRE IA -->
      <section v-if="sectionActive === 'resume'">
        <div class="resume-container">
          <div class="resume-hero">
            <div class="resume-icon">🤖</div>
            <h2 class="resume-title">Résumé Hebdomadaire IA</h2>
            <p class="resume-desc">
              Recevez chaque semaine un résumé personnalisé des actualités législatives
              ivoiriennes, généré par l'intelligence artificielle Gemini.
            </p>
          </div>

          <div class="resume-card">
            <div class="abonnement-status">
              <div class="status-info">
                <p class="status-label">Statut de votre abonnement</p>
                <p :class="['status-value', profil.abonnement_resume ? 'active' : 'inactive']">
                  {{ profil.abonnement_resume ? 'Abonné — Résumé hebdomadaire activé' : ' Non abonné' }}
                </p>
                <p v-if="profil.email" class="status-email">
                  Envoyé à : <strong>{{ profil.email }}</strong>
                </p>
              </div>

              <button
                @click="toggleAbonnement"
                :class="['btn-abonnement', profil.abonnement_resume ? 'desabonner' : 'sabonner']"
                :disabled="loadingAbonnement"
              >
                {{ loadingAbonnement ? 'Mise à jour...' :
                   profil.abonnement_resume ? 'Se désabonner' : "S'abonner gratuitement" }}
              </button>
            </div>

            <div class="resume-features">
              <div class="feature-item">
                <div>
                  <p class="feature-title">Nouvelles lois de la semaine</p>
                  <p class="feature-desc">Résumé des projets de loi déposés et adoptés</p>
                </div>
              </div>
              <div class="feature-item">
                <div>
                  <p class="feature-title">Résultats des sondages</p>
                  <p class="feature-desc">Synthèse des votes citoyens de la semaine</p>
                </div>
              </div>
              <div class="feature-item">
                <div>
                  <p class="feature-title">Préoccupations de votre localité</p>
                  <p class="feature-desc">Les problèmes signalés près de chez vous</p>
                </div>
              </div>
              <div class="feature-item">
                <div>
                  <p class="feature-title">Impact personnalisé</p>
                  <p class="feature-desc">Analyse IA selon votre profil et localité</p>
                </div>
              </div>
            </div>
          </div>

          <p v-if="abonnementMsg" class="msg-success" style="text-align:center; margin-top: 16px;">
             {{ abonnementMsg }}
          </p>
        </div>
      </section>

    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import api from '../services/api'

const router = useRouter()
const authStore = useAuthStore()

// ══ NAVIGATION ══
const sectionActive = ref('overview')

const menuItems = [
  { id: 'overview', label: "Vue d'ensemble" },
  { id: 'commentaires', label: 'Mes commentaires' },
  { id: 'petitions', label: 'Mes pétitions' },
  { id: 'votes', label: 'Mes votes' },
  { id: 'preoccupations', label: 'Mes préoccupations' },
  { id: 'notifications', label: 'Notifications' },
  { id: 'profil', label: 'Mon profil' },
  { id: 'resume', label: 'Résumé IA' },
]

const titreSection = computed(() => {
  const map = {
    overview: 'Vue d\'ensemble',
    commentaires: 'Mes commentaires',
    petitions: 'Mes pétitions',
    votes: 'Mes votes',
    preoccupations: 'Mes préoccupations',
    notifications: 'Notifications',
    profil: 'Mon profil',
    resume: 'Résumé hebdomadaire IA',
  }
  return map[sectionActive.value] || ''
})

const sousTitreSection = computed(() => {
  const map = {
    overview: `Bonjour ${authStore.username || ''},`,
    commentaires: 'Historique de vos interventions',
    petitions: 'Pétitions créées et signées',
    votes: 'Vos participations aux sondages',
    preoccupations: 'Problèmes signalés dans votre localité',
    notifications: 'Vos alertes et mises à jour',
    profil: 'Gérez vos informations personnelles',
    resume: 'Recevez les actualités législatives par email',
  }
  return map[sectionActive.value] || ''
})

const categoriesData = [
  { value: 'gouvernance', label: 'Gouvernance & Institutions' },
  { value: 'economie', label: 'Économie & Finances' },
  { value: 'social', label: 'Affaires Sociales & Famille' },
  { value: 'sante', label: 'Santé Publique' },
  { value: 'education', label: 'Éducation & Enseignement' },
  { value: 'securite', label: 'Justice & Sécurité' },
  { value: 'environnement', label: 'Environnement & Ressources' },
  { value: 'autre', label: 'Autre' }
];

function categorieLabel(cat) {
  const c = categoriesData.find(x => x.value === cat)
  return c ? c.label : cat
}

//  DONNÉES 
const stats = ref({})
const commentaires = ref([])
const mesPetitions = ref({ creees: [], signees: [] })
const mesVotes = ref({ votes: [], total_pour: 0, total_contre: 0, total_votes: 0 })
const mesPreoccupations = ref([])
const notifications = ref([])
const profil = ref({})
const profilEdit = ref({})

// LOADING 
const loadingStats = ref(true)
const loadingCommentaires = ref(true)
const loadingPetitions = ref(true)
const loadingVotes = ref(true)
const loadingPreoccupations = ref(true)
const loadingNotifications = ref(true)
const loadingProfil = ref(true)
const loadingSaveProfil = ref(false)
const loadingMdp = ref(false)
const loadingPreoc = ref(false)
const loadingAbonnement = ref(false)

//  MESSAGES 
const profilSuccessMsg = ref('')
const profilErrorMsg = ref('')
const mdpSuccessMsg = ref('')
const mdpErrorMsg = ref('')
const preocSuccess = ref(false)
const preocError = ref('')
const abonnementMsg = ref('')

// FORMULAIRES
const showFormPreoc = ref(false)
const newPreoc = ref({ titre: '', localite: '', categorie: 'education', description: '' })
const mdp = ref({ ancien: '', nouveau: '', confirmer: '' })

//  COMPUTED 
const usernameInitiale = computed(() => {
  const name = profil.value.username || authStore.username || 'C'
  return name.charAt(0).toUpperCase()
})

const nbNotifsNonLues = computed(() => {
  return notifications.value.filter(n => !n.lu).length
})

const dateAujourdhui = computed(() => {
  return new Date().toLocaleDateString('fr-FR', {
    weekday: 'long', day: 'numeric', month: 'long', year: 'numeric'
  })
})

//  LOCALITÉS 
const localites = [
  { value: 'abidjan', label: 'Abidjan' },
  { value: 'bouake', label: 'Bouaké' },
  { value: 'yamoussoukro', label: 'Yamoussoukro' },
  { value: 'daloa', label: 'Daloa' },
  { value: 'san_pedro', label: 'San-Pédro' },
  { value: 'korhogo', label: 'Korhogo' },
  { value: 'man', label: 'Man' },
  { value: 'gagnoa', label: 'Gagnoa' },
  { value: 'soubre', label: 'Soubré' },
  { value: 'dabou', label: 'Dabou' },
  { value: 'odienne', label: 'Odienné' },
  { value: 'bondoukou', label: 'Bondoukou' },
  { value: 'autre', label: 'Autre' },
]

//  FONCTIONS 


function getLocalUser() {
  try {
    return JSON.parse(localStorage.getItem('user') || '{}')
  } catch {
    return {}
  }
}

const nomAffiche = computed(() => {
  const localUser = getLocalUser()
  const p = profil.value || {}

  return (
    [p.first_name, p.last_name].filter(Boolean).join(' ') ||
    p.username ||
    [localUser.first_name, localUser.last_name].filter(Boolean).join(' ') ||
    localUser.username ||
    'Utilisateur'
  )
})

const roleAffiche = computed(() => {
  const p = profil.value || {}
  const role = p.role || p.type_utilisateur || localStorage.getItem('user_role')

  if (role === 'parlementaire') return 'Parlementaire'
  return 'Citoyen'
})
async function chargerTout() {
  await Promise.all([
    chargerStats(),
    chargerProfil(),
    chargerCommentaires(),
    chargerPetitions(),
    chargerVotes(),
    chargerPreoccupations(),
    chargerNotifications(),
  ])
}

async function chargerStats() {
  try {
    const res = await api.get('/moi/stats/')
    stats.value = res.data
  } catch (e) {
    console.error('Stats:', e)
  } finally {
    loadingStats.value = false
  }
}

async function chargerProfil() {
  try {
    const res = await api.get('/moi/profil/')
    profil.value = res.data
    profilEdit.value = { ...res.data }
  } catch (e) {
    console.error('Profil:', e)
  } finally {
    loadingProfil.value = false
  }
}

async function chargerCommentaires() {
  try {
    const res = await api.get('/moi/commentaires/')
    commentaires.value = res.data
  } catch (e) {
    console.error('Commentaires:', e)
  } finally {
    loadingCommentaires.value = false
  }
}

async function chargerPetitions() {
  try {
    const res = await api.get('/moi/petitions/')
    mesPetitions.value = res.data
  } catch (e) {
    console.error('Pétitions:', e)
  } finally {
    loadingPetitions.value = false
  }
}

async function chargerVotes() {
  try {
    const res = await api.get('/moi/votes/')
    mesVotes.value = res.data
  } catch (e) {
    console.error('Votes:', e)
  } finally {
    loadingVotes.value = false
  }
}

async function chargerPreoccupations() {
  try {
    const res = await api.get('/moi/preoccupations/')
    mesPreoccupations.value = res.data
  } catch (e) {
    console.error('Préoccupations:', e)
  } finally {
    loadingPreoccupations.value = false
  }
}

async function chargerNotifications() {
  try {
    const res = await api.get('/notifications/')
    notifications.value = res.data
  } catch (e) {
    console.error('Notifications:', e)
  } finally {
    loadingNotifications.value = false
  }
}

async function cliquerNotification(notif) {
  if (!notif.lu) {
    try {
      await api.patch(`/notifications/${notif.id}/`, { lu: true })
      notif.lu = true
    } catch (e) {}
  }
  if (notif.message.toLowerCase().includes('actualité législative')) {
    router.push('/accueil#legislation')
  }
}

async function marquerToutesLues() {
  try {
    await api.post('/notifications/marquer-lues/')
    notifications.value = notifications.value.map(n => ({ ...n, lu: true }))
    stats.value.nb_notifications_non_lues = 0
  } catch (e) {
    console.error(e)
  }
}

async function sauvegarderProfil() {
  profilSuccessMsg.value = ''
  profilErrorMsg.value = ''
  loadingSaveProfil.value = true
  try {
    const res = await api.patch('/moi/profil/', {
      email: profilEdit.value.email,
      first_name: profilEdit.value.first_name,
      last_name: profilEdit.value.last_name,
      telephone: profilEdit.value.telephone,
      localite: profilEdit.value.localite,
    })
    profil.value = res.data
    profilSuccessMsg.value = 'Profil mis à jour avec succès !'
  } catch (e) {
    console.log(e)
    profilErrorMsg.value = 'Erreur lors de la sauvegarde.'
  } finally {
    loadingSaveProfil.value = false
  }
}

async function changerMotDePasse() {
  mdpSuccessMsg.value = ''
  mdpErrorMsg.value = ''

  if (mdp.value.nouveau !== mdp.value.confirmer) {
    mdpErrorMsg.value = 'Les deux mots de passe ne correspondent pas.'
    return
  }

  loadingMdp.value = true
  try {
    await api.post('/moi/mot-de-passe/', {
      ancien_mot_de_passe: mdp.value.ancien,
      nouveau_mot_de_passe: mdp.value.nouveau,
    })
    mdpSuccessMsg.value = 'Mot de passe modifié avec succès !'
    mdp.value = { ancien: '', nouveau: '', confirmer: '' }
  } catch (e) {
    mdpErrorMsg.value = e.response?.data?.error || 'Erreur lors du changement.'
  } finally {
    loadingMdp.value = false
  }
}

async function soumettrePreoc() {
  preocSuccess.value = false
  preocError.value = ''
  if (!newPreoc.value.titre || !newPreoc.value.localite || !newPreoc.value.description) {
    preocError.value = 'Tous les champs sont obligatoires.'
    return
  }
  loadingPreoc.value = true
  try {
    await api.post('/preoccupations/', newPreoc.value)
    preocSuccess.value = true
    newPreoc.value = { titre: '', localite: '', categorie: 'education', description: '' }
    await chargerPreoccupations()
    await chargerStats()
    setTimeout(() => { showFormPreoc.value = false }, 2000)
  } catch (e) {
    console.log(e)
    preocError.value = 'Erreur lors de l\'envoi.'
  } finally {
    loadingPreoc.value = false
  }
}

async function toggleAbonnement() {
  loadingAbonnement.value = true
  abonnementMsg.value = ''
  try {
    const res = await api.patch('/moi/profil/', {
      abonnement_resume: !profil.value.abonnement_resume
    })
    profil.value.abonnement_resume = res.data.abonnement_resume
    abonnementMsg.value = profil.value.abonnement_resume
      ? 'Vous êtes maintenant abonné au résumé hebdomadaire !'
      : 'Vous vous êtes désabonné.'
  } catch (e) {
    console.error(e)
  } finally {
    loadingAbonnement.value = false
  }
}

function seDeconnecter() {
  authStore.deconnexion()
  router.push('/')
}

function formatDate(date) {
  if (!date) return ''
  return new Date(date).toLocaleDateString('fr-FR', {
    day: 'numeric', month: 'short', year: 'numeric'
  })
}

function getPourcentage(valeur, autre) {
  const total = (valeur || 0) + (autre || 0)
  return total === 0 ? 50 : Math.round((valeur / total) * 100)
}

onMounted(() => chargerTout())
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;800&family=DM+Sans:wght@300;400;500;600;700&display=swap');

* { box-sizing: border-box; margin: 0; padding: 0; }

/* LAYOUT */
.dashboard-citoyen {
  display: flex;
  min-height: 100vh;
  background: #f4f6f9;
  font-family: 'DM Sans', sans-serif;
}

/* SIDEBAR  */
.sidebar {
  width: 260px;
  background: #0d1b2a;
  display: flex;
  flex-direction: column;
  position: fixed;
  top: 0;
  left: 0;
  height: 100vh;
  overflow-y: auto;
  z-index: 50;
}

.sidebar-logo {
  padding: 24px 20px;
  border-bottom: 1px solid rgba(255,255,255,0.08);
}

.sidebar-logo a {
  text-decoration: none;
  font-family: 'Playfair Display', serif;
  font-size: 20px;
  font-weight: 800;
}

.logo-civic { color: #F47920; }
.logo-tech  { color: #009A44; }

.sidebar-user {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 20px;
  border-bottom: 1px solid rgba(255,255,255,0.08);
}

.user-avatar {
  width: 42px;
  height: 42px;
  background: #F47920;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  font-weight: 700;
  flex-shrink: 0;
}

.user-name {
  font-size: 14px;
  font-weight: 600;
  color: white;
}

.user-role {
  font-size: 11px;
  color: rgba(255,255,255,0.4);
  margin-top: 2px;
}

/* ══ NAVIGATION SIDEBAR ══ */
.sidebar-nav {
  flex: 1;
  padding: 12px 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.sidebar-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 20px;
  background: transparent;
  border: none;
  color: rgba(255,255,255,0.55);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  text-align: left;
  transition: all 0.2s;
  font-family: 'DM Sans', sans-serif;
  position: relative;
  border-radius: 0;
}

.sidebar-item:hover {
  background: rgba(255,255,255,0.06);
  color: white;
}

.sidebar-item.active {
  background: rgba(244,121,32,0.15);
  color: #F47920;
  border-left: 3px solid #F47920;
}

.sidebar-icon {
  font-size: 16px;
  flex-shrink: 0;
}

.sidebar-label {
  flex: 1;
}

.notif-badge {
  background: #e53e3e;
  color: white;
  font-size: 10px;
  font-weight: 700;
  padding: 2px 7px;
  border-radius: 50px;
  min-width: 20px;
  text-align: center;
}

/* SIDEBAR FOOTER  */
.sidebar-footer {
  padding: 16px 20px;
  border-top: 1px solid rgba(255,255,255,0.08);
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.btn-retour {
  display: block;
  padding: 9px 14px;
  background: rgba(255,255,255,0.06);
  color: rgba(255,255,255,0.6);
  border-radius: 8px;
  text-decoration: none;
  font-size: 12px;
  font-weight: 500;
  text-align: center;
  transition: all 0.2s;
}

.btn-retour:hover {
  background: rgba(255,255,255,0.12);
  color: white;
}

.btn-logout {
  padding: 9px 14px;
  background: rgba(229,62,62,0.12);
  color: #fc8181;
  border: 1px solid rgba(229,62,62,0.2);
  border-radius: 8px;
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s;
}

.btn-logout:hover {
  background: rgba(229,62,62,0.25);
}

/* CONTENU PRINCIPAL */
.dashboard-main {
  margin-left: 260px;
  flex: 1;
  padding: 32px;
  min-height: 100vh;
}

/* HEADER */
.dashboard-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 32px;
  padding-bottom: 20px;
  border-bottom: 2px solid #e8ecf0;
}

.dashboard-title {
  font-family: 'Playfair Display', serif;
  font-size: 28px;
  font-weight: 700;
  color: #1a1a2e;
}

.dashboard-subtitle {
  font-size: 14px;
  color: #888;
  margin-top: 4px;
}

.header-date {
  font-size: 13px;
  color: #aaa;
  text-align: right;
  padding-top: 4px;
  text-transform: capitalize;
}

/* STATS GRID  */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 32px;
}

.stat-card {
  background: white;
  border-radius: 14px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  border-left: 4px solid transparent;
  transition: transform 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
}

.stat-icon {
  font-size: 28px;
  flex-shrink: 0;
}

.stat-number {
  font-size: 28px;
  font-weight: 800;
  color: #1a1a2e;
  line-height: 1;
}

.stat-label {
  font-size: 12px;
  color: #888;
  margin-top: 3px;
}

/* SHORTCUTS */
.shortcuts {
  margin-top: 8px;
}

.section-sub-title {
  font-size: 16px;
  font-weight: 700;
  color: #1a1a2e;
  margin-bottom: 14px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.count-badge {
  background: #f0f0f0;
  color: #666;
  font-size: 11px;
  padding: 2px 10px;
  border-radius: 50px;
  font-weight: 600;
}

.shortcuts-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.shortcut-card {
  background: white;
  border: 2px solid #eee;
  border-radius: 12px;
  padding: 18px 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  font-size: 13px;
  font-weight: 500;
  color: #555;
  transition: all 0.2s;
}

.shortcut-card:hover {
  border-color: #F47920;
  color: #F47920;
  background: #FFF3E0;
}

.shortcut-icon {
  font-size: 24px;
}

/* LISTE ITEMS  */
.liste-items {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.item-card {
  background: white;
  border-radius: 12px;
  padding: 18px 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
  border: 1px solid #eee;
  transition: box-shadow 0.2s;
}

.item-card:hover {
  box-shadow: 0 4px 16px rgba(0,0,0,0.08);
}

.item-card-header {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
  flex-wrap: wrap;
}

.item-tag {
  padding: 3px 10px;
  border-radius: 50px;
  font-size: 11px;
  font-weight: 600;
}

.item-tag.orange { background: #F47920; color: white; }
.item-date {
  font-size: 11px;
  color: #bbb;
  margin-left: auto;
}

.item-titre {
  font-size: 14px;
  font-weight: 700;
  color: #1a1a2e;
  margin-bottom: 6px;
}

.item-contenu {
  font-size: 13px;
  color: #666;
  line-height: 1.5;
}

.item-footer {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 10px;
  flex-wrap: wrap;
}

.sig-count {
  font-size: 12px;
  color: #888;
}

.loi-badge {
  font-size: 11px;
  background: #f5f5f5;
  color: #666;
  padding: 3px 10px;
  border-radius: 6px;
}

.item-actions {
  margin-top: 12px;
}

.btn-voir-loi {
  font-size: 12px;
  color: #F47920;
  font-weight: 600;
  text-decoration: none;
  transition: color 0.2s;
}

.btn-voir-loi:hover {
  color: #e06010;
}

/*  VOTES  */
.votes-summary {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
  margin-bottom: 24px;
}

.vote-sum-card {
  background: white;
  border-radius: 12px;
  padding: 18px;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
  border-top: 3px solid transparent;
}

.vs-number {
  font-size: 32px;
  font-weight: 800;
  color: #1a1a2e;
}

.vs-label {
  font-size: 12px;
  color: #888;
  margin-top: 4px;
}

.vote-bars {
  margin-top: 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.mini-bar-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.mini-label {
  font-size: 11px;
  color: #888;
  width: 38px;
}

.mini-bar {
  flex: 1;
  height: 6px;
  background: #f0f0f0;
  border-radius: 3px;
  overflow: hidden;
}

.mini-fill {
  height: 100%;
  border-radius: 3px;
  transition: width 0.5s ease;
}

.mini-fill.pour-fill { background:  #888; }
.mini-fill.contre-fill { background: #888; }

.mini-pct {
  font-size: 11px;
  color: #888;
  width: 30px;
  text-align: right;
}

/* NOTIFICATIONS  */
.notif-card {
  border-left: 3px solid transparent;
}

.notif-card.unread {
  border-left-color: #F47920;
  background: #FFFBF7;
}

.notif-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #ddd;
  flex-shrink: 0;
}

.notif-dot.unread {
  background: #F47920;
}

.notif-message {
  font-size: 14px;
  color: #333;
  line-height: 1.5;
}

/* PROFIL  */
.profil-container {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.profil-card {
  background: white;
  border-radius: 14px;
  padding: 28px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
}

.profil-section-title {
  font-size: 16px;
  font-weight: 700;
  color: #1a1a2e;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 2px solid #f0f0f0;
}

/* FORMULAIRES  */
.form-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
  margin-bottom: 16px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-group.full-width {
  grid-column: 1 / -1;
}

.form-group label {
  font-size: 11px;
  font-weight: 600;
  color: #666;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.form-group input,
.form-group select,
.form-group textarea {
  padding: 10px 14px;
  border: 2px solid #eee;
  border-radius: 8px;
  font-size: 14px;
  outline: none;
  font-family: 'DM Sans', sans-serif;
  transition: border-color 0.2s;
  background: white;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  border-color: #F47920;
}

.form-group textarea {
  resize: vertical;
}

/* BOUTONS */
.btn-primary {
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

.btn-primary:hover {
  background: #0d1b2a;
}

.btn-secondary {
  padding: 10px 20px;
  background: #f5f5f5;
  color: #555;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s;
}

.btn-secondary:hover {
  background: #eee;
}

.btn-submit {
  padding: 11px 24px;
  background: #F47920;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s;
}

.btn-submit:hover:not(:disabled) {
  background: #e06010;
}

.btn-submit:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-action {
  display: inline-block;
  padding: 10px 22px;
  background: #F47920;
  color: white;
  border-radius: 8px;
  text-decoration: none;
  font-size: 13px;
  font-weight: 600;
  margin-top: 12px;
  transition: all 0.2s;
}

.btn-action:hover {
  background: #e06010;
}

/* ══ SECTION ACTIONS ══ */
.section-top-actions {
  margin-bottom: 20px;
  display: flex;
  justify-content: flex-end;
}

.sub-section {
  margin-bottom: 32px;
}

/* ══ FORM CARD ══ */
.form-card {
  background: white;
  border-radius: 14px;
  padding: 24px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  margin-bottom: 24px;
  border-top: 3px solid #F47920;
}

.form-title {
  font-size: 15px;
  font-weight: 700;
  color: #1a1a2e;
  margin-bottom: 16px;
}

/*  RÉSUMÉ IA */
.resume-container {
  max-width: 700px;
}

.resume-hero {
  text-align: center;
  margin-bottom: 28px;
}

.resume-icon {
  font-size: 52px;
  margin-bottom: 16px;
}

.resume-title {
  font-family: 'Playfair Display', serif;
  font-size: 26px;
  font-weight: 700;
  color: #1a1a2e;
  margin-bottom: 12px;
}

.resume-desc {
  font-size: 14px;
  color: #666;
  line-height: 1.7;
  max-width: 560px;
  margin: 0 auto;
}

.resume-card {
  background: white;
  border-radius: 16px;
  padding: 28px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.07);
}

.abonnement-status {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 24px;
  margin-bottom: 24px;
  border-bottom: 2px solid #f0f0f0;
  gap: 20px;
  flex-wrap: wrap;
}

.status-label {
  font-size: 11px;
  font-weight: 600;
  color: #aaa;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 6px;
}

.status-value {
  font-size: 15px;
  font-weight: 600;
}

.status-value.active  { color: #009A44; }
.status-value.inactive { color: #aaa; }

.status-email {
  font-size: 12px;
  color: #888;
  margin-top: 4px;
}

.btn-abonnement {
  padding: 11px 22px;
  border: none;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'DM Sans', sans-serif;
  transition: all 0.2s;
  white-space: nowrap;
}

.btn-abonnement.sabonner {
  background: #009A44;
  color: white;
}

.btn-abonnement.sabonner:hover {
  background: #007a36;
}

.btn-abonnement.desabonner {
  background: #fff5f5;
  color: #e53e3e;
  border: 1px solid #fca5a5;
}

.btn-abonnement.desabonner:hover {
  background: #fee2e2;
}

.btn-abonnement:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.resume-features {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.feature-item {
  display: flex;
  align-items: flex-start;
  gap: 14px;
}

.feature-icon {
  font-size: 22px;
  flex-shrink: 0;
  margin-top: 2px;
}

.feature-title {
  font-size: 14px;
  font-weight: 600;
  color: #1a1a2e;
  margin-bottom: 3px;
}

.feature-desc {
  font-size: 12px;
  color: #888;
  line-height: 1.5;
}

/*  MESSAGES */
.msg-success {
  color: #2e7d32;
  font-size: 13px;
  padding: 10px 14px;
  background: #f0fff4;
  border-radius: 8px;
  border-left: 3px solid #009A44;
  margin-bottom: 12px;
}

.msg-error {
  color: #c62828;
  font-size: 13px;
  padding: 10px 14px;
  background: #fff5f5;
  border-radius: 8px;
  border-left: 3px solid #e53e3e;
  margin-bottom: 12px;
}

/* EMPTY STATE  */
.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 14px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.empty-state p {
  font-size: 15px;
  color: #aaa;
}

.empty-state-small {
  padding: 20px;
  background: #f9f9f9;
  border-radius: 10px;
  text-align: center;
  font-size: 13px;
  color: #bbb;
}

/*  LOADING  */
.loading-center {
  display: flex;
  justify-content: center;
  padding: 60px;
}

.spinner {
  width: 36px;
  height: 36px;
  border: 3px solid #f0f0f0;
  border-top-color: #F47920;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* RESPONSIVE */
@media (max-width: 900px) {
  .sidebar {
    width: 60px;
  }
  .sidebar-label,
  .sidebar-logo,
  .sidebar-user,
  .sidebar-footer,
  .user-info {
    display: none;
  }
  .dashboard-main {
    margin-left: 60px;
  }
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  .shortcuts-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 600px) {
  .dashboard-main {
    padding: 20px 14px;
  }
  .stats-grid {
    grid-template-columns: 1fr 1fr;
  }
  .form-grid {
    grid-template-columns: 1fr;
  }
  .votes-summary {
    grid-template-columns: 1fr;
  }
}
</style>