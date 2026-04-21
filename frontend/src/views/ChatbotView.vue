<template>
  <div class="chat-app">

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

        <div class="search-bar">
          <input type="text" placeholder="Rechercher..." class="search-input" />
        </div>

        <button class="btn-new-chat" @click="nouvelleConversation">
          + Nouvelle conversation
        </button>

        <div class="history-block">
          <div class="block-label-row">
            <p class="block-label">Historique</p>
          </div>
          <div
            v-for="(conv, i) in historique"
            :key="i"
            class="history-item"
            :class="{ active: conversationActive === i }"
            @click="chargerConversation(i)"
          >
            <span class="h-text">{{ conv.titre }}</span>
          </div>
          <div v-if="historique.length === 0" class="h-empty">Aucune conversation</div>
        </div>

        <div class="nav-separator"></div>

      </div>

      <div v-else class="sidebar-mini">
        <button class="mini-new" @click="nouvelleConversation" title="Nouvelle conv">+</button>
      </div>

      <div class="sidebar-footer" v-if="!sidebarCollapsed">
        <div class="sf-avatar">{{ username?.charAt(0)?.toUpperCase() || '?' }}</div>
        <div class="sf-info">
          <p class="sf-name">{{ isConnected ? username : 'Visiteur' }}</p>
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
            <span class="live-dot"></span>
            <span class="model-name">CivicBot IA</span>
          </div>
          <span class="model-desc">Spécialiste législation ivoirienne</span>
        </div>
        <div class="header-right">
          <router-link to="/accueil" class="btn-back">← Accueil</router-link>
        </div>
      </header>

      <!-- Messages -->
      <div class="messages-area" ref="messagesContainer">

        <!-- Welcome -->
        <div v-if="messages.length === 0" class="welcome">
          <p class="welcome-desc">
            Votre assistant IA pour comprendre la législation ivoirienne.<br/>
            Posez vos questions librement.
          </p>

          <div class="welcome-grid">
            <div
              v-for="(c, i) in welcomeCards"
              :key="i"
              class="welcome-card"
              @click="utiliserSuggestion(c.q)"
            >
              <p class="wc-text">{{ c.q }}</p>
            </div>
          </div>

          <div v-if="!isConnected" class="guest-notice">
            <span>Mode visiteur</span>
            <span class="dot-sep">·</span>
            <span>Historique non sauvegardé</span>
            <router-link to="/" class="btn-connect">Se connecter</router-link>
          </div>
        </div>

        <!-- Liste messages -->
        <div v-else class="msg-list">
          <div
            v-for="(msg, i) in messages"
            :key="i"
            :class="['msg-row', msg.role === 'user' ? 'msg-user' : 'msg-bot']"
          >
            <div v-if="msg.role === 'bot'" class="av-bot">
              <div class="av-bot-inner">🤖</div>
            </div>

            <div :class="['msg-bubble', msg.role === 'user' ? 'bubble-user' : 'bubble-bot']">
              <div v-if="msg.typing" class="typing">
                <span></span><span></span><span></span>
              </div>
              <p v-else v-html="formatMsg(msg.content)" class="msg-text"></p>
            </div>

            <div v-if="msg.role === 'user'" class="av-user">
              {{ username?.charAt(0)?.toUpperCase() || '?' }}
            </div>
          </div>
        </div>

      </div>

      <!-- Input -->
      <div class="input-area">
        <div class="input-box" :class="{ focused: inputFocused }">
          <textarea
            v-model="inputMsg"
            ref="inputRef"
            placeholder="Posez votre question..."
            class="the-input"
            rows="1"
            @keydown.enter.exact.prevent="envoyer"
            @input="autoResize"
            @focus="inputFocused = true"
            @blur="inputFocused = false"
          ></textarea>
          <button
            class="btn-send"
            @click="envoyer"
            :disabled="!inputMsg.trim() || loading"
          >
            <span v-if="loading" class="loader"></span>
            <span v-else>Envoyer</span>
          </button>
        </div>
      </div>

    </main>

  </div>
</template>

