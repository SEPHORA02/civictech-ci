import { defineStore } from 'pinia'
import api from '../services/api'

function safeParseUser() {
  try {
    return JSON.parse(localStorage.getItem('user') || 'null')
  } catch {
    return null
  }
}

function normalizeRole(role) {
  if (!role) return 'citoyen'

  const r = String(role).toLowerCase().trim()

  if (r === 'parlementaire') return 'parlementaire'
  if (r === 'admin' || r === 'administrateur') return 'admin'
  if (r === 'citoyen' || r === 'citoyen_engage' || r === 'citoyen engagé') {
    return 'citoyen'
  }

  return r
}

function clearAuthStorage() {
  localStorage.removeItem('access_token')
  localStorage.removeItem('refresh_token')
  localStorage.removeItem('user_role')
  localStorage.removeItem('username')
  localStorage.removeItem('user')
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: safeParseUser(),
    token: localStorage.getItem('access_token') || null,
    role: normalizeRole(localStorage.getItem('user_role') || null),
    username: localStorage.getItem('username') || null,
  }),

  getters: {
    isAuthenticated: (state) => !!state.token,
    isCitoyen: (state) => state.role === 'citoyen',
    isParlementaire: (state) => state.role === 'parlementaire',
    isAdmin: (state) => state.role === 'admin',
    displayName: (state) => {
      if (!state.user) return state.username || 'Utilisateur'

      const fullName = [state.user.first_name, state.user.last_name]
        .filter(Boolean)
        .join(' ')
        .trim()

      return fullName || state.user.username || state.username || 'Utilisateur'
    }
  },

  actions: {
    async connexion(username, password) {
      try {
        // Reset complet avant chaque connexion
        this.user = null
        this.token = null
        this.role = null
        this.username = null
        clearAuthStorage()

        // 1. Login JWT
        const response = await api.post('/token/', { username, password })

        const accessToken = response.data.access
        const refreshToken = response.data.refresh

        this.token = accessToken
        this.username = username

        localStorage.setItem('access_token', accessToken)
        localStorage.setItem('refresh_token', refreshToken)
        localStorage.setItem('username', username)

        // 2. Charger le vrai profil connecté
        const profilRes = await api.get('/moi/profil/')
        const profil = profilRes.data || {}

        const role = normalizeRole(
          profil.role || profil.type_utilisateur || profil.user_type
        )

        this.user = profil
        this.username = profil.username || username
        this.role = role

        localStorage.setItem('user', JSON.stringify(profil))
        localStorage.setItem('username', this.username)
        localStorage.setItem('user_role', role)

        return {
          success: true,
          role: role
        }
      } catch (error) {
        this.user = null
        this.token = null
        this.role = null
        this.username = null
        clearAuthStorage()

        return {
          success: false,
          message:
            error.response?.data?.detail ||
            error.response?.data?.message ||
            error.response?.data?.error ||
            'Identifiants incorrects'
        }
      }
    },

    async inscription(username, email, password, role, code_parlementaire = '') {
      try {
        const response = await api.post('/inscription/', {
          username,
          email,
          password,
          role,
          code_parlementaire
        })
        return { success: true, data: response.data }
      } catch (error) {
        return {
          success: false,
          message:
            error.response?.data?.error ||
            error.response?.data?.detail ||
            'Erreur lors de l’inscription'
        }
      }
    },

    async chargerUtilisateurConnecte() {
      try {
        if (!this.token) return null

        const profilRes = await api.get('/moi/profil/')
        const profil = profilRes.data || {}

        const role = normalizeRole(
          profil.role || profil.type_utilisateur || profil.user_type
        )

        this.user = profil
        this.username = profil.username || this.username
        this.role = role

        localStorage.setItem('user', JSON.stringify(profil))
        localStorage.setItem('username', this.username || '')
        localStorage.setItem('user_role', role)

        return profil
      } catch (error) {
        this.deconnexion()
        throw error
      }
    },

    async initialiserAuth() {
      this.token = localStorage.getItem('access_token') || null
      this.username = localStorage.getItem('username') || null
      this.role = normalizeRole(localStorage.getItem('user_role') || null)
      this.user = safeParseUser()

      if (this.token && (!this.user || !this.role)) {
        try {
          await this.chargerUtilisateurConnecte()
        } catch {
          this.deconnexion()
        }
      }
    },

    deconnexion() {
      this.user = null
      this.token = null
      this.role = null
      this.username = null
      clearAuthStorage()
    }
  }
})