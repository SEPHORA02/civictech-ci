<template>
  <div class="page">

    <!-- Mots flottants fond -->
    <div class="bg-words">
      <span class="bw bw1">Transparence</span>
      <span class="bw bw2">Justice</span>
      <span class="bw bw3">Démocratie</span>
      <span class="bw bw4">Citoyenneté</span>
      <span class="bw bw5">Engagement</span>
      <span class="bw bw6">République</span>
      <span class="bw bw7">Lois</span>
      <span class="bw bw8">Liberté</span>
      <span class="bw bw9">Participation</span>
      <span class="bw bw10">Parlement</span>
    </div>

    <!-- CARTE PRINCIPALE -->
    <div class="card">

      <!-- GAUCHE — Formulaire blanc -->
      <div class="card-left">

        <!-- Toggle -->
        <div class="auth-toggle">
          <button :class="{ active: mode === 'connexion' }" @click="mode = 'connexion'">
            Connexion
          </button>
          <button :class="{ active: mode === 'inscription' }" @click="mode = 'inscription'">
            Inscription
          </button>
        </div>

        <!-- Formulaire Connexion -->
        <form v-if="mode === 'connexion'" @submit.prevent="handleConnexion" class="auth-form">

          <!-- Titre avec image bienvenu -->
          <div class="form-title">
            <img src="../assets/bienvenu.png" alt="Bienvenu" class="title-icon" />
            <div>
              <h2>Bon retour !</h2>
              <p class="subtitle">Connectez-vous à votre espace citoyen</p>
            </div>
          </div>

          <div class="form-group">
            <label>Nom d'utilisateur</label>
            <div class="input-wrapper">
              <img src="../assets/nom_utilisateur.png" alt="" class="field-icon" />
              <input v-model="loginForm.username" type="text" placeholder="Votre nom d'utilisateur" required />
            </div>
          </div>

          <div class="form-group">
            <label>Mot de passe</label>
            <div class="input-wrapper">
              <img src="../assets/code.png" alt="" class="field-icon" />
              <input v-model="loginForm.password" type="password" placeholder="Votre mot de passe" required />
            </div>
          </div>

          <p v-if="errorMessage" class="error-msg">⚠️ {{ errorMessage }}</p>

          <button type="submit" class="btn-primary" :disabled="loading">
            <span v-if="loading" class="spinner"></span>
            {{ loading ? 'Connexion...' : 'Se connecter' }}
          </button>

          <p class="switch-mode">
            Pas encore de compte ?
            <span @click="mode = 'inscription'">S'inscrire</span>
          </p>
        </form>

        <!-- Formulaire Inscription -->
        <form v-else @submit.prevent="handleInscription" class="auth-form">

          <!-- Titre avec image bienvenu -->
          <div class="form-title">
            <img src="../assets/bienvenu.png" alt="Bienvenu" class="title-icon" />
            <div>
              <h2>Rejoignez-nous !</h2>
              <p class="subtitle">Créez votre compte gratuitement</p>
            </div>
          </div>

          <div class="form-group">
            <label>Nom d'utilisateur</label>
            <div class="input-wrapper">
              <img src="../assets/nom_utilisateur.png" alt="" class="field-icon" />
              <input v-model="registerForm.username" type="text" placeholder="Choisissez un nom" required />
            </div>
          </div>

          <div class="form-group">
            <label>Email</label>
            <div class="input-wrapper">
              <img src="../assets/gmail.png" alt="" class="field-icon" />
              <input v-model="registerForm.email" type="email" placeholder="Votre adresse email" required />
            </div>
          </div>

          <div class="form-group">
            <label>Mot de passe</label>
            <div class="input-wrapper">
              <img src="../assets/code.png" alt="" class="field-icon" />
              <input v-model="registerForm.password" type="password" placeholder="Votre mot de passe" required />
            </div>
          </div>

          <div class="form-group">
            <label>Je suis</label>
            <div class="input-wrapper">
              <img src="../assets/nom_utilisateur.png" alt="" class="field-icon" />
              <select v-model="registerForm.role">
                <option value="citoyen">Citoyen</option>
                <option value="citoyen_engage">Citoyen Engagé</option>
                <option value="parlementaire">Parlementaire</option>
              </select>
            </div>
          </div>
          <!-- Champ code parlementaire — apparaît seulement si parlementaire -->
<div class="form-group" v-if="registerForm.role === 'parlementaire'">
  <label>Code parlementaire</label>
  <div class="input-wrapper">
    <img src="../assets/code.png" alt="" class="field-icon" />
    <input
      v-model="registerForm.code_parlementaire"
      type="password"
      placeholder="Entrez votre code parlementaire"
      required
    />
  </div>
  <p class="field-hint">⚠️ Ce code vous a été fourni par l'administration</p>
