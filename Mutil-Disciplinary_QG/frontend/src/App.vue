<template>
  <div id="app">
    <div class="app-content">
      <transition name="fade" mode="out-in">
        <div v-if="!isLoggedIn" class="auth-wrapper">
          <Login 
            v-if="currentAuthPage === 'login'" 
            @auth-success="handleAuthSuccess"
            @go-to-register="currentAuthPage = 'register'"
            @go-to-reset="currentAuthPage = 'reset'"
          />
          <Register 
            v-else-if="currentAuthPage === 'register'"
            @go-to-login="currentAuthPage = 'login'"
          />
          <ResetPassword 
            v-else-if="currentAuthPage === 'reset'"
            @go-to-login="currentAuthPage = 'login'"
          />
        </div>
        <div v-else class="main-content no-background">
          <QuestionGenerator />
        </div>
      </transition>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import QuestionGenerator from './components/QuestionGenerator.vue'
import Login from './components/Login.vue'
import Register from './components/Register.vue'
import ResetPassword from './components/ResetPassword.vue'
import axios from 'axios'

const isLoggedIn = ref(false)
const userInfo = ref({ phone: '' })
const currentAuthPage = ref('login')

// 监听登录状态变化，控制body的背景
watch(isLoggedIn, (newValue) => {
  if (newValue) {
    document.body.classList.add('no-background')
  } else {
    document.body.classList.remove('no-background')
  }
})

// 初始化时设置
onMounted(() => {
  checkAuth()
  if (isLoggedIn.value) {
    document.body.classList.add('no-background')
  }
})

const checkAuth = () => {
  const token = localStorage.getItem('auth_token')
  if (token) {
    isLoggedIn.value = true
    axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
    
    const userData = localStorage.getItem('user_info')
    if (userData) {
      userInfo.value = JSON.parse(userData)
    }
  }
}

const handleAuthSuccess = (token, phone, email) => {
  isLoggedIn.value = true
  userInfo.value = { phone, email }
  localStorage.setItem('user_info', JSON.stringify({ phone, email }))
  axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
}

const handleLogout = () => {
  localStorage.removeItem('auth_token')
  localStorage.removeItem('user_info')
  delete axios.defaults.headers.common['Authorization']
  isLoggedIn.value = false
  userInfo.value = { phone: '' }
  currentAuthPage.value = 'login'
}

onMounted(() => {
  checkAuth()
})
</script>

<style scoped>
.auth-wrapper {
  width: 100%;
  height: 100%;
}

.app-content {
  width: 100%;
  height: 100%;
}

.main-content {
  width: 100%;
  height: 100vh;
  margin: 0;
  padding: 0;
  box-sizing: border-box;
  overflow: hidden;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
