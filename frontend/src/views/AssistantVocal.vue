<template>
  <div class="vocal-app">

    <!-- ═══════════ SIDEBAR ═══════════ -->
    <aside class="chat-sidebar" :class="{ collapsed: sidebarCollapsed }">

      <div class="sidebar-top">
        <div class="sidebar-logo" v-if="!sidebarCollapsed">
          <span class="logo-c">Civic</span><span class="logo-t">Tech CI</span>
        </div>
        <button class="btn-toggle" @click="sidebarCollapsed = !sidebarCollapsed">
          {{ sidebarCollapsed ? '→' : '←' }}
        </button>
      </div>

      <div v-if="!sidebarCollapsed" class="sidebar-body">

        <button class="btn-new-chat" @click="nouvelleConversation">
          + Nouvelle conversation
        </button>

        <div class="history-block">
          <p class="block-label">Historique</p>
          <!-- TODO: Backend — charger l'historique des conversations vocales depuis l'API -->
          <div v-if="true" class="h-empty">Aucune conversation</div>
        </div>

        <!-- Langues disponibles -->
        <div class="history-block">
          <p class="block-label">Langues disponibles</p>
          <div
            v-for="(lang, i) in langues"
            :key="i"
            class="langue-item"
            :class="{ selected: langueSelectionnee === lang.code }"
            @click="langueSelectionnee = lang.code"
          >
            <span class="lang-flag">{{ lang.flag }}</span>
            <span class="lang-name">{{ lang.nom }}</span>
            <span v-if="langueSelectionnee === lang.code" class="lang-check">✓</span>
          </div>
        </div>

      </div>

      <div v-else class="sidebar-mini">
        <button class="mini-new" @click="nouvelleConversation" title="Nouvelle conv">+</button>
      </div>

      <!-- Profil utilisateur connecté -->
      <div class="sidebar-footer" v-if="!sidebarCollapsed">
        <div class="sf-avatar">{{ userInitial }}</div>
        <div class="sf-info">
          <p class="sf-name">{{ displayName }}</p>
          <p class="sf-status">{{ isConnected ? '● Connecté' : '○ Non connecté' }}</p>
        </div>
        <button @click="retourAccueil" class="sf-home">⌂</button>
      </div>

    </aside>

    <!-- ═══════════ MAIN ═══════════ -->
    <main class="chat-main">

      <!-- Header -->
      <header class="chat-header">
        <div class="header-left">
          <div class="header-model">
            <span class="live-dot" :class="{ recording: isRecording }"></span>
            <span class="model-name">Assistant Vocal CivicCI</span>
          </div>
          <span class="model-desc">
            Parlez en langues locales · Accessible à tous
          </span>
        </div>
        <div class="header-right">
          <div class="lang-quick">
            <button
              v-for="l in langues"
              :key="l.code"
              :class="['lang-btn', { active: langueSelectionnee === l.code }]"
              @click="langueSelectionnee = l.code"
            >
              {{ l.flag }} {{ l.nom }}
            </button>
          </div>
          <router-link to="/accueil" class="btn-back">← Accueil</router-link>
        </div>
      </header>

      <!-- Messages -->
      <div class="messages-area" ref="messagesContainer">

        <!-- Welcome -->
        <div v-if="messages.length === 0" class="welcome">

          <div class="welcome-mic-anim">
             <img src="../assets/micro3.png" style="width:48px;opacity:0.5;margin-bottom:12px" />
          </div>

          <h1 class="welcome-title">Parlez, on vous comprend</h1>
          
          <div class="welcome-features">
            <div v-for="(f, i) in features" :key="i" class="feature-item">
              <span class="feature-text">{{ f.icon }} {{ f.text }}</span>
            </div>
          </div>

          <div class="welcome-cards">
            <div
              v-for="(c, i) in welcomeCards"
              :key="i"
              class="welcome-card"
              @click="utiliserSuggestion(c.q)"
            >
              <p class="wc-text">{{ c.q }}</p>
            </div>
          </div>

        </div>

        <!-- Messages -->
        <div v-else class="msg-list">
          <div
            v-for="(msg, i) in messages"
            :key="i"
            :class="['msg-row', msg.role === 'user' ? 'msg-user' : 'msg-bot']"
          >
            <div v-if="msg.role === 'bot'" class="av-bot">🤖</div>

            <div :class="['msg-bubble', msg.role === 'user' ? 'bubble-user' : 'bubble-bot']">
              <div v-if="msg.isVocal && msg.role === 'user'" class="vocal-badge">
                🎤 Message vocal
              </div>
              <div v-if="msg.typing" class="typing">
                <span></span><span></span><span></span>
              </div>
              <p v-else class="msg-text">{{ msg.content }}</p>
            </div>

            <div v-if="msg.role === 'user'" class="av-user">
              {{ userInitial }}
            </div>
          </div>
        </div>

      </div>

      <div class="input-area">

        <!-- Transcription en cours -->
        <div v-if="transcription" class="transcription-preview">
          <span class="trans-text">"{{ transcription }}"</span>
        </div>

        <!-- Barre ondes pendant enregistrement -->
        <div v-if="isRecording" class="recording-bar">
          <span class="rec-dot"></span>
          <span class="rec-time">{{ recordingTime }}</span>
          <div class="rec-waves">
            <div v-for="n in 20" :key="n" class="wave-bar" :style="{ animationDelay: (n * 0.06) + 's' }"></div>
          </div>
        </div>

