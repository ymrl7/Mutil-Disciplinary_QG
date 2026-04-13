<template>
  <div class="auth-container">
    <div class="auth-box">
      <div class="auth-header">
        <h1>多学科问题生成系统</h1>
        <p class="subtitle">创建新账户，开始使用</p>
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
            @input="validateField('phone')"
          >
          <p v-if="errors.phone" class="field-error">{{ errors.phone }}</p>
        </div>
        
        <div class="form-group">
          <label for="email">邮箱地址</label>
          <input 
            type="email" 
            id="email" 
            v-model="form.email" 
            placeholder="请输入邮箱地址"
            required
            @input="validateField('email')"
          >
          <p v-if="errors.email" class="field-error">{{ errors.email }}</p>
        </div>
        
        <div class="form-group">
          <label for="verificationCode">验证码</label>
          <div class="code-input-group">
            <input 
              type="text" 
              id="verificationCode" 
              v-model="form.verificationCode" 
              placeholder="请输入验证码"
              maxlength="6"
              required
              @input="validateField('verificationCode')"
            >
            <button 
              type="button" 
              class="send-code-btn" 
              @click="sendCode"
              :disabled="codeSending || countdown > 0 || errors.email !== '' || !form.email.trim()"
            >
              {{ codeSending ? '发送中...' : (countdown > 0 ? `${countdown}秒后重发` : '发送验证码') }}
            </button>
          </div>
          <p v-if="errors.verificationCode" class="field-error">{{ errors.verificationCode }}</p>
        </div>
        
        <div class="form-group">
          <label for="password">密码</label>
          <input 
            type="password" 
            id="password" 
            v-model="form.password" 
            placeholder="请输入密码（至少8位，包含字母和数字）"
            required
            @input="validateField('password')"
          >
          <p v-if="errors.password" class="field-error">{{ errors.password }}</p>
        </div>
        
        <div class="form-group">
          <label for="confirmPassword">确认密码</label>
          <input 
            type="password" 
            id="confirmPassword" 
            v-model="form.confirmPassword" 
            placeholder="请再次输入密码"
            required
            @input="validateField('confirmPassword')"
          >
          <p v-if="errors.confirmPassword" class="field-error">{{ errors.confirmPassword }}</p>
        </div>
        
        <div class="error-message" v-if="errorMessage">
          {{ errorMessage }}
        </div>
        
        <div class="success-message" v-if="successMessage">
          {{ successMessage }}
        </div>
        
        <button type="submit" class="submit-btn" :disabled="loading || !isFormValid">
          {{ loading ? '注册中...' : '注册' }}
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
import { ref, reactive, computed } from 'vue'
import axios from 'axios'

const emit = defineEmits(['go-to-login'])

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
  confirmPassword: '',
  verificationCode: ''
})

const errors = reactive({
  phone: '',
  email: '',
  password: '',
  confirmPassword: '',
  verificationCode: ''
})

const codeSending = ref(false)
const countdown = ref(0)
let countdownTimer = null

const validatePhone = (phone) => {
  const trimmedPhone = phone.trim()
  if (!trimmedPhone) {
    return '请输入手机号码'
  }
  if (!/^1\d{10}$/.test(trimmedPhone)) {
    return '请输入有效的11位手机号码'
  }
  return ''
}

const validateEmail = (email) => {
  const trimmedEmail = email.trim()
  if (!trimmedEmail) {
    return '请输入邮箱地址'
  }
  if (!/^[_a-z0-9-]+(\.[_a-z0-9-]+)*@[a-z0-9-]+(\.[a-z0-9-]+)*(\.[a-z]{2,})$/i.test(trimmedEmail)) {
    return '请输入有效的邮箱地址'
  }
  return ''
}

const validatePassword = (password) => {
  if (!password) {
    return '请输入密码'
  }
  if (password.length < 8) {
    return '密码长度至少8位'
  }
  if (!/[a-zA-Z]/.test(password)) {
    return '密码必须包含字母'
  }
  if (!/[0-9]/.test(password)) {
    return '密码必须包含数字'
  }
  return ''
}

const validateConfirmPassword = (confirmPassword, password) => {
  if (!confirmPassword) {
    return '请确认密码'
  }
  if (confirmPassword !== password) {
    return '两次输入的密码不一致'
  }
  return ''
}

const validateVerificationCode = (code) => {
  const trimmedCode = code.trim()
  if (!trimmedCode) {
    return '请输入验证码'
  }
  if (!/^\d{6}$/.test(trimmedCode)) {
    return '验证码必须是6位数字'
  }
  return ''
}

const validateField = (field) => {
  switch (field) {
    case 'phone':
      errors.phone = validatePhone(form.phone)
      break
    case 'email':
      errors.email = validateEmail(form.email)
      break
    case 'password':
      errors.password = validatePassword(form.password)
      errors.confirmPassword = validateConfirmPassword(form.confirmPassword, form.password)
      break
    case 'confirmPassword':
      errors.confirmPassword = validateConfirmPassword(form.confirmPassword, form.password)
      break
    case 'verificationCode':
      errors.verificationCode = validateVerificationCode(form.verificationCode)
      break
  }
}

const isFormValid = computed(() => {
  return Object.values(errors).every(error => error === '') && 
         Object.values(form).every(value => value.trim() !== '')
})

const sendCode = async () => {
  const emailError = validateEmail(form.email)
  
  if (emailError) {
    errorMessage.value = emailError
    return
  }
  
  codeSending.value = true
  errorMessage.value = ''
  
  try {
    const response = await api.post('/auth/send-code', {
      email: form.email.trim(),
      type: '注册'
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
  // 验证所有字段
  Object.keys(form).forEach(field => validateField(field))
  
  if (!isFormValid.value) {
    errorMessage.value = '请检查表单填写是否正确'
    return
  }
  
  loading.value = true
  errorMessage.value = ''
  successMessage.value = ''
  
  try {
    const response = await api.post('/auth/register', {
      phone: form.phone.trim(),
      email: form.email.trim(),
      password: form.password,
      confirm_password: form.confirmPassword,
      verification_code: form.verificationCode.trim()
    })
    
    if (response.data.success) {
      successMessage.value = '注册成功！请使用您的账号登录'
      
      setTimeout(() => {
        emit('go-to-login')
      }, 2000)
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

.form-group input:focus:invalid {
  border-color: #f44336;
}

.field-error {
  color: #f44336;
  font-size: 12px;
  margin: 0;
  padding: 0;
  line-height: 1.4;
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