<script setup>
import { ref, computed, nextTick, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import api from '../services/api'

const router = useRouter()
const authStore = useAuthStore()

const isConnected = computed(() => authStore.isAuthenticated)
const username = computed(() => authStore.username)

const sidebarCollapsed = ref(false)
const messages = ref([])
const inputMsg = ref('')
const loading = ref(false)
const inputFocused = ref(false)
const messagesContainer = ref(null)
const inputRef = ref(null)
const conversationActive = ref(null)

const historique = ref([])

const welcomeCards = [
  { q: "Comment participer à la vie démocratique en Côte d'Ivoire ?" },
  { q: "Quelle est la différence entre une loi et un décret ?" },
  { q: "Comment déposer une pétition citoyenne ?" },
]

function getTime() {
  return new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })
}

function formatMsg(text) {
  if (!text) return ''
  return text
    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.*?)\*/g, '<em>$1</em>')
    .replace(/\n/g, '<br/>')
}

async function envoyer() {
  const q = inputMsg.value.trim()
  if (!q || loading.value) return

  messages.value.push({ role: 'user', content: q, time: getTime() })
  inputMsg.value = ''
  await nextTick()
  scrollBottom()
  resetHeight()

  loading.value = true
  messages.value.push({ role: 'bot', content: '', typing: true, time: getTime() })
  await nextTick()
  scrollBottom()

  try {
    const res = await api.post('/gemini/chat/', { question: q })
    const last = messages.value.length - 1
    messages.value[last] = { role: 'bot', content: res.data.reponse, typing: false, time: getTime() }

    if (isConnected.value && messages.value.length === 2) {
      historique.value.unshift({
        titre: q.substring(0, 38) + (q.length > 38 ? '...' : ''),
        messages: [...messages.value]
      })
    }
  } catch (_e) {
    console.error('Erreur lors de la requête:', _e)
    const last = messages.value.length - 1
    messages.value[last] = { role: 'bot', content: 'Une erreur est survenue. Veuillez réessayer.', typing: false, time: getTime() }
  } finally {
    loading.value = false
    await nextTick()
    scrollBottom()
  }
}

function utiliserSuggestion(s) { inputMsg.value = s; inputRef.value?.focus() }
function nouvelleConversation() { messages.value = []; inputMsg.value = ''; conversationActive.value = null }
function chargerConversation(i) { conversationActive.value = i; messages.value = [...historique.value[i].messages] }
function scrollBottom() { if (messagesContainer.value) messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight }
function autoResize(e) { e.target.style.height = 'auto'; e.target.style.height = Math.min(e.target.scrollHeight, 180) + 'px' }
function resetHeight() { if (inputRef.value) inputRef.value.style.height = 'auto' }
function retourAccueil() { router.push('/accueil') }

onMounted(() => inputRef.value?.focus())
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');

* { box-sizing: border-box; margin: 0; padding: 0; }

.chat-app {
  display: flex;
  height: 100vh;
  width: 100vw;
  background: #2d3748;
  font-family: 'Plus Jakarta Sans', sans-serif;
  color: #1a1a2e;
  overflow: hidden;
}

