import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/modules'
import router from '@/router'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(null)

  const isLoggedIn = computed(() => !!token.value)
  const isAdmin = computed(() => userInfo.value?.role === 'admin')

  async function login(loginForm) {
    try {
      const res = await authApi.login(loginForm)
      token.value = res.data.access_token
      localStorage.setItem('token', token.value)
      await fetchUserInfo()
      return true
    } catch (error) {
      return false
    }
  }

  async function fetchUserInfo() {
    try {
      const res = await authApi.getCurrentUser()
      userInfo.value = res.data
      return true
    } catch (error) {
      return false
    }
  }

  function logout() {
    token.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
    router.push('/login')
  }

  return {
    token,
    userInfo,
    isLoggedIn,
    isAdmin,
    login,
    fetchUserInfo,
    logout
  }
})