<div class="input-row">
  <div class="input-box" :class="{ focused: inputFocused }">
    <textarea
      v-model="inputMsg"
      ref="inputRef"
      :placeholder="`Écrivez en ${langueActuelle}...`"
      class="the-input"
      rows="1"
      @keydown.enter.exact.prevent="envoyerTexte"
      @input="autoResize"
      @focus="inputFocused = true"
      @blur="inputFocused = false"
    ></textarea>
  </div>

  <!-- Bouton envoyer OU micro (comme WhatsApp) -->
  <button
    v-if="inputMsg.trim()"
    class="btn-action btn-send-action"
    @click="envoyerTexte"
    :disabled="isProcessing"
  >
    <span v-if="isProcessing" class="loader"></span>
    <span v-else>➤</span>
  </button>

  <button
    v-else
    class="btn-action btn-mic-action"
    :class="{ recording: isRecording, processing: isProcessing }"
    @mousedown="startRecording"
    @mouseup="stopRecording"
    @touchstart.prevent="startRecording"
    @touchend.prevent="stopRecording"
  >
    <span v-if="isProcessing" class="loader"></span>
    <span v-else-if="isRecording">⏹</span>
    <img v-else src="../assets/micro4.png" class="mic-img" />
  </button>
</div>
</div>

    </main>

  </div>
</template>

<script setup>
import { ref, computed, nextTick, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

// Profil utilisateur depuis le store
const isConnected = computed(() => authStore.isAuthenticated)
const displayName = computed(() => {
  if (authStore.isAuthenticated) {
    return authStore.username || authStore.user?.first_name || 'Utilisateur'
  }
  return 'Visiteur'
})
const userInitial = computed(() => {
  const name = displayName.value
  return name ? name.charAt(0).toUpperCase() : '?'
})

const sidebarCollapsed = ref(false)
const messages = ref([])
const inputMsg = ref('')
const inputFocused = ref(false)
const messagesContainer = ref(null)
const inputRef = ref(null)
const conversationActive = ref(null)
const isRecording = ref(false)
const isProcessing = ref(false)
const transcription = ref('')
const langueSelectionnee = ref('fr')
const recordingTime = ref('0:00')

let recordingTimer = null
let recordingSeconds = 0
let timerInterval = null

const langues = [
  { code: 'fr', nom: 'Français', flag: '🇫🇷' },
  { code: 'dioula', nom: 'Dioula', flag: '🇨🇮' },
]

const langueActuelle = computed(() => {
  const l = langues.find(l => l.code === langueSelectionnee.value)
  return l ? l.nom : 'Français'
})

const features = [
  {  text: 'Parlez au lieu d\'écrire' },
  {  text: 'Langues locales' },
  {  text: 'Accessible à tous' },
  {  text: 'Réponse instantanée' },
]

function getTime() {
  return new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })
}