</div>

          <p v-if="errorMessage" class="error-msg">⚠️ {{ errorMessage }}</p>
          <p v-if="successMessage" class="success-msg">✅ {{ successMessage }}</p>

          <button type="submit" class="btn-primary" :disabled="loading">
            <span v-if="loading" class="spinner"></span>
            {{ loading ? 'Inscription...' : 'Créer mon compte' }}
          </button>

          <p class="switch-mode">
            Déjà un compte ?
            <span @click="mode = 'connexion'">Se connecter</span>
          </p>
        </form>

      </div>

      <!-- DROITE — Identité visuelle -->
      <div class="card-right">

        <div class="armoiries">
          <div class="armoiries-ring">
            <div class="armoiries-inner">
              <img src="../assets/elephant.png" alt="Éléphant CI" class="elephant-img" />
            </div>
          </div>
        </div>

        <div class="identity">
          <p class="republique">RÉPUBLIQUE DE CÔTE D'IVOIRE</p>
          <p class="devise">Union • Discipline • Travail</p>
          <div class="flag-bar">
            <div class="fb-o"></div>
            <div class="fb-w"></div>
            <div class="fb-g"></div>
          </div>
          <h1 class="app-name">CivicTech CI</h1>
          <p class="app-desc">Plateforme de transparence législative<br/>et participation citoyenne</p>
        </div>

        <div class="badges">
          <span class="badge">
            <img src="../assets/assemble_nationale.png" alt="" class="badge-icon" />
            Assemblée Nationale
          </span>
          <span class="badge">
            <img src="../assets/projet_de_lois.png" alt="" class="badge-icon" />
            Projets de Loi
          </span>
          <span class="badge">
            <img src="../assets/chatbot.png" alt="" class="badge-icon" />
            IA Citoyenne
          </span>
        </div>

      </div>

    </div>

  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const mode = ref('connexion')
const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

const loginForm = ref({ username: '', password: '' })
const registerForm = ref({ username: '', email: '', password: '', role: 'citoyen', code_parlementaire: '' })

