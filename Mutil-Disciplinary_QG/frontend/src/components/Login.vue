<template>
  <div class="auth-container">
    <div class="auth-box">
      <div class="auth-header">
        <h1>多学科问题生成系统</h1>
        <p class="subtitle">欢迎回来，请登录您的账户</p>
      </div>
      
      <form @submit.prevent="handleSubmit" class="auth-form">
        <div class="form-group">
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
        
        <div class="form-group">
          <label for="password">密码</label>
          <input 
              type="password" 
              id="password" 
              v-model="form.password" 
              placeholder="请输入密码"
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
          {{ loading ? '登录中...' : '登录' }}
        </button>
      </form>
      
      <div class="auth-footer">
        <p class="footer-text">
          还没有账号？<span class="link" @click="goToRegister">立即注册</span>
        </p>
        <p class="footer-text">
          忘记密码？<span class="link" @click="goToReset">找回密码</span>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import axios from 'axios'

const emit = defineEmits(['auth-success', 'go-to-register', 'go-to-reset'])

const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')

const api = axios.create({
  baseURL: 'http://10.102.206.232:8000/api',
  timeout: 30000
})

const form = reactive({
  phone: '',
  password: ''
})

const validatePhone = (phone) => {
  return /^1\d{10}$/.test(phone)
}

const handleSubmit = async () => {
  errorMessage.value = ''
  successMessage.value = ''
  
  if (!validatePhone(form.phone)) {
    errorMessage.value = '请输入有效的11位手机号码'
    return
  }
  
  if (!form.password.trim()) {
    errorMessage.value = '请输入密码'
    return
  }
  
  loading.value = true
  
  try {
    const response = await api.post('/auth/login', {
      phone: form.phone,
      password: form.password
    })
    
    if (response.data.success) {
      const token = response.data.access_token
      const email = response.data.email
      localStorage.setItem('auth_token', token)
      
      successMessage.value = '登录成功！正在跳转...'
      
      setTimeout(() => {
        emit('auth-success', token, form.phone, email)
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
}

const goToRegister = () => {
  emit('go-to-register')
}

const goToReset = () => {
  emit('go-to-reset')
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
  animation: slideDown 0.5s ease-out;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-50px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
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

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
  margin-bottom: 20px;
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

.auth-footer {
  text-align: center;
  border-top: 1px solid #e0e0e0;
  padding-top: 20px;
}

.footer-text {
  color: #666;
  font-size: 14px;
  margin: 8px 0;
}

.link {
  color: #2196F3;
  cursor: pointer;
  font-weight: 600;
  transition: color 0.3s;
}

.link:hover {
  color: #1976D2;
  text-decoration: underline;
}
</style>