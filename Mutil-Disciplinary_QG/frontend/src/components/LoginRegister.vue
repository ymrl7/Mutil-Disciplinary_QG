<template>
  <div class="auth-container">
    <div class="auth-box">
      <div class="auth-header">
        <h1>多学科问题生成系统</h1>
        <p class="subtitle">欢迎使用，请先登录或注册</p>
      </div>
      
      <div class="auth-tabs">
        <button 
          :class="['tab-btn', { active: currentTab === 'login' }]"
          @click="switchToLogin"
        >
          登录
        </button>
        <button 
          :class="['tab-btn', { active: currentTab === 'register' }]"
          @click="switchToRegister"
        >
          注册
        </button>
        <button 
          :class="['tab-btn', { active: currentTab === 'reset' }]"
          @click="switchToReset"
        >
          找回密码
        </button>
      </div>
      
      <form @submit.prevent="handleSubmit" class="auth-form">
        <div class="form-group" v-if="currentTab === 'register' || currentTab === 'login'">
          <label for="phone">手机号码</label>
          <input 
            type="tel" 
            id="phone" 
            v-model="form.phone" 
            placeholder="请输入11位手机号码"
            maxlength="11"
            required
          >
        </div>
        
        <div class="form-group" v-if="currentTab === 'register'">
          <label for="email">邮箱地址</label>
          <input 
            type="email" 
            id="email" 
            v-model="form.email" 
            placeholder="请输入邮箱地址"
            required
          >
        </div>
        
        <div class="form-group" v-if="currentTab === 'reset'">
          <label for="email">邮箱地址</label>
          <input 
            type="email" 
            id="email" 
            v-model="form.email" 
            placeholder="请输入注册时的邮箱地址"
            required
          >
        </div>
        
        <div class="form-group" v-if="currentTab === 'register' || currentTab === 'reset'">
          <label for="verificationCode">验证码</label>
          <div class="code-input-group">
            <input 
              type="text" 
              id="verificationCode" 
              v-model="form.verificationCode" 
              placeholder="请输入验证码"
              maxlength="6"
              required
            >
            <button 
              type="button" 
              class="send-code-btn" 
              @click="sendCode"
              :disabled="codeSending || countdown > 0"
            >
              {{ codeSending ? '发送中...' : (countdown > 0 ? `${countdown}秒后重发` : '发送验证码') }}
            </button>
          </div>
        </div>
        
        <div class="form-group">
          <label for="password">密码</label>
          <input 
            type="password" 
            id="password" 
            v-model="form.password" 
            placeholder="请输入密码（至少6位）"
            required
            v-if="currentTab !== 'reset'"
          >
          <input 
            type="password" 
            id="newPassword" 
            v-model="form.newPassword" 
            placeholder="请输入新密码（至少6位）"
            required
            v-if="currentTab === 'reset'"
          >
        </div>
        
        <div class="form-group" v-if="currentTab === 'register' || currentTab === 'reset'">
          <label for="confirmPassword">确认密码</label>
          <input 
            type="password" 
            id="confirmPassword" 
            v-model="form.confirmPassword" 
            placeholder="请再次输入密码"
            required
          >
        </div>
        
        <div class="error-message" v-if="errorMessage">
          {{ errorMessage }}
        </div>
        
        <div class="success-message" v-if="successMessage">
          {{ successMessage }}
        </div>
        
        <button type="submit" class="submit-btn" :disabled="loading">
          {{ loading ? '处理中...' : (currentTab === 'login' ? '登录' : (currentTab === 'register' ? '注册' : '重置密码')) }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import axios from 'axios'

const emit = defineEmits(['auth-success'])

const currentTab = ref('login')
const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

const api = axios.create({
  baseURL: 'http://10.102.206.232:8000/api',
  timeout: 30000
})

const form = reactive({
  phone: '',
  email: '',
  password: '',
  newPassword: '',
  confirmPassword: '',
  verificationCode: ''
})

const codeSending = ref(false)
const countdown = ref(0)
let countdownTimer = null

const validatePhone = (phone) => {
  return /^1\d{10}$/.test(phone)
}

const validateEmail = (email) => {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)
}