// ═══ ENREGISTREMENT VOCAL (style WhatsApp) ═══
function startRecording() {
  if (isProcessing.value) return
  isRecording.value = true
  transcription.value = ''
  recordingSeconds = 0
  recordingTime.value = '0:00'

  // Timer d'enregistrement
  timerInterval = setInterval(() => {
    recordingSeconds++
    const m = Math.floor(recordingSeconds / 60)
    const s = recordingSeconds % 60
    recordingTime.value = `${m}:${s.toString().padStart(2, '0')}`
  }, 1000)

  // Simulation transcription
  const mots = ['Bonjour...', 'Bonjour je voudrais...', 'Bonjour je voudrais savoir...', 'Bonjour je voudrais savoir mes droits...']
  let idx = 0
  recordingTimer = setInterval(() => {
    if (idx < mots.length) {
      transcription.value = mots[idx++]
    }
  }, 600)
}

function stopRecording() {
  if (!isRecording.value) return
  clearInterval(recordingTimer)
  clearInterval(timerInterval)
  isRecording.value = false

  if (transcription.value) {
    const msgVocal = transcription.value
    transcription.value = ''
    envoyerVocal(msgVocal)
  }
}

async function envoyerVocal(texte) {
  isProcessing.value = true

  messages.value.push({
    role: 'user',
    content: texte,
    isVocal: true,
    time: getTime()
  })

  await nextTick()
  scrollBottom()

  messages.value.push({ role: 'bot', content: '', typing: true, time: getTime() })
  await nextTick()
  scrollBottom()

  // TODO: Backend — envoyer l'audio ou le texte transcrit à l'API vocale
  await new Promise(r => setTimeout(r, 1800))

  const reponsesDemo = [
    `Bonjour ! En tant que citoyen ivoirien, vous avez le droit à l'information sur toutes les lois votées par l'Assemblée Nationale.`,
    `La Côte d'Ivoire garantit à chaque citoyen des droits fondamentaux incluant le droit à l'éducation, à la santé et à la participation civique.`,
    `Pour répondre à votre préoccupation, voici les démarches à suivre auprès de votre mairie...`,
  ]

  const last = messages.value.length - 1
  messages.value[last] = {
    role: 'bot',
    content: reponsesDemo[Math.floor(Math.random() * reponsesDemo.length)],
    typing: false,
    time: getTime()
  }

  isProcessing.value = false
  await nextTick()
  scrollBottom()
}

async function envoyerTexte() {
  const q = inputMsg.value.trim()
  if (!q || isProcessing.value) return

  isProcessing.value = true
  messages.value.push({ role: 'user', content: q, isVocal: false, time: getTime() })
  inputMsg.value = ''
  resetHeight()
  await nextTick()
  scrollBottom()

  messages.value.push({ role: 'bot', content: '', typing: true, time: getTime() })
  await nextTick()
  scrollBottom()

  // TODO: Backend — envoyer la question texte à l'API Gemini vocal
  await new Promise(r => setTimeout(r, 1500))

  const last = messages.value.length - 1
  messages.value[last] = {
    role: 'bot',
    content: `Merci pour votre question : "${q}". Notre assistant analyse votre demande en ${langueActuelle.value}.`,
    typing: false,
    time: getTime()
  }

  isProcessing.value = false
  await nextTick()
  scrollBottom()
}

