import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'login',
      component: LoginView
    },
    {
      path: '/accueil',
      name: 'accueil',
      component: () => import('../views/HomeView.vue')
    },
    {
  path: '/compte',
  name: 'dashboard-citoyen',
  component: () => import('../views/DashboardCitoyen.vue'),
  meta: { requiresAuth: true, role: 'citoyen' }
},
{
  path: '/dashboard/parlementaire',
  name: 'dashboard-parlementaire',
  component: () => import('../views/DashboardParlementaire.vue'),
  meta: { requiresAuth: true, role: 'parlementaire' }
},
    {
      path: '/lois/:id',
      name: 'detail-loi',
      component: () => import('../views/DetailLoi.vue')
    },

  {
  path: '/chatbot',
  name: 'chatbot',
  component: () => import('../views/ChatbotView.vue')
},

{
  path: '/assistant-vocal',
  name: 'assistant-vocal',
  component: () => import('../views/AssistantVocal.vue')
},
    
  ]
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('access_token')
  const role = localStorage.getItem('user_role')

  // 1. Si la route demande une connexion et qu'il n'y a pas de token
  if (to.meta.requiresAuth && !token) {
    return next({ name: 'login' })
  }

  // 2. Si l'utilisateur est déjà connecté et veut revenir sur login
  if (to.name === 'login' && token) {
    if (role === 'parlementaire') {
      return next({ name: 'dashboard-parlementaire' })
    }
    if (role === 'citoyen') {
      return next({ name: 'dashboard-citoyen' })
    }
    return next({ name: 'accueil' })
  }

  // 3. Si la route exige un rôle précis
  if (to.meta.role && role && to.meta.role !== role) {
    if (role === 'parlementaire') {
      return next({ name: 'dashboard-parlementaire' })
    }
    if (role === 'citoyen') {
      return next({ name: 'dashboard-citoyen' })
    }
    return next({ name: 'accueil' })
  }

  // 4. Sinon on laisse passer
  return next()
})
export default router