/* ═══════════════════════════════════
   SIDEBAR — fond sombre élégant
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

.chat-sidebar.collapsed {
  width: 56px;
  min-width: 56px;
}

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
  gap: 16px;
  scrollbar-width: none;
}

.search-bar {
  display: flex;
  align-items: center;
  padding: 9px 14px;
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.08);
  border-radius: 10px;
  transition: all 0.2s;
}
.search-bar:focus-within {
  border-color: rgba(244,121,32,0.4);
  background: rgba(255,255,255,0.06);
}

.search-input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  color: #e2e8f0;
  font-size: 13px;
  font-family: 'Plus Jakarta Sans', sans-serif;
}
.search-input::placeholder { color: #4a5568; }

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
.btn-new-chat:hover {
  background: #e06510;
  box-shadow: 0 4px 16px rgba(244,121,32,0.3);
}

.history-block { display: flex; flex-direction: column; gap: 4px; }

.block-label-row {
  display: flex;
  align-items: center;
  padding: 0 4px;
  margin-bottom: 6px;
}

.block-label {
  font-size: 11px;
  font-weight: 600;
  color: #4a5568;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.history-item {
  display: flex;
  align-items: center;
  padding: 9px 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  border: 1px solid transparent;
}
.history-item:hover { background: rgba(244,121,32,0.06); border-color: rgba(244,121,32,0.15); }
.history-item.active { background: rgba(244,121,32,0.1); border-color: rgba(244,121,32,0.3); }

.h-text {
  font-size: 12px;
  color: #6b7280;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.history-item.active .h-text { color: #F47920; font-weight: 600; }
.history-item:hover .h-text { color: #94a3b8; }

.h-empty { font-size: 12px; color: #374151; padding: 4px 12px; }

.nav-separator {
  height: 1px;
  background: rgba(255,255,255,0.05);
  margin: 4px 0;
}

.sidebar-mini {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12px 0;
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
.sf-name { font-size: 12px; font-weight: 600; color: #94a3b8; }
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
  padding: 14px 30px;
  background: rgba(255,255,255,0.5);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid rgba(0,0,0,0.06);
  flex-shrink: 0;
  z-index: 10;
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
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.model-name { font-size: 15px; font-weight: 700; color: #2d2d2d; }
.model-desc { font-size: 11px; color: #8a8580; }

.header-right { display: flex; align-items: center; gap: 8px; }

.btn-back {
  padding: 7px 16px;
  background: rgba(255,255,255,0.6);
  border: 1px solid rgba(0,0,0,0.08);
  border-radius: 8px;
  color: #5a5550;
  text-decoration: none;
  font-size: 12px;
  font-weight: 600;
  transition: all 0.2s;
}
.btn-back:hover { background: rgba(255,255,255,0.85); color: #F47920; }

/* ═══ MESSAGES ═══ */
.messages-area {
  flex: 1;
  overflow-y: auto;
  scroll-behavior: smooth;
  scrollbar-width: thin;
  scrollbar-color: rgba(0,0,0,0.1) transparent;
  position: relative;
}

/* Welcome */
.welcome {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 100%;
  padding: 40px 24px;
  text-align: center;
}

.welcome-desc {
  font-size: 15px;
  color: #5a5550;
  line-height: 1.7;
  max-width: 420px;
  margin-bottom: 36px;
}

.welcome-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  max-width: 700px;
  width: 100%;
  margin-bottom: 28px;
}

.welcome-card {
  background: rgba(255,255,255,0.6);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(0,0,0,0.06);
  border-radius: 16px;
  padding: 22px 16px;
  cursor: pointer;
  text-align: left;
  transition: all 0.25s ease;
}

.welcome-card:hover {
  background: rgba(255,255,255,0.85);
  transform: translateY(-3px);
  box-shadow: 0 10px 30px rgba(0,0,0,0.06);
}

.wc-text {
  font-size: 13px;
  color: #5a5550;
  line-height: 1.5;
  font-weight: 500;
}