function utiliserSuggestion(s) { inputMsg.value = s; inputRef.value?.focus() }
function nouvelleConversation() { messages.value = []; inputMsg.value = ''; conversationActive.value = null }
function scrollBottom() { if (messagesContainer.value) messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight }
function autoResize(e) { e.target.style.height = 'auto'; e.target.style.height = Math.min(e.target.scrollHeight, 120) + 'px' }
function resetHeight() { if (inputRef.value) inputRef.value.style.height = 'auto' }
function retourAccueil() { router.push('/accueil') }

onMounted(() => inputRef.value?.focus())

onBeforeUnmount(() => {
  clearInterval(recordingTimer)
  clearInterval(timerInterval)
})
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');

* { box-sizing: border-box; margin: 0; padding: 0; }

.vocal-app {
  display: flex;
  height: 100vh;
  width: 100vw;
  background: #2d3748;
  font-family: 'Plus Jakarta Sans', sans-serif;
  color: #1a1a2e;
  overflow: hidden;
}
/* ═══════════════════════════════════
   SIDEBAR — fond bleu sombre
   ═══════════════════════════════════ */
.chat-sidebar {
  width: 250px;
  min-width: 250px;
  background: #1a2332;
  border-right: 1px solid rgba(255,255,255,0.06);
  display: flex;
  flex-direction: column;
  transition: width 0.3s ease, min-width 0.3s ease;
  overflow: hidden;
}

.chat-sidebar.collapsed { width: 56px; min-width: 56px; }

.sidebar-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 18px 16px;
  border-bottom: 1px solid rgba(255,255,255,0.06);
  flex-shrink: 0;
}