const sendCode = async () => {
  if (!validateEmail(form.email)) {
    errorMessage.value = '请输入有效的邮箱地址'
    return
  }
  
  const codeType = currentTab.value === 'register' ? '注册' : '找回密码'
  
  codeSending.value = true
  errorMessage.value = ''
  
  try {
    const response = await api.post('/auth/send-code', {
      email: form.email,
      type: codeType
    })
    
    if (response.data.success) {
      successMessage.value = response.data.message || '验证码已发送'
      countdown.value = 60
      countdownTimer = setInterval(() => {
        countdown.value--
        if (countdown.value <= 0) {
          clearInterval(countdownTimer)
          countdownTimer = null
        }
      }, 1000)
    } else {
      errorMessage.value = response.data.error || '发送验证码失败'
    }
  } catch (err) {
    console.error('发送验证码错误:', err)
    errorMessage.value = '网络错误，请检查后端服务是否启动'
  } finally {
    codeSending.value = false
  }
}

const switchToLogin = () => {
  currentTab.value = 'login'
  form.confirmPassword = ''
  form.email = ''
  form.verificationCode = ''
  form.newPassword = ''
  errorMessage.value = ''
  successMessage.value = ''
  if (countdownTimer) {
    clearInterval(countdownTimer)
    countdownTimer = null
    countdown.value = 0
  }
}

const switchToRegister = () => {
  currentTab.value = 'register'
  errorMessage.value = ''
  successMessage.value = ''
}

const switchToReset = () => {
  currentTab.value = 'reset'
  form.phone = ''
  form.password = ''
  form.newPassword = ''
  form.confirmPassword = ''
  form.verificationCode = ''
  errorMessage.value = ''
  successMessage.value = ''
  if (countdownTimer) {
    clearInterval(countdownTimer)
    countdownTimer = null
    countdown.value = 0
  }
}

const handleSubmit = async () => {
  errorMessage.value = ''
  successMessage.value = ''
  
  console.log('提交表单，当前模式:', currentTab.value)
  
  if (currentTab.value === 'login') {
    console.log('手机号:', form.phone)
    
    if (!validatePhone(form.phone)) {
      errorMessage.value = '请输入有效的11位手机号码'
      return
    }
    
    if (form.password.length < 6) {
      errorMessage.value = '密码长度至少6位'
      return
    }
    
    loading.value = true
    
    try {
      const response = await api.post('/auth/login', {
        phone: form.phone,
        password: form.password
      })
      
      console.log('响应:', response.data)
      
      if (response.data.success) {
        const token = response.data.access_token
        localStorage.setItem('auth_token', token)
        
        successMessage.value = '登录成功！正在跳转...'
        
        setTimeout(() => {
          emit('auth-success', token, form.phone)
        }, 1000)
      } else {
        errorMessage.value = response.data.error || '登录失败'
      }
    } catch (err) {
      console.error('登录错误:', err)
      if (err.response?.data?.detail) {
        errorMessage.value = err.response.data.detail
      } else {
        errorMessage.value = '网络错误，请检查后端服务是否启动'
      }
    } finally {
      loading.value = false
    }
  } else if (currentTab.value === 'register') {
    console.log('手机号:', form.phone)
    console.log('邮箱:', form.email)
    
    if (!validatePhone(form.phone)) {
      errorMessage.value = '请输入有效的11位手机号码'
      return
    }
    
    if (!validateEmail(form.email)) {
      errorMessage.value = '请输入有效的邮箱地址'
      return
    }
    
    if (!form.verificationCode) {
      errorMessage.value = '请输入验证码'
      return
    }
    
    if (form.password.length < 6) {
      errorMessage.value = '密码长度至少6位'
      return
    }
    
    if (form.password !== form.confirmPassword) {
      errorMessage.value = '两次输入的密码不一致'
      return
    }
    
    loading.value = true
    
    try {
      const response = await api.post('/auth/register', {
        phone: form.phone,
        email: form.email,
        password: form.password,
        confirm_password: form.confirmPassword,
        verification_code: form.verificationCode
      })
      
      console.log('响应:', response.data)
      
      if (response.data.success) {
        const token = response.data.access_token
        localStorage.setItem('auth_token', token)
        
        successMessage.value = '注册成功！正在跳转...'
        
        setTimeout(() => {
          emit('auth-success', token, form.phone)
        }, 1000)
      } else {
        errorMessage.value = response.data.error || '注册失败'
      }
    } catch (err) {
      console.error('注册错误:', err)
      if (err.response?.data?.detail) {
        errorMessage.value = err.response.data.detail
      } else {
        errorMessage.value = '网络错误，请检查后端服务是否启动'
      }
    } finally {
      loading.value = false
    }
  } else if (currentTab.value === 'reset') {
    console.log('邮箱:', form.email)
    
    if (!validateEmail(form.email)) {
      errorMessage.value = '请输入有效的邮箱地址'
      return
    }
    
    if (!form.verificationCode) {
      errorMessage.value = '请输入验证码'
      return
    }
    
    if (form.newPassword.length < 6) {
      errorMessage.value = '密码长度至少6位'
      return
    }
    
    if (form.newPassword !== form.confirmPassword) {
      errorMessage.value = '两次输入的密码不一致'
      return
    }
    
    loading.value = true
    
    try {
      const response = await api.post('/auth/reset-password', {
        email: form.email,
        new_password: form.newPassword,
        confirm_password: form.confirmPassword,
        verification_code: form.verificationCode
      })
      
      console.log('响应:', response.data)
      
      if (response.data.success) {
        successMessage.value = '密码重置成功！请使用新密码登录'
        
        setTimeout(() => {
          switchToLogin()
        }, 2000)
      } else {
        errorMessage.value = response.data.error || '密码重置失败'
      }
    } catch (err) {
      console.error('重置密码错误:', err)
      if (err.response?.data?.detail) {
        errorMessage.value = err.response.data.detail
      } else {
        errorMessage.value = '网络错误，请检查后端服务是否启动'
      }
    } finally {
      loading.value = false
    }
  }
}
</script>