.welcome-card:hover .wc-text { color: #2d2d2d; }

.guest-notice {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: rgba(255,255,255,0.5);
  border: 1px solid rgba(0,0,0,0.06);
  border-radius: 50px;
  font-size: 12px;
  color: #5a5550;
}

.dot-sep { color: #b0aaa5; }

.btn-connect {
  padding: 5px 16px;
  background: #F47920;
  color: white;
  border-radius: 50px;
  text-decoration: none;
  font-size: 11px;
  font-weight: 600;
  margin-left: 4px;
  transition: all 0.2s;
}
.btn-connect:hover { background: #e06510; }

/* ═══ MESSAGES LIST ═══ */
.msg-list {
  padding: 28px 0 14px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.msg-row {
  display: flex;
  align-items: flex-end;
  gap: 12px;
  padding: 8px 32px;
}

.msg-user { flex-direction: row-reverse; }
.msg-bot { flex-direction: row; }

/* Avatars */
.av-bot {
  width: 38px; height: 38px;
  background: rgba(255,255,255,0.7);
  border: 2px solid rgba(255,255,255,0.8);
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.av-bot-inner { font-size: 18px; }

.av-user {
  width: 38px; height: 38px;
  background: #F47920;
  border: 2px solid #e06510;
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 14px; font-weight: 700; color: white;
  flex-shrink: 0;
  box-shadow: 0 3px 10px rgba(244,121,32,0.2);
}

/* Bulles */
.msg-bubble { max-width: 65%; position: relative; }

.bubble-user {
  background: #F47920;
  border-radius: 20px 20px 4px 20px;
  padding: 14px 20px;
  box-shadow: 0 3px 12px rgba(244,121,32,0.15);
}

.bubble-bot {
  background: rgba(255,255,255,0.75);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(0,0,0,0.05);
  border-radius: 20px 20px 20px 4px;
  padding: 14px 20px;
  max-width: 70%;
  box-shadow: 0 2px 10px rgba(0,0,0,0.04);
}

.msg-text {
  font-size: 14px;
  line-height: 1.7;
  word-break: break-word;
}

.bubble-user .msg-text { color: #ffffff; }
.bubble-bot .msg-text { color: #2d2d2d; }

/* Typing */
.typing {
  display: flex;
  gap: 5px;
  padding: 4px 2px;
  align-items: center;
}

.typing span {
  width: 7px; height: 7px;
  background: #c5bfb8;
  border-radius: 50%;
  animation: bounce 1.3s ease-in-out infinite;
}

.typing span:nth-child(2) { animation-delay: 0.15s; }
.typing span:nth-child(3) { animation-delay: 0.3s; }

@keyframes bounce {
  0%, 60%, 100% { transform: translateY(0); background: #c5bfb8; }
  30% { transform: translateY(-8px); background: #F47920; }
}

/* ═══ INPUT ═══ */
.input-area {
  padding: 16px 32px 22px;
  background: rgba(255,255,255,0.35);
  backdrop-filter: blur(12px);
  border-top: 1px solid rgba(0,0,0,0.05);
  flex-shrink: 0;
}

.input-box {
  display: flex;
  align-items: flex-end;
  gap: 12px;
  background: rgba(255,255,255,0.7);
  border: 1.5px solid rgba(0,0,0,0.08);
  border-radius: 50px;
  padding: 8px 8px 8px 24px;
  transition: all 0.3s;
  box-shadow: 0 2px 12px rgba(0,0,0,0.04);
}

.input-box.focused {
  background: rgba(255,255,255,0.9);
  border-color: #F47920;
  box-shadow: 0 0 0 3px rgba(244,121,32,0.1), 0 4px 16px rgba(0,0,0,0.06);
}

.the-input {
  flex: 1;
  background: transparent;
  border: none;
  outline: none;
  color: #2d2d2d;
  font-size: 14px;
  font-family: 'Plus Jakarta Sans', sans-serif;
  line-height: 1.6;
  resize: none;
  min-height: 24px;
  max-height: 120px;
  overflow-y: auto;
  scrollbar-width: none;
  padding: 6px 0;
}

.the-input::placeholder { color: #a09a95; }

.btn-send {
  padding: 10px 24px;
  background: #F47920;
  border: none;
  border-radius: 50px;
  color: white;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  font-family: 'Plus Jakarta Sans', sans-serif;
  transition: all 0.2s;
  flex-shrink: 0;
  white-space: nowrap;
  box-shadow: 0 3px 10px rgba(244,121,32,0.2);
}

.btn-send:hover:not(:disabled) {
  background: #e06510;
  box-shadow: 0 4px 16px rgba(244,121,32,0.35);
  transform: translateY(-1px);
}

.btn-send:disabled {
  background: #c5bfb8;
  color: rgba(255,255,255,0.6);
  cursor: not-allowed;
  box-shadow: none;
}

.loader {
  width: 14px; height: 14px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
  display: inline-block;
}

@keyframes spin { to { transform: rotate(360deg); } }

/* Responsive */
@media (max-width: 768px) {
  .welcome-grid { grid-template-columns: repeat(2, 1fr); }
  .msg-row { padding: 8px 16px; }
  .input-area { padding: 12px 16px 18px; }
  .chat-header { padding: 12px 18px; }
  .msg-bubble, .bubble-bot { max-width: 85%; }
}

@media (max-width: 480px) {
  .welcome-grid { grid-template-columns: 1fr; }
}
</style>