.sidebar-logo { font-size: 18px; font-weight: 700; }
.logo-c { color: #F47920; }
.logo-t { color: #009A44; }

.btn-toggle {
  width: 28px; height: 28px;
  background: rgba(244,121,32,0.1);
  border: 1px solid rgba(244,121,32,0.2);
  border-radius: 7px;
  color: #F47920;
  cursor: pointer;
  font-size: 11px;
  display: flex; align-items: center; justify-content: center;
  transition: all 0.2s;
  flex-shrink: 0;
}
.btn-toggle:hover { background: rgba(244,121,32,0.2); }

.sidebar-body {
  flex: 1;
  overflow-y: auto;
  padding: 16px 14px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  scrollbar-width: none;
}

.btn-new-chat {
  width: 100%;
  padding: 11px 16px;
  background: #F47920;
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'Plus Jakarta Sans', sans-serif;
  transition: all 0.2s;
}
.btn-new-chat:hover { background: #e06510; box-shadow: 0 4px 14px rgba(244,121,32,0.3); }

.history-block { display: flex; flex-direction: column; gap: 4px; }

.block-label {
  font-size: 10px;
  font-weight: 600;
  color: rgba(255,255,255,0.2);
  text-transform: uppercase;
  letter-spacing: 1.5px;
  padding: 0 4px;
  margin-bottom: 6px;
}

.h-empty { font-size: 12px; color: #374151; padding: 4px 10px; }

/* Langues */
.langue-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  border: 1px solid transparent;
}
.langue-item:hover { background: rgba(255,255,255,0.04); }
.langue-item.selected { background: rgba(0,154,68,0.1); border-color: rgba(0,154,68,0.25); }

.lang-flag { font-size: 16px; }
.lang-name { font-size: 12px; color: #6b7280; flex: 1; }
.langue-item.selected .lang-name { color: #009A44; font-weight: 600; }
.lang-check { font-size: 12px; color: #009A44; font-weight: 700; }

.sidebar-mini {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 14px 0;
  gap: 10px;
}

.mini-new {
  width: 36px; height: 36px;
  background: rgba(244,121,32,0.15);
  border: 1px solid rgba(244,121,32,0.3);
  border-radius: 9px;
  color: #F47920;
  font-size: 18px;
  cursor: pointer;
  display: flex; align-items: center; justify-content: center;
  transition: all 0.2s;
}
.mini-new:hover { background: rgba(244,121,32,0.25); }

.sidebar-footer {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px;
  border-top: 1px solid rgba(255,255,255,0.05);
  flex-shrink: 0;
}

.sf-avatar {
  width: 34px; height: 34px;
  background: #F47920;
  border-radius: 9px;
  display: flex; align-items: center; justify-content: center;
  font-size: 14px; font-weight: 700; color: white;
  flex-shrink: 0;
}

.sf-info { flex: 1; min-width: 0; }
.sf-name { font-size: 12px; font-weight: 600; color: #94a3b8; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.sf-status { font-size: 10px; color: #374151; margin-top: 2px; }

.sf-home {
  background: transparent;
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 7px;
  color: #4a5568;
  cursor: pointer;
  font-size: 15px;
  padding: 5px 8px;
  transition: all 0.2s;
}
.sf-home:hover { border-color: rgba(244,121,32,0.3); color: #F47920; }
/* ═══════════════════════════════════
   MAIN CHAT — fond blanc cassé
   ═══════════════════════════════════ */
.chat-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: #d5d0ca;
  position: relative;
}

/* Header */
.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 28px;
  background: rgba(255,255,255,0.5);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid rgba(0,0,0,0.06);
  flex-shrink: 0;
  z-index: 10;
  flex-wrap: wrap;
  gap: 10px;
}

.header-left { display: flex; flex-direction: column; gap: 3px; }

.header-model {
  display: flex;
  align-items: center;
  gap: 8px;
}

.live-dot {
  width: 8px; height: 8px;
  background: #22c55e;
  border-radius: 50%;
  box-shadow: 0 0 8px rgba(34,197,94,0.5);
  animation: blink 2s ease-in-out infinite;
  transition: all 0.3s;
}

.live-dot.recording {
  background: #e53e3e;
  box-shadow: 0 0 12px rgba(229,62,62,0.8);
  animation: blink-red 0.5s ease-in-out infinite;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

@keyframes blink-red {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.6; transform: scale(1.3); }
}

.model-name { font-size: 15px; font-weight: 700; color: #2d2d2d; }
.model-desc { font-size: 11px; color: #8a8580; }

.header-right { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }

.lang-quick { display: flex; gap: 6px; }

.lang-btn {
  padding: 5px 12px;
  background: rgba(255,255,255,0.4);
  border: 1px solid rgba(0,0,0,0.06);
  border-radius: 50px;
  color: #6b7280;
  font-size: 11px;
  cursor: pointer;
  font-family: 'Plus Jakarta Sans', sans-serif;
  transition: all 0.2s;
}
.lang-btn:hover { border-color: #009A44; color: #374151; }
.lang-btn.active { background: #f0fdf4; border-color: #86efac; color: #009A44; font-weight: 600; }

.btn-back {
  padding: 7px 14px;
  background: rgba(255,255,255,0.5);
  border: 1px solid rgba(0,0,0,0.06);
  border-radius: 8px;
  color: #5a5550;
  text-decoration: none;
  font-size: 12px;
  font-weight: 600;
  transition: all 0.2s;
}
.btn-back:hover { background: rgba(255,255,255,0.8); color: #F47920; }

/* ═══ MESSAGES ═══ */
.messages-area {
  flex: 1;
  overflow-y: auto;
  scroll-behavior: smooth;
  scrollbar-width: thin;
  scrollbar-color: rgba(0,0,0,0.1) transparent;
}

/* Welcome */
.welcome {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 100%;
  padding: 32px 24px;
  text-align: center;
}

.welcome-mic-anim {
  margin-bottom: 20px;
}

.mic-center {
  font-size: 40px;
  filter: drop-shadow(0 4px 12px rgba(244,121,32,0.3));
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-6px); }
}

.welcome-title {
  font-size: 28px;
  font-weight: 700;
  color: #2d2d2d;
  letter-spacing: -0.5px;
  margin-bottom: 12px;
}

.welcome-desc {
  font-size: 14px;
  color: #5a5550;
  line-height: 1.7;
  max-width: 440px;
  margin-bottom: 28px;
}

.welcome-desc strong { color: #F47920; }

.welcome-features {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  justify-content: center;
  margin-bottom: 32px;
}

.feature-item {
  padding: 7px 14px;
  background: rgba(255,255,255,0.5);
  border: 1px solid rgba(0,0,0,0.05);
  border-radius: 50px;
  font-size: 11px;
  color: #5a5550;
}

.welcome-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  max-width: 620px;
  width: 100%;
}

.welcome-card {
  background: rgba(255,255,255,0.55);
  border: 1px solid rgba(0,0,0,0.05);
  border-radius: 14px;
  padding: 18px 14px;
  cursor: pointer;
  text-align: left;
  transition: all 0.25s ease;
}

.welcome-card:hover {
  background: rgba(255,255,255,0.8);
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(0,0,0,0.06);
}

.wc-text { font-size: 12px; color: #5a5550; line-height: 1.5; font-weight: 500; }
.welcome-card:hover .wc-text { color: #2d2d2d; }

/* Messages */
.msg-list {
  padding: 24px 0 10px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.msg-row {
  display: flex;
  align-items: flex-end;
  gap: 10px;
  padding: 6px 28px;
}

.msg-user { flex-direction: row-reverse; }
.msg-bot { flex-direction: row; }

.av-bot {
  width: 34px; height: 34px;
  background: rgba(255,255,255,0.7);
  border: 1.5px solid rgba(0,0,0,0.06);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 16px;
  flex-shrink: 0;
}

.av-user {
  width: 34px; height: 34px;
  background: #F47920;
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 13px; font-weight: 700; color: white;
  flex-shrink: 0;
}

.msg-bubble { max-width: 68%; position: relative; }

.bubble-user {
  background: #F47920;
  border-radius: 18px 18px 4px 18px;
  padding: 10px 16px;
  box-shadow: 0 2px 8px rgba(244,121,32,0.15);
}

.bubble-bot {
  background: rgba(255,255,255,0.75);
  border: 1px solid rgba(0,0,0,0.04);
  border-radius: 18px 18px 18px 4px;
  padding: 10px 16px;
  max-width: 75%;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.vocal-badge {
  font-size: 9px;
  font-weight: 600;
  color: rgba(255,255,255,0.7);
  margin-bottom: 4px;
}

.msg-text {
  font-size: 14px;
  line-height: 1.65;
  word-break: break-word;
}

.bubble-user .msg-text { color: white; }
.bubble-bot .msg-text { color: #2d2d2d; }

/* Typing */
.typing {
  display: flex;
  gap: 5px;
  padding: 4px 2px;
  align-items: center;
}

.typing span {
  width: 6px; height: 6px;
  background: #c5bfb8;
  border-radius: 50%;
  animation: bounce 1.3s ease-in-out infinite;
}
.typing span:nth-child(2) { animation-delay: 0.15s; }
.typing span:nth-child(3) { animation-delay: 0.3s; }

@keyframes bounce {
  0%, 60%, 100% { transform: translateY(0); background: #c5bfb8; }
  30% { transform: translateY(-7px); background: #F47920; }
}

/* ═══ INPUT AREA — Style WhatsApp ═══ */
.input-area {
  padding: 10px 16px 14px;
  background: rgba(255,255,255,0.3);
  backdrop-filter: blur(12px);
  border-top: 1px solid rgba(0,0,0,0.05);
  flex-shrink: 0;
}

/* Transcription */
.transcription-preview {
  padding: 6px 14px;
  background: rgba(244,121,32,0.08);
  border: 1px solid rgba(244,121,32,0.15);
  border-radius: 8px;
  margin-bottom: 8px;
}

.trans-text { font-size: 12px; color: #F47920; font-style: italic; }

/* Recording bar (style WhatsApp) */
.recording-bar {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 14px;
  background: rgba(229,62,62,0.06);
  border: 1px solid rgba(229,62,62,0.12);
  border-radius: 8px;
  margin-bottom: 8px;
}

.rec-dot {
  width: 8px; height: 8px;
  background: #e53e3e;
  border-radius: 50%;
  animation: blink-red 0.6s ease-in-out infinite;
  flex-shrink: 0;
}

.rec-time {
  font-size: 13px;
  font-weight: 600;
  color: #e53e3e;
  min-width: 32px;
  flex-shrink: 0;
}

.rec-waves {
  display: flex;
  align-items: center;
  gap: 2px;
  flex: 1;
  height: 20px;
}

.wave-bar {
  width: 2.5px;
  background: #e53e3e;
  border-radius: 2px;
  animation: wave 0.8s ease-in-out infinite;
  opacity: 0.6;
}

@keyframes wave {
  0%, 100% { height: 4px; opacity: 0.3; }
  50% { height: 18px; opacity: 0.8; }
}

/* Input row — style WhatsApp */
.input-row {
  display: flex;
  align-items: flex-end;
  gap: 8px;
}

.input-box {
  flex: 1;
  background: rgba(255,255,255,0.7);
  border: 1.5px solid rgba(0,0,0,0.07);
  border-radius: 24px;
  padding: 8px 16px;
  transition: all 0.3s;
}

.input-box.focused {
  background: rgba(255,255,255,0.9);
  border-color: #F47920;
  box-shadow: 0 0 0 3px rgba(244,121,32,0.08);
}

.the-input {
  width: 100%;
  background: transparent;
  border: none;
  outline: none;
  color: #2d2d2d;
  font-size: 14px;
  font-family: 'Plus Jakarta Sans', sans-serif;
  line-height: 1.5;
  resize: none;
  min-height: 22px;
  max-height: 120px;
  overflow-y: auto;
  scrollbar-width: none;
}
.the-input::placeholder { color: #a09a95; }

/* Bouton action (micro ou envoyer) — style WhatsApp */
.btn-action {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  border: none;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
  flex-shrink: 0;
  font-size: 18px;
  padding: 0;
  overflow: hidden;
}

.btn-send-action {
  background: #F47920;
  color: white;
  box-shadow: 0 2px 8px rgba(244,121,32,0.2);
}
.btn-send-action:hover:not(:disabled) {
  background: #e06510;
  box-shadow: 0 4px 14px rgba(244,121,32,0.3);
}
.btn-send-action:disabled {
  background: #c5bfb8;
  cursor: not-allowed;
}

.btn-mic-action {
  background: #F47920;
  color: white;
  box-shadow: 0 2px 8px rgba(244,121,32,0.2);
}
.btn-mic-action:hover {
  background: #e06510;
  box-shadow: 0 4px 14px rgba(244,121,32,0.3);
}
.btn-mic-action.recording {
  background: #e53e3e;
  box-shadow: 0 0 16px rgba(229,62,62,0.3);
  animation: mic-pulse 0.6s ease-in-out infinite;
}
.btn-mic-action.processing {
  background: #009A44;
  cursor: wait;
}

/* Image micro bien contenue dans le cercle */
.mic-img {
  width: 24px;
  height: 24px;
  object-fit: contain;
  display: block;
  margin: 0;
  padding: 0;
  opacity: 1;
  filter: brightness(10);
}

@keyframes mic-pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.08); }
}

.loader {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
  display: inline-block;
}

@keyframes spin { to { transform: rotate(360deg); } }

/* Responsive */
@media (max-width: 768px) {
  .chat-sidebar { display: none; }
  .welcome-cards { grid-template-columns: repeat(2, 1fr); }
  .msg-row { padding: 6px 14px; }
  .input-area { padding: 8px 10px 12px; }
  .lang-quick { display: none; }
  .chat-header { padding: 12px 16px; }
  .msg-bubble, .bubble-bot { max-width: 85%; }
}

@media (max-width: 480px) {
  .welcome-cards { grid-template-columns: 1fr; }
  .welcome-features { display: none; }
}
</style>