<style scoped>
.auth-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  padding: 20px;
}

.auth-box {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 20px;
  padding: 40px;
  width: 100%;
  max-width: 450px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.auth-header {
  text-align: center;
  margin-bottom: 30px;
}

.auth-header h1 {
  color: #2196F3;
  font-size: 28px;
  margin: 0 0 10px 0;
}

.subtitle {
  color: #666;
  font-size: 14px;
  margin: 0;
}

.auth-tabs {
  display: flex;
  margin-bottom: 30px;
  border-bottom: 2px solid #e0e0e0;
}

.tab-btn {
  flex: 1;
  padding: 12px;
  border: none;
  background: none;
  font-size: 16px;
  cursor: pointer;
  color: #666;
  transition: all 0.3s;
  position: relative;
}

.tab-btn.active {
  color: #2196F3;
  font-weight: 600;
}

.tab-btn.active::after {
  content: '';
  position: absolute;
  bottom: -2px;
  left: 0;
  right: 0;
  height: 2px;
  background: #2196F3;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-group label {
  font-size: 14px;
  color: #333;
  font-weight: 500;
}

.form-group input {
  padding: 12px 16px;
  border: 2px solid #e0e0e0;
  border-radius: 10px;
  font-size: 16px;
  transition: border-color 0.3s;
}

.form-group input:focus {
  outline: none;
  border-color: #2196F3;
}

.error-message {
  color: #f44336;
  font-size: 14px;
  text-align: center;
  padding: 10px;
  background: rgba(244, 67, 54, 0.1);
  border-radius: 8px;
}

.success-message {
  color: #4CAF50;
  font-size: 14px;
  text-align: center;
  padding: 10px;
  background: rgba(76, 175, 80, 0.1);
  border-radius: 8px;
}

.submit-btn {
  padding: 14px;
  background: linear-gradient(135deg, #2196F3, #1976D2);
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(33, 150, 243, 0.4);
}

.submit-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.code-input-group {
  display: flex;
  gap: 10px;
}

.code-input-group input {
  flex: 1;
}

.send-code-btn {
  padding: 0 20px;
  background: linear-gradient(135deg, #4CAF50, #45a049);
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  white-space: nowrap;
}

.send-code-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.4);
}

.send-code-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
  background: #9e9e9e;
}
</style>