async function handleConnexion() {
  loading.value = true
  errorMessage.value = ''

  try {
    const result = await authStore.connexion(
      loginForm.value.username,
      loginForm.value.password
    )

    if (!result.success) {
      errorMessage.value = result.message
      return
    }

    if (result.role === 'parlementaire' || result.role === 'admin') {
      await router.push('/dashboard/parlementaire')
    } else {
      await router.push('/compte')
    }
  } catch (error) {
    console.error(error)
    errorMessage.value = 'Erreur lors de la connexion.'
  } finally {
    loading.value = false
  }
}
async function handleInscription() {
  loading.value = true
  errorMessage.value = ''
  successMessage.value = ''
  const result = await authStore.inscription(
    registerForm.value.username,
    registerForm.value.email,
    registerForm.value.password,
    registerForm.value.role,
    registerForm.value.code_parlementaire  
  )
  loading.value = false
  if (result.success) {
    successMessage.value = 'Compte créé ! Connectez-vous maintenant.'
    mode.value = 'connexion'
  } else {
    errorMessage.value = result.message
  }


  
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;800&family=DM+Sans:wght@300;400;500;600;700&display=swap');

* { box-sizing: border-box; margin: 0; padding: 0; }

/* PAGE*/
.page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
  background: linear-gradient(145deg, #0d1b2a 0%, #1a2f4a 50%, #0d2818 100%);
  font-family: 'DM Sans', sans-serif;
}

.page::before {
  content: '';
  position: absolute;
  inset: 0;
  background:
    radial-gradient(ellipse at 20% 20%, rgba(244,121,32,0.08) 0%, transparent 50%),
    radial-gradient(ellipse at 80% 80%, rgba(0,154,68,0.06) 0%, transparent 50%);
  pointer-events: none;
}

/* Mots flottants */
.bg-words { position: absolute; inset: 0; pointer-events: none; z-index: 1; }
.bw {
  position: absolute; font-weight: 800;
  text-transform: uppercase; letter-spacing: 3px;
  animation: floatWord 8s ease-in-out infinite;
}
.bw1  { font-size: 14px; top: 5%;  left: 55%;  color: rgba(255,255,255,0.12); animation-delay: 0s; }
.bw2  { font-size: 12px; top: 3%;  left: 75%;  color: rgba(255,255,255,0.1);  animation-delay: 1s; }
.bw3  { font-size: 16px; top: 22%; right: 2%;  color: rgba(255,255,255,0.08); animation-delay: 2s; }
.bw4  { font-size: 11px; top: 42%; right: 1%;  color: rgba(255,255,255,0.1);  animation-delay: 0.5s; }
.bw5  { font-size: 14px; top: 60%; right: 3%;  color: rgba(255,255,255,0.08); animation-delay: 1.5s; }
.bw6  { font-size: 18px; top: 75%; right: 2%;  color: rgba(255,255,255,0.1);  animation-delay: 2.5s; }
.bw7  { font-size: 16px; top: 55%; left: 55%;  color: rgba(255,255,255,0.08); animation-delay: 3s; }
.bw8  { font-size: 11px; top: 88%; left: 58%;  color: rgba(255,255,255,0.1);  animation-delay: 3.5s; }
.bw9  { font-size: 13px; top: 35%; left: 53%;  color: rgba(255,255,255,0.08); animation-delay: 4s; }
.bw10 { font-size: 15px; top: 90%; right: 5%;  color: rgba(255,255,255,0.1);  animation-delay: 4.5s; }

@keyframes floatWord {
  0%, 100% { transform: translateY(0); }
  50%       { transform: translateY(-12px); }
}

/*  CARTE */
.card {
  position: relative;
  z-index: 10;
  display: flex;
  width: 100%;
  height: 100vh;
}

/*  GAUCHE */
.card-left {
  width: 42%;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 40px 55px;
  box-shadow: 8px 0 40px rgba(0,0,0,0.2);
  z-index: 2;
  overflow-y: auto;
}

/* Toggle */
.auth-toggle {
  display: flex;
  background: #f5f5f5;
  border-radius: 50px;
  padding: 5px;
  margin-bottom: 24px;
  gap: 4px;
}

.auth-toggle button {
  flex: 1; padding: 11px 16px;
  border: none; background: transparent;
  border-radius: 50px; cursor: pointer;
  font-size: 14px; font-weight: 500; color: #888;
  transition: all 0.3s; font-family: 'DM Sans', sans-serif;
}

.auth-toggle button.active {
  background: #F47920; color: white;
  font-weight: 600;
  box-shadow: 0 4px 12px rgba(244,121,32,0.35);
}

/* Titre avec image bienvenu */
.form-title {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-bottom: 24px;
}

.title-icon {
  width: 50px;
  height: 50px;
  object-fit: contain;
  flex-shrink: 0;
}

.form-title h2 {
  font-family: 'Playfair Display', serif;
  font-size: 24px; font-weight: 700;
  color: #1A1A2E; margin-bottom: 3px;
}

.subtitle { color: #aaa; font-size: 12px; }

/* Form */
.form-group { margin-bottom: 16px; }

.form-group label {
  display: block; font-size: 11px; font-weight: 600;
  color: #555; margin-bottom: 7px;
  text-transform: uppercase; letter-spacing: 0.5px;
}

.input-wrapper { position: relative; display: flex; align-items: center; }

.field-icon {
  position: absolute; left: 12px;
  width: 18px; height: 18px;
  object-fit: contain; z-index: 1;
  opacity: 0.45;
}

.input-wrapper input,
.input-wrapper select {
  width: 100%; padding: 13px 14px 13px 44px;
  border: 2px solid #eeeeee; border-radius: 14px;
  font-size: 14px; transition: all 0.3s; outline: none;
  font-family: 'DM Sans', sans-serif; color: #1A1A2E; background: #fafafa;
}

.input-wrapper input:focus,
.input-wrapper select:focus {
  border-color: #F47920; background: #fff;
  box-shadow: 0 0 0 4px rgba(244,121,32,0.08);
}

.btn-primary {
  width: 100%; padding: 14px;
  background: linear-gradient(135deg, #F47920, #e06010);
  color: white; border: none; border-radius: 14px;
  font-size: 15px; font-weight: 600; cursor: pointer;
  transition: all 0.3s; margin-top: 8px;
  font-family: 'DM Sans', sans-serif;
  display: flex; align-items: center; justify-content: center; gap: 8px;
}

.btn-primary:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px rgba(244,121,32,0.4);
}

.btn-primary:disabled { opacity: 0.7; cursor: not-allowed; }

.spinner {
  width: 16px; height: 16px;
  border: 2px solid rgba(255,255,255,0.4);
  border-top-color: white; border-radius: 50%;
  animation: spin 0.8s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

.error-msg {
  color: #e53e3e; font-size: 13px; margin-bottom: 12px;
  padding: 10px 14px; background: #fff5f5;
  border-radius: 10px; border-left: 3px solid #e53e3e;
}

.success-msg {
  color: #009A44; font-size: 13px; margin-bottom: 12px;
  padding: 10px 14px; background: #f0fff4;
  border-radius: 10px; border-left: 3px solid #009A44;
}

.switch-mode { text-align: center; font-size: 13px; color: #aaa; margin-top: 16px; }
.switch-mode span { color: #F47920; font-weight: 600; cursor: pointer; text-decoration: underline; }

/*  DROITE */
.card-right {
  width: 58%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 50px;
  gap: 22px;
  position: relative;
  overflow: hidden;
}

.card-right::before {
  content: '';
  position: absolute;
  top: -120px; right: -120px;
  width: 350px; height: 350px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(244,121,32,0.12) 0%, transparent 70%);
}

.card-right::after {
  content: '';
  position: absolute;
  bottom: -100px; left: -80px;
  width: 300px; height: 300px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(0,154,68,0.1) 0%, transparent 70%);
}

/* Armoiries */
.armoiries { text-align: center; position: relative; z-index: 2; }

.armoiries-ring {
  width: 130px; height: 130px;
  border-radius: 50%;
  background: linear-gradient(135deg, rgba(244,121,32,0.2), rgba(0,154,68,0.15));
  border: 2px solid rgba(244,121,32,0.5);
  display: flex; align-items: center; justify-content: center;
  margin: 0 auto 14px;
  animation: breathe 4s ease-in-out infinite;
}

.armoiries-inner {
  width: 100px; height: 100px;
  border-radius: 50%;
  background: rgba(255,255,255,0.06);
  border: 1px solid rgba(255,255,255,0.12);
  display: flex; align-items: center; justify-content: center;
}

.elephant-img {
  width: 70px; height: 70px;
  object-fit: contain;
  filter: drop-shadow(0 4px 8px rgba(0,0,0,0.3));
}

.stars { color: #F47920; font-size: 18px; letter-spacing: 12px; }

@keyframes breathe {
  0%, 100% { box-shadow: 0 0 40px rgba(244,121,32,0.15); }
  50%       { box-shadow: 0 0 60px rgba(244,121,32,0.35); }
}

/* Identité */
.identity { text-align: center; position: relative; z-index: 2; }
.republique { font-size: 10px; font-weight: 700; color: rgba(255,255,255,0.9); letter-spacing: 2.5px; text-transform: uppercase; margin-bottom: 4px; }
.devise { font-size: 10px; color: rgba(255,255,255,0.5); letter-spacing: 2px; margin-bottom: 18px; }

.flag-bar { display: flex; gap: 4px; justify-content: center; margin-bottom: 18px; }
.fb-o { width: 40px; height: 4px; background: #F47920; border-radius: 2px; }
.fb-w { width: 40px; height: 4px; background: rgba(255,255,255,0.6); border-radius: 2px; }
.fb-g { width: 40px; height: 4px; background: #009A44; border-radius: 2px; }

.app-name {
  font-family: 'Playfair Display', serif;
  font-size: 48px; font-weight: 800;
  color: #ffffff; margin-bottom: 10px;
  text-shadow: 0 4px 20px rgba(0,0,0,0.3);
}

.app-desc { font-size: 13px; color: rgba(255,255,255,0.6); line-height: 1.7; }

/* Badges */
.badges {
  display: flex;
  flex-direction: row;
  gap: 10px;
  flex-wrap: wrap;
  justify-content: center;
  position: relative; z-index: 2;
}

.badge {
  padding: 9px 18px;
  background: rgba(255,255,255,0.08);
  border: 1px solid rgba(255,255,255,0.15);
  border-radius: 50px;
  font-size: 12px; color: rgba(255,255,255,0.8);
  transition: all 0.3s;
  display: flex; align-items: center; gap: 8px;
}

.badge-icon {
  width: 16px; height: 16px;
  object-fit: contain;
  filter: brightness(0) invert(1);
  opacity: 0.8;
}

.badge:hover {
  background: rgba(244,121,32,0.25);
  border-color: rgba(244,121,32,0.5);
  color: #fff;
}
 

.field-hint {
  font-size: 11px;
  color: #F47920;
  margin-top: 5px;
  padding-left: 4px;
}


/* RESPONSIVE */
@media (max-width: 768px) {
  .card { flex-direction: column; height: auto; min-height: 100vh; }
  .card-left { width: 100%; padding: 40px 30px; }
  .card-right { width: 100%; padding: 40px 30px; }
  .app-name { font-size: 36px; }
  .badges { flex-direction: column; align-items: center; }
}
</style>