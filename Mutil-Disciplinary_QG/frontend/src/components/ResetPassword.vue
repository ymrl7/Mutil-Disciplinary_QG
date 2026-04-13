<template>
  <div class="auth-container">
    <div class="auth-box">
      <div class="auth-header">
        <h1>多学科问题生成系统</h1>
        <p class="subtitle" v-if="step === 1">找回密码，验证您的邮箱</p>
        <p class="subtitle" v-else>找回密码，设置新密码</p>
      </div>
      
      <form @submit.prevent="handleSubmit" class="auth-form">
        <div class="form-group">
          <label for="email">邮箱地址</label>
          <input 
            type="email" 
            id="email" 
            v-model="form.email" 
            placeholder="请输入注册时的邮箱地址"
            required
            :disabled="step === 2"
          >
        </div>
        
        <div class="form-group" v-if="step === 1">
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
        
        <div class="form-group" v-if="step === 2">
          <label for="newPassword">新密码</label>
          <input 
            type="password" 
            id="newPassword" 
            v-model="form.newPassword" 
            placeholder="请输入新密码（至少6位）"
            required
          >
        </div>
        
        <div class="form-group" v-if="step === 2">
          <label for="confirmPassword">确认密码</label>
          <input 
            type="password" 
            id="confirmPassword" 
            v-model="form.confirmPassword" 
            placeholder="请再次输入新密码"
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
          {{ loading ? (step === 1 ? '验证中...' : '重置中...') : (step === 1 ? '下一步' : '重置密码') }}
        </button>
      </form>
      
      <div class="auth-footer">
        <p class="footer-text">
          已有账号？<span class="link" @click="goToLogin">立即登录</span>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import axios from 'axios'

const emit = defineEmits(['go-to-login'])

const loading = ref(false)
const errorMessage = ref('')
const successMessage = ref('')
const step = ref(1)

const api = axios.create({
  baseURL: 'http://10.102.206.232:8000/api',
  timeout: 30000
})

const form = reactive({
  email: '',
  newPassword: '',
  confirmPassword: '',
  verificationCode: ''
})

const codeSending = ref(false)
const countdown = ref(0)
let countdownTimer = null

const validateEmail = (email) => {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)
}

const sendCode = async () => {
  if (!validateEmail(form.email)) {
    errorMessage.value = '请输入有效的邮箱地址'
    return
  }
  
  codeSending.value = true
  errorMessage.value = ''
  
  try {
    const response = await api.post('/auth/send-code', {
      email: form.email,
      type: '找回密码'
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

const handleSubmit = async () => {
  errorMessage.value = ''
  successMessage.value = ''
  
  if (step.value === 1) {
    if (!validateEmail(form.email)) {
      errorMessage.value = '请输入有效的邮箱地址'
      return
    }
    
    if (!form.verificationCode) {
      errorMessage.value = '请输入验证码'
      return
    }
    
    loading.value = true
    
    try {
      const response = await api.post('/auth/verify-code', {
        email: form.email,
        verification_code: form.verificationCode,
        type: '找回密码'
      })
      
      if (response.data.success) {
        successMessage.value = '验证码验证成功！'
        step.value = 2
      } else {
        errorMessage.value = response.data.error || '验证码验证失败'
      }
    } catch (err) {
      console.error('验证码验证错误:', err)
      if (err.response?.data?.detail) {
        errorMessage.value = err.response.data.detail
      } else {
        errorMessage.value = '网络错误，请检查后端服务是否启动'
      }
    } finally {
      loading.value = false
    }
  } else {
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
      
      if (response.data.success) {
        successMessage.value = '密码重置成功！请使用新密码登录'
        
        setTimeout(() => {
          emit('go-to-login')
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

const goToLogin = () => {
  emit('go-to-login')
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