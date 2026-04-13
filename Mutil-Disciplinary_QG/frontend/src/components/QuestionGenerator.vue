<template>
  <div class="question-generator">
    <div class="header">
      <div class="header-left">
        <span class="robot-icon">🤖</span>
        <h1>多学科问题生成系统</h1>
      </div>
      <div class="user-section">
        <div class="avatar-container" @mouseenter="showUserInfo = true" @mouseleave="showUserInfo = false">
          <div class="avatar">
            <span class="avatar-icon">👤</span>
          </div>
          <div class="user-info-popup" v-if="showUserInfo">
            <div class="user-info-item">
              <span class="label">账号：</span>
              <span class="value">{{ userInfo.phone }}</span>
            </div>
            <div class="user-info-item">
              <span class="label">邮箱：</span>
              <span class="value">{{ userInfo.email }}</span>
            </div>
            <div class="user-info-item api-key-status">
              <span class="label">API Key：</span>
              <span class="value" :class="{ 'has-api-key': hasApiKey, 'no-api-key': !hasApiKey }">
                {{ hasApiKey ? '已设置' : '未设置' }}
              </span>
            </div>
            <button class="modify-api-key-btn" @click="openModifyApiKeyModal">修改API Key</button>
            <button class="logout-btn" @click="handleLogout">退出登录</button>
          </div>
        </div>
      </div>
    </div>
    
    <div class="tabs">
      <div 
        class="tab" 
        :class="{ active: activeTab === 'generate' }"
        @click="activeTab = 'generate'"
      >
        <span class="tab-icon">📝</span>
        生成问题
      </div>
      <div 
        class="tab" 
        :class="{ active: activeTab === 'edit' }"
        @click="activeTab = 'edit'"
      >
        <span class="tab-icon">✏️</span>
        修改问题
      </div>
      <div 
        class="tab" 
        :class="{ active: activeTab === 'history' }"
        @click="activeTab = 'history'"
      >
        <span class="tab-icon">📚</span>
        历史记录
      </div>
    </div>
    
    <div class="main-layout" v-if="activeTab === 'generate'">
      <div class="left-panel">
        <div class="form-section">
          <div class="form-row">
            <div class="form-group">
              <label>选择学科</label>
              <select v-model="selectedSubject" :disabled="loading">
                <option value="">请选择学科</option>
                <option v-for="subject in subjects" :key="subject.value" :value="subject.value">
                  {{ subject.name }}
                </option>
              </select>
            </div>

            <div class="form-group">
              <label>选择难度</label>
              <select v-model="selectedDifficulty" :disabled="loading">
                <option v-for="difficulty in difficulties" :key="difficulty.value" :value="difficulty.value">
                  {{ difficulty.name }}
                </option>
              </select>
            </div>

            <div class="form-group">
              <label>选择题型</label>
              <select v-model="selectedQuestionType" :disabled="loading">
                <option v-for="type in questionTypes" :key="type.value" :value="type.value">
                  {{ type.name }}
                </option>
              </select>
            </div>

            <div class="form-group">
              <label>题目数量</label>
              <input 
                type="number" 
                v-model.number="questionCount" 
                :min="1" 
                :max="3"
                :disabled="loading"
                class="count-input"
              />
            </div>
          </div>

          <div class="form-group">
            <label>知识点</label>
            <input 
              type="text" 
              v-model="knowledgePoint" 
              placeholder="例如：函数、方程、历史事件等"
              :disabled="loading"
              class="knowledge-input"
              required
            />
          </div>

          <div class="form-group">
            <label>额外描述</label>
            <textarea 
              v-model="additionalDescription" 
              placeholder="例如：包含商场购物、银行存款等实际应用场景，或给出示例。"
              :disabled="loading"
              class="description-input"
              rows="3"
            ></textarea>
          </div>

          <button 
            class="generate-btn-form" 
            @click="generateQuestion" 
            :disabled="loading || !selectedSubject || !knowledgePoint"
          >
            {{ loading ? '生成中...' : '立刻生成' }}
          </button>
        </div>
      </div>

      <div class="right-panel">
        <div v-if="error" class="error-message">
          {{ error }}
        </div>

        <div v-if="questionData" class="result-section">
          <div class="result-header">
            <h2>生成结果</h2>
            <div class="result-header-right">
              <button v-if="fromHistory" class="back-btn" @click="backToHistory">
                ← 返回历史记录
              </button>
              <div class="download-buttons">
                <button class="download-btn txt-btn" @click="editCurrentQuestion">
                  ✏️ 修改问题
                </button>
                <button class="download-btn txt-btn" @click="downloadQuestion">
                  📄 下载Word
                </button>
              </div>
            </div>
          </div>
          
          <div v-if="Array.isArray(questionData) && questionData.length > 1" class="question-nav">
            <button 
              class="nav-btn prev-btn" 
              @click="prevQuestion"
              :disabled="currentQuestionIndex === 0"
            >
              ← 上一题
            </button>
            <span class="question-indicator">
              {{ currentQuestionIndex + 1 }} / {{ questionData.length }}
            </span>
            <button 
              class="nav-btn next-btn" 
              @click="nextQuestion"
              :disabled="currentQuestionIndex === questionData.length - 1"
            >
              下一题 →
            </button>
          </div>
          
          <div class="question-content">
            <div v-if="displayQuestion.knowledge_point" class="result-knowledge">知识点：{{ displayQuestion.knowledge_point }}</div>
            <div class="question-text" v-html="renderLatex(displayQuestion.question)"></div>
            <div v-if="displayQuestion.options && displayQuestion.options.length > 0" class="options">
              <div v-for="(option, index) in displayQuestion.options" :key="index" class="option" v-html="String.fromCharCode(65 + index) + '. ' + renderLatex(cleanOption(option, index))"></div>
            </div>
            <div class="toggle-buttons">
              <button class="toggle-btn answer-btn" @click="toggleAnswer">
                <span v-if="!showAnswer">📖 显示答案</span>
                <span v-else>🙈 隐藏答案</span>
              </button>
              <button class="toggle-btn explanation-btn" @click="toggleExplanation">
                <span v-if="!showExplanation">💡 显示解析</span>
                <span v-else>🙈 隐藏解析</span>
              </button>
            </div>
            <div v-if="showAnswer" class="answer-section">
              <h3>答案</h3>
              <p v-html="renderLatex(displayQuestion.answer)"></p>
            </div>
            <div v-if="showExplanation" class="explanation-section">
              <h3>解析</h3>
              <p v-html="renderLatex(displayQuestion.explanation)"></p>
            </div>
          </div>
        </div>

        <div v-else-if="!showHistory" class="placeholder-section">
          <div class="placeholder-content">
            <div class="placeholder-icon">📝</div>
            <h3>等待生成问题</h3>
            <p>在左侧选择学科和知识点，点击"生成问题"按钮</p>
          </div>
        </div>
      </div>
    </div>
    
    <div class="history-fullscreen" v-if="activeTab === 'history'">
      <div class="history-section-full">
        <h2>历史记录</h2>
        
        <div class="search-section">
          <div class="search-row">
            <div class="search-field">
              <label>学科</label>
              <select v-model="searchSubject" class="search-select">
                <option value="">全部</option>
                <option v-for="subject in subjects" :key="subject.value" :value="subject.value">{{ subject.name }}</option>
              </select>
            </div>
            <div class="search-field">
              <label>难度</label>
              <select v-model="searchDifficulty" class="search-select">
                <option value="">全部</option>
                <option v-for="difficulty in difficulties" :key="difficulty.value" :value="difficulty.value">{{ difficulty.name }}</option>
              </select>
            </div>
            <div class="search-field">
              <label>题型</label>
              <select v-model="searchQuestionType" class="search-select">
                <option value="">全部</option>
                <option v-for="type in questionTypes" :key="type.value" :value="type.value">{{ type.name }}</option>
              </select>
            </div>
          </div>
          <div class="search-row">
            <div class="search-field full-width">
              <label>知识点</label>
              <input v-model="searchKnowledgePoint" type="text" class="search-input" placeholder="输入知识点关键词">
            </div>
            <div class="search-field">
              <label>&nbsp;</label>
              <button class="search-btn" @click="searchHistory">搜索</button>
            </div>
          </div>
        </div>
        
        <div v-if="historyLoading" class="loading">加载中...</div>
        <div v-else-if="history.length === 0" class="no-history">暂无历史记录</div>
        <div v-else>
          <div class="batch-actions">
            <button class="select-all-btn" @click="selectAll">
              {{ selectedHistoryItems.length === history.length ? '取消全选' : '全选' }}
            </button>
            <template v-if="selectedHistoryItems.length > 0">
              <button class="batch-download-btn" @click="batchDownload">
                下载Word ({{ selectedHistoryItems.length }})
              </button>
              <button class="batch-delete-btn" @click="batchDelete">
                批量删除 ({{ selectedHistoryItems.length }})
              </button>
            </template>
          </div>
          <div class="history-list-full">
            <div 
              v-for="item in history" 
              :key="item.id" 
              class="history-item-wrapper"
            >
              <div 
                class="history-item" 
                :class="{ 'selected': selectedHistoryItems.includes(item.id) }"
                @click="toggleItemSelection(item.id)"
              >
                <div class="history-checkbox" @click.stop>
                  <input type="checkbox" :id="'checkbox-' + item.id" v-model="selectedHistoryItems" :value="item.id">
                  <label :for="'checkbox-' + item.id"></label>
                </div>
                <div class="history-content">
                  <div class="history-header">
                    <span class="history-meta">{{ item.subject }} | {{ item.difficulty }} | {{ item.question_type }}</span>
                    <span class="history-date">{{ formatDate(item.created_at) }}</span>
                  </div>
                  <div class="history-knowledge">知识点：{{ item.knowledge_point || '无' }}</div>
                  <div class="history-question" v-html="renderLatex(item.question)"></div>
                  <div class="history-actions" @click.stop>
                    <button class="view-btn" @click="viewQuestion(item)">
                      {{ expandedQuestionId === item.id ? '收起详情' : '查看详情' }}
                    </button>
                    <button class="edit-btn" @click="editQuestionFromHistory(item)">修改问题</button>
                    <button class="delete-btn" @click="deleteQuestion(item.id)">删除</button>
                  </div>
                </div>
              </div>
              <div v-if="expandedQuestionId === item.id" class="question-detail">
                <div class="detail-section">
                  <h4>问题</h4>
                  <div v-html="renderLatex(item.question)"></div>
                </div>
                <div v-if="item.options && item.options.length > 0" class="detail-section">
                  <h4>选项</h4>
                  <div v-for="(option, index) in item.options" :key="index" class="detail-option" v-html="String.fromCharCode(65 + index) + '. ' + renderLatex(option)"></div>
                </div>
                <div class="detail-section">
                  <h4>答案</h4>
                  <div v-html="renderLatex(item.answer)"></div>
                </div>
                <div class="detail-section">
                  <h4>解析</h4>
                  <div v-html="renderLatex(item.explanation)"></div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <div class="main-layout" v-if="activeTab === 'edit'">
      <div class="left-panel">
        <div class="form-section">
          
          <div class="form-group">
            <label>选择题目来源</label>
            <div class="source-selector">
              <button 
                class="source-btn" 
                :class="{ active: questionSource === 'history' }"
                @click="questionSource = 'history'"
              >
                从历史记录选择
              </button>
              <button 
                class="source-btn" 
                :class="{ active: questionSource === 'upload' }"
                @click="questionSource = 'upload'"
              >
                手动上传
              </button>
            </div>
          </div>
          
          <div v-if="questionSource === 'history'" class="form-group">
            <label>选择历史题目</label>
            <select v-model="selectedQuestionId" :disabled="editLoading">
              <option value="">请选择题目</option>
              <option v-for="item in history" :key="item.id" :value="item.id">
                {{ item.subject }} - {{ item.difficulty }} - {{ formatDate(item.created_at) }}
              </option>
            </select>
          </div>
          
          <div v-if="questionSource === 'upload'" class="form-group">
            <label>上传题目</label>
            <textarea 
              v-model="uploadedQuestion"
              placeholder="请在此输入题目内容..."
              :disabled="editLoading"
              rows="6"
            ></textarea>
          </div>
          
          <div v-if="originalQuestion" class="form-group">
            <label>原始题目 <span v-if="editCount > 0" class="edit-count-badge">第 {{ editCount }} 次修改</span></label>
            <div class="original-question-card">
              <div class="question-section">
                <h4>题目</h4>
                <div class="question-content" v-html="renderLatex(typeof originalQuestion === 'object' ? (originalQuestion.question || originalQuestion) : originalQuestion)"></div>
              </div>
              
              <div v-if="typeof originalQuestion === 'object' && originalQuestion.options && originalQuestion.options.length > 0" class="question-section">
                <h4>选项</h4>
                <div class="options-list">
                  <div 
                    v-for="(option, index) in originalQuestion.options" 
                    :key="index"
                    class="option-item"
                  >
                    <span class="option-letter">{{ String.fromCharCode(65 + index) }}.</span>
                    <span v-html="renderLatex(cleanOption(option, index))"></span>
                  </div>
                </div>
              </div>
              
              <div v-if="typeof originalQuestion === 'object' && originalQuestion.answer" class="question-section">
                <h4>答案</h4>
                <div class="answer-content" v-html="renderLatex(originalQuestion.answer)"></div>
              </div>
              
              <div v-if="typeof originalQuestion === 'object' && originalQuestion.explanation" class="question-section">
                <h4>解析</h4>
                <div class="explanation-content" v-html="renderLatex(originalQuestion.explanation)"></div>
              </div>
            </div>
          </div>
          
          <div class="form-group">
            <label>修改需求</label>
            <textarea 
              v-model="editRequirement"
              placeholder="例如：改变题目类型（选择题→填空题）、变换知识点、改变应用场景等"
              :disabled="editLoading"
              rows="4"
            ></textarea>
          </div>
          
          <button 
            class="generate-btn" 
            @click="editQuestion"
            :disabled="(!originalQuestion && !uploadedQuestion) || !editRequirement || editLoading"
          >
            {{ editLoading ? '修改中...' : '修改问题' }}
          </button>
          
          <div v-if="editError" class="error-message">{{ editError }}</div>
        </div>
      </div>
      
      <div class="right-panel">
        <div v-if="editError" class="error-message">
          {{ editError }}
        </div>

        <div v-if="editedQuestion" class="result-section">
          <div class="result-header">
            <h2>修改结果</h2>
            <div class="result-header-right">
              <div class="download-buttons">
                <button class="download-btn txt-btn" @click="redoEdit">
                  🔄 重新修改
                </button>
                <button class="download-btn txt-btn" @click="downloadEditedQuestion">
                  📄 下载Word
                </button>
              </div>
            </div>
          </div>
          
          <div class="question-content">
            <div v-if="editedQuestion.knowledge_point" class="result-knowledge">知识点：{{ editedQuestion.knowledge_point }}</div>
            <div class="question-text" v-html="renderLatex(editedQuestion.question)"></div>
            <div v-if="editedQuestion.options && editedQuestion.options.length > 0" class="options">
              <div v-for="(option, index) in editedQuestion.options" :key="index" class="option" v-html="String.fromCharCode(65 + index) + '. ' + renderLatex(cleanOption(option, index))"></div>
            </div>
            <div class="answer-section">
              <h3>✅ 答案</h3>
              <p v-html="renderLatex(editedQuestion.answer)"></p>
            </div>
            <div class="explanation-section">
              <h3>💡 解析</h3>
              <p v-html="renderLatex(editedQuestion.explanation)"></p>
            </div>
          </div>
        </div>

        <div v-else class="placeholder-section">
          <div class="placeholder-content">
            <div class="placeholder-icon">✏️</div>
            <h3>等待修改问题</h3>
            <p>在左侧选择或上传题目，输入修改需求后点击"修改问题"</p>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showApiKeyModal" class="modal-overlay" @click.self="closeApiKeyModal">
      <div class="modal-content api-key-modal">
        <div class="modal-header">
          <h2>{{ isModifyingApiKey ? '修改 API Key' : '设置 API Key' }}</h2>
          <button class="close-btn" @click="closeApiKeyModal">&times;</button>
        </div>
        <div class="modal-body">
          <p class="api-key-hint">
            为了使用题目生成功能，您需要设置通义千问 API Key。<br>
            请访问 <a href="https://bailian.console.aliyun.com/cn-beijing#/home" target="_blank">阿里云百炼平台</a> 获取您的 API Key。
          </p>
          <div class="form-group">
            <label>API Key</label>
            <input 
              type="password" 
              v-model="apiKeyInput" 
              placeholder="请输入您的 API Key"
              class="api-key-input"
            />
          </div>
          <p v-if="apiKeyError" class="error-message">{{ apiKeyError }}</p>
          <p v-if="apiKeySuccess" class="success-message">{{ apiKeySuccess }}</p>
        </div>
        <div class="modal-footer">
          <button class="btn-cancel" @click="closeApiKeyModal">取消</button>
          <button class="btn-save" @click="saveApiKey" :disabled="apiKeyLoading">
            {{ apiKeyLoading ? '保存中...' : '保存' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'
import axios from 'axios'
import katex from 'katex'
import 'katex/dist/katex.min.css'
import { Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType } from 'docx'

const subjects = ref([])
const difficulties = ref([])
const questionTypes = ref([])
const selectedSubject = ref('')
const selectedDifficulty = ref('中等')
const selectedQuestionType = ref('选择题')
const knowledgePoint = ref('')
const additionalDescription = ref('')
const questionCount = ref(1)
const questionData = ref(null)
const currentQuestion = ref(null)
const currentQuestionIndex = ref(0)
const showAnswer = ref(false)
const showExplanation = ref(false)
const showEditedAnswer = ref(false)
const showEditedExplanation = ref(false)
const loading = ref(false)
const error = ref('')
const activeTab = ref('generate')
const showHistory = ref(false)
const fromHistory = ref(false)
const history = ref([])
const historyLoading = ref(false)
const expandedQuestionId = ref(null)
const searchSubject = ref('')
const searchDifficulty = ref('')
const searchQuestionType = ref('')
const searchKnowledgePoint = ref('')
const selectedHistoryItems = ref([])
const showUserInfo = ref(false)
const userInfo = ref({ phone: '', email: '' })

const showApiKeyModal = ref(false)
const isModifyingApiKey = ref(false)
const apiKeyInput = ref('')
const apiKeyError = ref('')
const apiKeySuccess = ref('')
const apiKeyLoading = ref(false)
const hasApiKey = ref(false)

const questionSource = ref('history')
const selectedQuestionId = ref('')
const uploadedQuestion = ref('')
const originalQuestion = ref(null)
const editRequirement = ref('')
const editLoading = ref(false)
const editError = ref('')
const editedQuestion = ref(null)
const editCount = ref(0)

const editQuestion = async () => {
  const questionToEdit = originalQuestion.value || uploadedQuestion.value
  if (!questionToEdit) {
    editError.value = '请先选择或上传题目'
    return
  }
  if (!editRequirement.value) {
    editError.value = '请输入修改需求'
    return
  }

  editLoading.value = true
  editError.value = ''
  editedQuestion.value = null

  const payload = {
    question: typeof questionToEdit === 'object' ? JSON.stringify(questionToEdit) : questionToEdit,
    requirement: editRequirement.value
  }

  if (typeof questionToEdit === 'object') {
    payload.subject = questionToEdit.subject
    payload.difficulty = questionToEdit.difficulty
    payload.question_type = questionToEdit.question_type
    payload.knowledge_point = questionToEdit.knowledge_point
  }

  try {
    const response = await api.post('/edit-question', payload)

    if (response.data.success) {
      try {
        let editedData = JSON.parse(response.data.data)
        if (Array.isArray(editedData) && editedData.length > 0) {
          editedQuestion.value = editedData[0]
        } else {
          editedQuestion.value = editedData
        }
      } catch (e) {
        editedQuestion.value = {
          question: response.data.data,
          answer: '请查看返回内容',
          explanation: 'AI修改后的内容'
        }
      }
    } else {
      let errorMessage = response.data.error || '修改问题失败'
      if (response.data.suggestion) {
        errorMessage += '\n\n建议：' + response.data.suggestion
      }
      editError.value = errorMessage
    }
  } catch (err) {
    editError.value = '网络错误，请检查后端服务是否启动'
    console.error('Error:', err)
  } finally {
    editLoading.value = false
  }
}

const downloadEditedQuestion = () => {
  if (!editedQuestion.value) {
    return
  }
  
  const subject = originalQuestion.value?.subject || '修改问题'
  const difficulty = originalQuestion.value?.difficulty || '中等'
  const questionType = originalQuestion.value?.question_type || '修改问题'
  const knowledge = originalQuestion.value?.knowledge_point || '修改问题'
  const filename = `${subject}_${difficulty}_${questionType}_${knowledge}_修改版`
  
  downloadAsDOCX(filename, [editedQuestion.value])
}

const editQuestionFromHistory = (question) => {
  activeTab.value = 'edit'
  questionSource.value = 'history'
  originalQuestion.value = question
  editedQuestion.value = null
  editError.value = ''
  editRequirement.value = ''
  editCount.value = 0
}

const editCurrentQuestion = () => {
  const questionToEdit = displayQuestion.value
  if (!questionToEdit) {
    return
  }
  activeTab.value = 'edit'
  questionSource.value = 'history'
  originalQuestion.value = questionToEdit
  editedQuestion.value = null
  editError.value = ''
  editRequirement.value = ''
  editCount.value = 0
}

const redoEdit = () => {
  if (!editedQuestion.value) {
    return
  }
  
  const newOriginal = {
    ...originalQuestion.value,
    ...editedQuestion.value,
    subject: originalQuestion.value?.subject,
    difficulty: originalQuestion.value?.difficulty,
    question_type: originalQuestion.value?.question_type,
    knowledge_point: originalQuestion.value?.knowledge_point
  }
  
  originalQuestion.value = newOriginal
  editedQuestion.value = null
  editError.value = ''
  editCount.value++
}

const displayQuestion = computed(() => {
  if (Array.isArray(questionData.value) && questionData.value.length > 0) {
    return questionData.value[currentQuestionIndex.value]
  }
  return questionData.value || currentQuestion.value
})

const prevQuestion = () => {
  if (currentQuestionIndex.value > 0) {
    currentQuestionIndex.value--
    showAnswer.value = false
    showExplanation.value = false
  }
}

const nextQuestion = () => {
  if (Array.isArray(questionData.value) && currentQuestionIndex.value < questionData.value.length - 1) {
    currentQuestionIndex.value++
    showAnswer.value = false
    showExplanation.value = false
  }
}

const toggleAnswer = () => {
  showAnswer.value = !showAnswer.value
}

const toggleExplanation = () => {
  showExplanation.value = !showExplanation.value
}

const api = axios.create({
  baseURL: 'http://10.102.206.232:8000/api',
  timeout: 120000
})

api.interceptors.request.use(config => {
  const token = localStorage.getItem('auth_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

api.interceptors.response.use(
  response => {
    return response
  },
  error => {
    console.error('API错误:', error)
    console.error('错误详情:', error.response)
    if (error.response?.status === 401) {
      localStorage.removeItem('auth_token')
      window.location.reload()
    }
    return Promise.reject(error)
  }
)

watch(activeTab, async (newTab) => {
  if (newTab === 'history' || newTab === 'edit') {
    showHistory.value = true
    await fetchHistory()
  } else {
    showHistory.value = false
  }
})

watch(questionSource, (newSource) => {
  originalQuestion.value = null
  editedQuestion.value = null
  editError.value = ''
  editRequirement.value = ''
  editCount.value = 0
  selectedQuestionId.value = ''
  uploadedQuestion.value = ''
})

watch(selectedQuestionId, (newId) => {
  if (newId) {
    const question = history.value.find(item => item.id == newId)
    if (question) {
      originalQuestion.value = question
      editedQuestion.value = null
      editError.value = ''
    }
  }
})

watch(selectedSubject, async (newSubject) => {
  if (newSubject) {
    await fetchQuestionTypes(newSubject)
    if (questionTypes.value.length > 0) {
      const hasCurrentType = questionTypes.value.some(t => t.value === selectedQuestionType.value)
      if (!hasCurrentType) {
        selectedQuestionType.value = questionTypes.value[0].value
      }
    }
  }
})

onMounted(async () => {
  await Promise.all([
    fetchSubjects(),
    fetchDifficulties(),
    fetchQuestionTypes()
  ])
  
  const userData = localStorage.getItem('user_info')
  if (userData) {
    userInfo.value = JSON.parse(userData)
  }
  
  await checkApiKey()
})

const checkApiKey = async () => {
  try {
    const response = await api.get('/api-key')
    hasApiKey.value = response.data.has_api_key
    if (!hasApiKey.value) {
      showApiKeyModal.value = true
    }
  } catch (err) {
    console.error('检查 API Key 失败:', err)
  }
}

const saveApiKey = async () => {
  if (!apiKeyInput.value.trim()) {
    apiKeyError.value = '请输入 API Key'
    return
  }
  
  apiKeyLoading.value = true
  apiKeyError.value = ''
  apiKeySuccess.value = ''
  
  try {
    const response = await api.post('/api-key', {
      api_key: apiKeyInput.value.trim()
    })
    
    if (response.data.success) {
      hasApiKey.value = true
      apiKeySuccess.value = 'API Key 保存成功！'
      setTimeout(() => {
        showApiKeyModal.value = false
        isModifyingApiKey.value = false
        apiKeyInput.value = ''
        apiKeySuccess.value = ''
      }, 1500)
    } else {
      apiKeyError.value = response.data.error || '保存失败，请重试'
    }
  } catch (err) {
    apiKeyError.value = '网络错误，请检查后端服务'
    console.error('保存 API Key 失败:', err)
  } finally {
    apiKeyLoading.value = false
  }
}

const openModifyApiKeyModal = () => {
  isModifyingApiKey.value = true
  apiKeyInput.value = ''
  apiKeyError.value = ''
  apiKeySuccess.value = ''
  showUserInfo.value = false
  showApiKeyModal.value = true
}

const closeApiKeyModal = () => {
  if (hasApiKey.value || isModifyingApiKey.value) {
    showApiKeyModal.value = false
    isModifyingApiKey.value = false
    apiKeyInput.value = ''
    apiKeyError.value = ''
    apiKeySuccess.value = ''
  } else {
    alert('请先设置 API Key 才能使用题目生成功能')
  }
}

const fetchSubjects = async () => {
  try {
    const response = await api.get('/subjects')
    subjects.value = response.data.data
    selectedSubject.value = '语文'
  } catch (err) {
    console.error('获取学科列表失败:', err)
    if (err.response) {
      error.value = `获取学科列表失败: ${err.response.status} - ${JSON.stringify(err.response.data)}`
    } else if (err.request) {
      error.value = `获取学科列表失败: 网络错误，无法连接到服务器`
    } else {
      error.value = `获取学科列表失败: ${err.message}`
    }
  }
}

const fetchDifficulties = async () => {
  try {
    const response = await api.get('/difficulties')
    difficulties.value = response.data.data
  } catch (err) {
    console.error('获取难度列表失败:', err)
    if (err.response) {
      error.value = `获取难度列表失败: ${err.response.status} - ${JSON.stringify(err.response.data)}`
    } else if (err.request) {
      error.value = `获取难度列表失败: 网络错误，无法连接到服务器`
    } else {
      error.value = `获取难度列表失败: ${err.message}`
    }
  }
}

const fetchQuestionTypes = async (subject = '') => {
  try {
    const params = subject ? { subject } : {}
    const response = await api.get('/question-types', { params })
    questionTypes.value = response.data.data
  } catch (err) {
    console.error('获取题型列表失败:', err)
    if (err.response) {
      error.value = `获取题型列表失败: ${err.response.status} - ${JSON.stringify(err.response.data)}`
    } else if (err.request) {
      error.value = `获取题型列表失败: 网络错误，无法连接到服务器`
    } else {
      error.value = `获取题型列表失败: ${err.message}`
    }
  }
}

const generateQuestion = async () => {
  if (!selectedSubject.value) {
    error.value = '请选择学科'
    return
  }

  const count = Math.max(1, Math.min(3, questionCount.value))
  loading.value = true
  error.value = ''
  questionData.value = null
  currentQuestionIndex.value = 0
  showHistory.value = false
  fromHistory.value = false
  activeTab.value = 'generate'

  try {
    const response = await api.post('/generate-question', {
      subject: selectedSubject.value,
      difficulty: selectedDifficulty.value,
      question_type: selectedQuestionType.value,
      knowledge_point: knowledgePoint.value,
      additional_description: additionalDescription.value,
      count: count
    })

    if (response.data.success) {
      try {
        let questionsData = JSON.parse(response.data.data)
        const generatedQuestions = []
        
        if (!Array.isArray(questionsData)) {
          questionsData = [questionsData]
        }
        
        for (const qData of questionsData) {
          qData.subject = selectedSubject.value
          qData.difficulty = selectedDifficulty.value
          qData.question_type = selectedQuestionType.value
          qData.knowledge_point = knowledgePoint.value
          qData.additional_description = additionalDescription.value
          generatedQuestions.push(qData)
        }
        
        if (generatedQuestions.length > 0) {
          questionData.value = generatedQuestions
          currentQuestion.value = generatedQuestions[0]
          showAnswer.value = false
          showExplanation.value = false
        }
      } catch (e) {
        const qData = {
          question: response.data.data,
          answer: '请查看返回内容',
          explanation: 'AI生成的原始内容',
          subject: selectedSubject.value,
          difficulty: selectedDifficulty.value,
          question_type: selectedQuestionType.value,
          knowledge_point: knowledgePoint.value,
          additional_description: additionalDescription.value
        }
        questionData.value = [qData]
        currentQuestion.value = qData
      }
    } else {
      let errorMessage = response.data.error || '生成问题失败'
      
      if (errorMessage.includes('API Key') || errorMessage.includes('api') || errorMessage.includes('401') || errorMessage.includes('403')) {
        errorMessage += '\n\n💡 提示：您的 API Key 可能已失效，请在个人信息中修改 API Key。'
      }
      
      if (response.data.suggestion) {
        errorMessage += '\n\n建议：' + response.data.suggestion
      }
      error.value = errorMessage
    }
  } catch (err) {
    let errorMessage = '网络错误，请检查后端服务是否启动'
    
    if (err.response) {
      errorMessage = `请求失败 (${err.response.status})`
      if (err.response.data?.detail) {
        errorMessage += `: ${err.response.data.detail}`
      }
      
      if (err.response.status === 401 || err.response.status === 403) {
        errorMessage += '\n\n💡 提示：您的 API Key 可能已失效，请在个人信息中修改 API Key。'
      }
    } else if (err.request) {
      errorMessage = '无法连接到服务器，请检查网络连接或后端服务是否启动'
    }
    
    error.value = errorMessage
    console.error('Error:', err)
  } finally {
    loading.value = false
  }
}

const toggleHistory = async () => {
  if (!showHistory.value && questionData.value) {
    currentQuestion.value = questionData.value
  }
  showHistory.value = !showHistory.value
  if (showHistory.value) {
    activeTab.value = 'history'
    questionData.value = null
    await fetchHistory()
  } else {
    activeTab.value = 'generate'
    questionData.value = currentQuestion.value
  }
}

const fetchHistory = async () => {
  historyLoading.value = true
  try {
    const response = await api.get('/history')
    history.value = response.data.data
  } catch (err) {
    console.error('获取历史记录失败:', err)
  } finally {
    historyLoading.value = false
  }
}

const searchHistory = async () => {
  historyLoading.value = true
  try {
    const params = {}
    if (searchSubject.value) params.subject = searchSubject.value
    if (searchDifficulty.value) params.difficulty = searchDifficulty.value
    if (searchQuestionType.value) params.question_type = searchQuestionType.value
    if (searchKnowledgePoint.value) params.knowledge_point = searchKnowledgePoint.value
    
    const response = await api.get('/history', { params })
    history.value = response.data.data
  } catch (err) {
    console.error('搜索历史记录失败:', err)
  } finally {
    historyLoading.value = false
  }
}

const viewQuestion = (item) => {
  if (expandedQuestionId.value === item.id) {
    expandedQuestionId.value = null
  } else {
    expandedQuestionId.value = item.id
  }
}

const backToHistory = () => {
  questionData.value = null
  fromHistory.value = false
  showHistory.value = true
  activeTab.value = 'history'
}

const deleteQuestion = async (questionId) => {
  if (!confirm('确定要删除这个问题吗？')) {
    return
  }
  
  try {
    await api.delete(`/history/${questionId}`)
    await fetchHistory()
  } catch (err) {
    console.error('删除问题失败:', err)
    alert('删除失败，请重试')
  }
}

const clearSelection = () => {
  selectedHistoryItems.value = []
}

const selectAll = () => {
  if (selectedHistoryItems.value.length === history.value.length) {
    selectedHistoryItems.value = []
  } else {
    selectedHistoryItems.value = history.value.map(item => item.id)
  }
}

const toggleItemSelection = (id) => {
  const index = selectedHistoryItems.value.indexOf(id)
  if (index > -1) {
    selectedHistoryItems.value.splice(index, 1)
  } else {
    selectedHistoryItems.value.push(id)
  }
}

const batchDownload = async () => {
  if (selectedHistoryItems.value.length === 0) {
    alert('请先选择要下载的问题')
    return
  }
  
  try {
    const selectedItems = history.value.filter(item => selectedHistoryItems.value.includes(item.id))
    const timestamp = new Date().toISOString().slice(0, 19).replace(/[:-]/g, '')
    const filename = `批量下载_${selectedItems.length}题_${timestamp}`
    
    await downloadAsDOCX(filename, selectedItems)
    alert(`成功下载 ${selectedItems.length} 个问题`)
  } catch (err) {
    console.error('批量下载失败:', err)
    alert('批量下载失败，请重试')
  }
}

const batchDelete = async () => {
  if (selectedHistoryItems.value.length === 0) {
    alert('请先选择要删除的问题')
    return
  }
  
  const deleteCount = selectedHistoryItems.value.length
  
  if (!confirm(`确定要删除选中的 ${deleteCount} 个问题吗？`)) {
    return
  }
  
  try {
    for (const itemId of selectedHistoryItems.value) {
      await api.delete(`/history/${itemId}`)
    }
    await fetchHistory()
    alert(`成功删除 ${deleteCount} 个问题`)
    selectedHistoryItems.value = []
  } catch (err) {
    console.error('批量删除失败:', err)
    alert('批量删除失败，请重试')
  }
}

const handleLogout = () => {
  localStorage.removeItem('auth_token')
  localStorage.removeItem('user_info')
  delete api.defaults.headers.common['Authorization']
  window.location.reload()
}

const latexToText = (text) => {
  if (!text) return ''
  
  let result = text
  
  // 转换常见的LaTeX符号为更易读的格式
  const replacements = [
    // 分数
    [/\\frac\{([^}]+)\}\{([^}]+)\}/g, '($1)/($2)'],
    // 上下标
    [/\^(\{[^}]+\}|[^{}])/g, '^$1'],
    [/_(\{[^}]+\}|[^{}])/g, '_$1'],
    // 希腊字母
    [/\\alpha/g, 'α'],
    [/\\beta/g, 'β'],
    [/\\gamma/g, 'γ'],
    [/\\delta/g, 'δ'],
    [/\\epsilon/g, 'ε'],
    [/\\theta/g, 'θ'],
    [/\\lambda/g, 'λ'],
    [/\\mu/g, 'μ'],
    [/\\pi/g, 'π'],
    [/\\sigma/g, 'σ'],
    [/\\phi/g, 'φ'],
    [/\\omega/g, 'ω'],
    [/\\Delta/g, 'Δ'],
    [/\\nabla/g, '∇'],
    // 数学符号
    [/\\infty/g, '∞'],
    [/\\sqrt\{([^}]+)\}/g, '√($1)'],
    [/\\le/g, '≤'],
    [/\\ge/g, '≥'],
    [/\\neq/g, '≠'],
    [/\\approx/g, '≈'],
    [/\\times/g, '×'],
    [/\\div/g, '÷'],
    [/\\pm/g, '±'],
    [/\\rightarrow/g, '→'],
    [/\\leftarrow/g, '←'],
    [/\\Rightarrow/g, '⇒'],
    [/\\Leftarrow/g, '⇐'],
    [/\\int/g, '∫'],
    [/\\sum/g, '∑'],
    [/\\prod/g, '∏'],
    [/\\partial/g, '∂'],
    [/\\cdot/g, '·'],
    // 处理括号
    [/\\left\(/g, '('],
    [/\\right\)/g, ')'],
    [/\\left\[/g, '['],
    [/\\right\]/g, ']'],
    [/\\left\{/g, '{'],
    [/\\right\}/g, '}'],
    // 去除LaTeX命令
    [/\\[a-zA-Z]+/g, ''],
    // 清理多余的括号
    [/\{([^}]*)\}/g, '$1'],
    // 清理多余的空格
    [/\s+/g, ' ']
  ]
  
  replacements.forEach(([pattern, replacement]) => {
    result = result.replace(pattern, replacement)
  })
  
  return result.trim()
}

const renderLatex = (text) => {
  if (!text) return ''
  
  const latexRegex = /\$\$([^$]+)\$\$/g
  let result = text.replace(latexRegex, (match, latex) => {
    try {
      return katex.renderToString(latex, {
        throwOnError: false,
        displayMode: true
      })
    } catch (e) {
      console.error('LaTeX渲染错误:', e)
      return match
    }
  })
  
  const inlineLatexRegex = /\$([^$]+)\$/g
  result = result.replace(inlineLatexRegex, (match, latex) => {
    try {
      return katex.renderToString(latex, {
        throwOnError: false,
        displayMode: false
      })
    } catch (e) {
      console.error('LaTeX渲染错误:', e)
      return match
    }
  })
  
  return result
}

const cleanOption = (option, index) => {
  if (!option) return ''
  const letter = String.fromCharCode(65 + index)
  const prefixRegex = new RegExp(`^\\s*${letter}\\.?\\s*`, 'i')
  return option.replace(prefixRegex, '').trim()
}

const downloadQuestion = () => {
  if (!questionData.value) {
    alert('没有可下载的问题')
    return
  }

  const questions = Array.isArray(questionData.value) ? questionData.value : [questionData.value]
  const subject = questions[0].subject || 'unknown'
  const difficulty = questions[0].difficulty || 'unknown'
  const questionType = questions[0].question_type || 'unknown'
  const knowledge = questions[0].knowledge_point || 'general'
  const filename = `${subject}_${difficulty}_${questionType}_${knowledge}_${questions.length}题`

  downloadAsDOCX(filename, questions)
}

const downloadAsDOCX = (filename, questions) => {
  const children = [
    new Paragraph({
      children: [
        new TextRun({
          text: '多学科问题生成系统',
          bold: true,
          size: 32,
          color: '2196F3'
        })
      ],
      spacing: { after: 400 },
      alignment: AlignmentType.CENTER
    }),
    new Paragraph({
      children: [
        new TextRun({
          text: `学科：${questions[0].subject}`,
          size: 24
        })
      ],
      spacing: { after: 200 }
    }),
    new Paragraph({
      children: [
        new TextRun({
          text: `难度：${questions[0].difficulty}`,
          size: 24
        })
      ],
      spacing: { after: 200 }
    }),
    new Paragraph({
      children: [
        new TextRun({
          text: `题型：${questions[0].question_type}`,
          size: 24
        })
      ],
      spacing: { after: 200 }
    })
  ]
  
  if (questions[0].knowledge_point) {
    children.push(new Paragraph({
      children: [
        new TextRun({
          text: `知识点：${questions[0].knowledge_point}`,
          size: 24
        })
      ],
      spacing: { after: 200 }
    }))
  }
  
  children.push(new Paragraph({
    children: [
      new TextRun({
        text: `生成时间：${new Date().toLocaleString()}`,
        size: 24
      })
    ],
    spacing: { after: 400 }
  }))
  
  children.push(new Paragraph({
    children: [
      new TextRun({
        text: '═'.repeat(50),
        color: '2196F3',
        bold: true
      })
    ],
    spacing: { after: 400 }
  }))
  
  questions.forEach((q, qIndex) => {
    children.push(new Paragraph({
      children: [
        new TextRun({
          text: `【第 ${qIndex + 1} 题】`,
          bold: true,
          size: 28,
          color: '2196F3'
        })
      ],
      spacing: { after: 200 }
    }))
    
    const questionText = latexToText(q.question)
    children.push(new Paragraph({
      children: [
        new TextRun({
          text: questionText,
          size: 24
        })
      ],
      spacing: { after: 400 }
    }))
    
    if (q.options && q.options.length > 0) {
      children.push(new Paragraph({
        children: [
          new TextRun({
            text: '【选项】',
            bold: true,
            size: 28,
            color: '2196F3'
          })
        ],
        spacing: { after: 200 }
      }))
      
      q.options.forEach((option, index) => {
        const optionText = latexToText(option)
        children.push(new Paragraph({
          children: [
            new TextRun({
              text: `${String.fromCharCode(65 + index)}. ${optionText}`,
              size: 24
            })
          ],
          spacing: { after: 200 },
          indent: { left: 720 }
        }))
      })
      
      children.push(new Paragraph({ spacing: { after: 400 } }))
    }
    
    children.push(new Paragraph({
      children: [
        new TextRun({
          text: '【答案】',
          bold: true,
          size: 28,
          color: '4CAF50'
        })
      ],
      spacing: { after: 200 }
    }))
    
    const answerText = latexToText(q.answer)
    children.push(new Paragraph({
      children: [
        new TextRun({
          text: answerText,
          size: 24
        })
      ],
      spacing: { after: 400 }
    }))
    
    children.push(new Paragraph({
      children: [
        new TextRun({
          text: '【解析】',
          bold: true,
          size: 28,
          color: 'FF9800'
        })
      ],
      spacing: { after: 200 }
    }))
    
    const explanationText = latexToText(q.explanation)
    children.push(new Paragraph({
      children: [
        new TextRun({
          text: explanationText,
          size: 24
        })
      ],
      spacing: { after: 400 }
    }))
    
    if (qIndex < questions.length - 1) {
      children.push(new Paragraph({
        children: [
          new TextRun({
            text: '─'.repeat(50),
            color: '9E9E9E'
          })
        ],
        spacing: { after: 400 }
      }))
    }
  })
  
  const doc = new Document({
    sections: [{
      properties: {},
      children: children
    }]
  })
  
  Packer.toBlob(doc).then(blob => {
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `${filename}.docx`
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
  })
}

const downloadAsJSON = (filename) => {
  const data = {
    subject: selectedSubject.value,
    difficulty: selectedDifficulty.value,
    question_type: selectedQuestionType.value,
    knowledge_point: knowledgePoint.value,
    generated_at: new Date().toISOString(),
    question: questionData.value.question,
    options: questionData.value.options || [],
    answer: questionData.value.answer,
    explanation: questionData.value.explanation
  }

  const content = JSON.stringify(data, null, 2)
  downloadFile(content, `${filename}.json`, 'application/json;charset=utf-8')
}

const downloadFile = (content, filename, mimeType) => {
  const blob = new Blob([content], { type: mimeType })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleString('zh-CN')
}
</script>

<style scoped>
.question-generator {
  background: linear-gradient(180deg, 
    #E3F2FD 0%, 
    #BBDEFB 25%, 
    #90CAF9 50%, 
    #64B5F6 75%, 
    #42A5F5 100%);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  padding: 20px;
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.8);
  height: 100vh;
  width: 100%;
  overflow: hidden;
  margin: 0;
  box-sizing: border-box;
  font-size: 18px;
  display: flex;
  flex-direction: column;
}

.main-layout {
  display: flex;
  gap: 40px;
  flex: 1;
  overflow: hidden;
  min-height: 0;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  padding-bottom: 15px;
  border-bottom: 2px solid #2196F3;
  flex-shrink: 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 15px;
}

.user-section {
  position: relative;
}

.avatar-container {
  position: relative;
}

.avatar {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #2196F3, #1976D2);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  box-shadow: 0 2px 8px rgba(33, 150, 243, 0.3);
  transition: transform 0.3s, box-shadow 0.3s;
  cursor: pointer;
}

.avatar:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(33, 150, 243, 0.4);
}

.avatar svg {
  width: 30px;
  height: 30px;
}

.avatar-icon {
  font-size: 22px;
  line-height: 1;
}

.user-info-popup {
  position: absolute;
  top: 60px;
  right: 0;
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  padding: 20px;
  min-width: 280px;
  z-index: 1000;
  animation: slideDown 0.3s ease-out;
}

.user-info-popup::before {
  content: '';
  position: absolute;
  top: -10px;
  left: 0;
  right: 0;
  height: 10px;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.user-info-item {
  display: flex;
  margin-bottom: 12px;
  padding-bottom: 12px;
  border-bottom: 1px solid #e0e0e0;
}

.user-info-item:last-child {
  margin-bottom: 0;
  padding-bottom: 0;
  border-bottom: none;
}

.user-info-item .label {
  font-weight: 600;
  color: #666;
  min-width: 60px;
  font-size: 15px;
}

.user-info-item .value {
  color: #333;
  flex: 1;
  font-size: 15px;
}

.user-info-item.api-key-status {
  display: flex;
  align-items: center;
}

.user-info-item.api-key-status .value.has-api-key {
  color: #4CAF50;
  font-weight: 600;
}

.user-info-item.api-key-status .value.no-api-key {
  color: #f44336;
  font-weight: 600;
}

.modify-api-key-btn {
  width: 100%;
  padding: 10px;
  background: linear-gradient(135deg, #2196F3, #1976D2);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  margin-top: 10px;
}

.modify-api-key-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(33, 150, 243, 0.4);
}

.logout-btn {
  width: 100%;
  padding: 10px;
  background: linear-gradient(135deg, #f44336, #d32f2f);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  margin-top: 10px;
}

.logout-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(244, 67, 54, 0.4);
}

.robot-icon {
  flex-shrink: 0;
  width: 50px;
  height: 50px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  line-height: 1;
}

.header h1 {
  margin: 0;
  text-align: left;
  color: #333;
  flex: 1;
  font-size: 20px;
}

.tabs {
  display: flex;
  gap: 0;
  margin-bottom: 15px;
  border-bottom: 2px solid #e0e0e0;
  flex-shrink: 0;
  justify-content: center;
}

.tab {
  padding: 12px 30px;
  cursor: pointer;
  font-size: 17px;
  font-weight: 600;
  color: #666;
  border-bottom: 3px solid transparent;
  transition: all 0.3s;
  position: relative;
  display: flex;
  align-items: center;
  gap: 8px;
}

.tab-icon {
  font-size: 20px;
  line-height: 1;
}

.tab:hover {
  color: #2196F3;
  background: rgba(33, 150, 243, 0.05);
}

.tab.active {
  color: #2196F3;
  border-bottom-color: #2196F3;
  background: rgba(33, 150, 243, 0.1);
}

.tab.active::after {
  content: '';
  position: absolute;
  bottom: -2px;
  left: 0;
  right: 0;
  height: 3px;
  background: #2196F3;
}

.left-panel {
  flex: 0 0 500px;
  min-width: 500px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  min-height: 0;
  background: rgba(255, 255, 255, 0.75);
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  height: 90%;
}

.right-panel {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 20px;
  overflow: hidden;
  min-height: 0;
  background: rgba(255, 255, 255, 0.75);
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  height: 90%;
}

.form-section {
  display: flex;
  flex-direction: column;
  gap: 15px;
  overflow-y: auto;
  flex: 1;
  min-height: 0;
}

.form-row {
  display: flex;
  gap: 15px;
}

.form-row .form-group {
  flex: 1;
}

.form-group {
  margin-bottom: 0;
  flex-shrink: 0;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
  color: #333;
  font-size: 16px;
}

.form-group select {
  width: 100%;
  padding: 12px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 8px;
  font-size: 16px;
  background: rgba(255, 255, 255, 0.9);
  cursor: pointer;
  transition: all 0.3s;
}

.form-group select:hover {
  border-color: #2196F3;
}

.form-group select:focus {
  outline: none;
  border-color: #2196F3;
  box-shadow: 0 0 0 3px rgba(33, 150, 243, 0.1);
}

.form-group select:disabled {
  background: rgba(240, 240, 240, 0.9);
  cursor: not-allowed;
}

.count-input {
  width: 100%;
  padding: 12px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 8px;
  font-size: 16px;
  background: rgba(255, 255, 255, 0.9);
  transition: all 0.3s;
  text-align: center;
}

.count-input:hover {
  border-color: #2196F3;
}

.count-input:focus {
  outline: none;
  border-color: #2196F3;
  box-shadow: 0 0 0 3px rgba(33, 150, 243, 0.1);
}

.count-input:disabled {
  background: rgba(240, 240, 240, 0.9);
  cursor: not-allowed;
}

.knowledge-input {
  width: 100%;
  padding: 12px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 8px;
  font-size: 16px;
  background: rgba(255, 255, 255, 0.9);
  transition: all 0.3s;
}

.knowledge-input:hover {
  border-color: #2196F3;
}

.knowledge-input:focus {
  outline: none;
  border-color: #2196F3;
  box-shadow: 0 0 0 3px rgba(33, 150, 243, 0.1);
}

.description-input {
  width: 100%;
  padding: 12px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 8px;
  font-size: 16px;
  background: rgba(255, 255, 255, 0.9);
  transition: all 0.3s;
  resize: vertical;
  min-height: 80px;
  font-family: inherit;
}

.description-input:hover {
  border-color: #2196F3;
}

.description-input:focus {
  outline: none;
  border-color: #2196F3;
  box-shadow: 0 0 0 3px rgba(33, 150, 243, 0.1);
}

.description-input:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.generate-btn-form {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 17px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
  margin-top: 10px;
}

.generate-btn-form:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
}

.generate-btn-form:active:not(:disabled) {
  transform: translateY(0);
}

.generate-btn-form:disabled {
  background: #cccccc;
  cursor: not-allowed;
  box-shadow: none;
}

.generate-btn {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 17px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
}

.generate-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
}

.generate-btn:active:not(:disabled) {
  transform: translateY(0);
}

.generate-btn:disabled {
  background: #cccccc;
  cursor: not-allowed;
  box-shadow: none;
}

.error-message {
  background: #ffebee;
  color: #c62828;
  padding: 18px;
  border-radius: 4px;
  margin-bottom: 20px;
  border-left: 4px solid #c62828;
  font-size: 16px;
}

.result-section {
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  padding: 40px 20px;
  border-radius: 12px;
  box-shadow: none;
  border: none;
  overflow-y: auto;
  width: 100%;
  height: 100%;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 20px;
}

.result-header h2 {
  color: #333;
  margin: 0;
  padding-bottom: 10px;
  border-bottom: 2px solid #4CAF50;
  font-size: 22px;
}

.result-header-right {
  display: flex;
  flex-direction: column;
  gap: 10px;
  align-items: flex-end;
}

.back-btn {
  padding: 10px 20px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
}

.back-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.5);
}

.question-nav {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 20px;
  margin-bottom: 25px;
  padding: 15px;
  background: rgba(255, 255, 255, 0.8);
  border-radius: 8px;
  border: 1px solid rgba(33, 150, 243, 0.2);
}

.nav-btn {
  padding: 10px 20px;
  background: linear-gradient(135deg, #2196F3, #1976D2);
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 2px 8px rgba(33, 150, 243, 0.3);
}

.nav-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(33, 150, 243, 0.5);
}

.nav-btn:active:not(:disabled) {
  transform: translateY(0);
}

.nav-btn:disabled {
  background: #cccccc;
  cursor: not-allowed;
  box-shadow: none;
}

.question-indicator {
  font-size: 16px;
  font-weight: 600;
  color: #333;
  min-width: 80px;
  text-align: center;
}

.result-header h2 {
  margin: 0;
  color: #333;
  font-size: 28px;
}

.download-buttons {
  display: flex;
  gap: 12px;
}

.download-btn {
  padding: 12px 24px;
  border: none;
  border-radius: 6px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  color: white;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.txt-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.txt-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.txt-btn:active {
  transform: translateY(0);
}

.json-btn {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.json-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(240, 147, 251, 0.4);
}

.json-btn:active {
  transform: translateY(0);
}

.placeholder-section {
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  padding: 40px 20px;
  border-radius: 12px;
  box-shadow: none;
  border: none;
  width: 100%;
  height: 100%;
}

.placeholder-content {
  text-align: center;
  color: #666;
  max-width: 400px;
}

.placeholder-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.placeholder-content h3 {
  font-size: 20px;
  margin-bottom: 12px;
  color: #333;
}

.placeholder-content p {
  font-size: 14px;
  color: #777;
  line-height: 1.6;
}

.question-content {
  line-height: 1.8;
  font-size: 16px;
}

.result-knowledge {
  color: #1976D2;
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 15px;
  padding: 8px 16px;
  background: linear-gradient(135deg, #E3F2FD 0%, #BBDEFB 100%);
  border-radius: 8px;
  display: inline-block;
  box-shadow: 0 2px 6px rgba(33, 150, 243, 0.15);
}

.question-text {
  font-size: 18px;
  font-weight: 600;
  color: #333;
  margin-bottom: 20px;
}

.options {
  margin: 20px 0;
}

.option {
  padding: 10px 15px;
  margin: 8px 0;
  background: #f9f9f9;
  border-radius: 4px;
  border-left: 3px solid #2196F3;
  font-size: 16px;
}

.toggle-buttons {
  display: flex;
  gap: 15px;
  margin: 25px 0;
  justify-content: center;
}

.toggle-btn {
  padding: 12px 30px;
  border: none;
  border-radius: 25px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.toggle-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
}

.toggle-btn:active {
  transform: translateY(0);
}

.answer-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.answer-btn:hover {
  background: linear-gradient(135deg, #5a6fd6 0%, #6a4190 100%);
}

.explanation-btn {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
}

.explanation-btn:hover {
  background: linear-gradient(135deg, #d884e2 0%, #dc4e60 100%);
}

.answer-section,
.explanation-section {
  margin-top: 25px;
  padding: 20px;
  background: linear-gradient(135deg, #e8f5e9 0%, #c8e6c9 100%);
  border-radius: 12px;
  border-left: 5px solid #4CAF50;
  animation: fadeIn 0.3s ease-in-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.answer-section h3,
.explanation-section h3 {
  color: #2e7d32;
  margin-bottom: 12px;
  font-size: 18px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.answer-section h3::before {
  content: '✅';
}

.explanation-section h3::before {
  content: '💡';
}

.answer-section p,
.explanation-section p {
  color: #333;
  font-size: 16px;
  margin: 0;
  line-height: 1.8;
}

.history-btn {
  width: 100%;
  padding: 14px;
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 17px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  margin-top: 10px;
  box-shadow: 0 4px 15px rgba(240, 147, 251, 0.4);
}

.history-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(240, 147, 251, 0.6);
}

.history-btn:active {
  transform: translateY(0);
}

.history-section {
  background: rgba(225, 245, 254, 0.95);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  border: 1px solid rgba(129, 212, 250, 0.5);
  overflow-y: auto;
  flex: 1;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.history-fullscreen {
  flex: 1;
  min-height: 0;
  overflow: hidden;
}

.history-section-full {
  background: rgba(255, 255, 255, 0.75);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  padding: 30px;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.8);
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
}

.history-section-full h2 {
  color: #333;
  margin-bottom: 25px;
  padding-bottom: 15px;
  border-bottom: 2px solid #2196F3;
  font-size: 28px;
}

.history-list-full {
  display: flex;
  flex-direction: column;
  gap: 15px;
  overflow-y: auto;
  flex: 1;
  min-height: 0;
}

.history-section h2 {
  color: #333;
  margin-bottom: 20px;
  padding-bottom: 10px;
  border-bottom: 2px solid #2196F3;
  font-size: 24px;
}

.search-section {
  background: rgba(255, 255, 255, 0.6);
  padding: 18px;
  border-radius: 8px;
  margin-bottom: 20px;
  border: 1px solid rgba(33, 150, 243, 0.2);
  flex-shrink: 0;
}

.search-row {
  display: flex;
  gap: 15px;
  margin-bottom: 15px;
}

.search-row:last-child {
  margin-bottom: 0;
}

.search-field {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.search-field.full-width {
  flex: 2;
}

.search-field label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
  color: #333;
  font-size: 15px;
}

.search-select,
.search-input {
  width: 100%;
  padding: 10px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 6px;
  font-size: 15px;
  background: rgba(255, 255, 255, 0.9);
  transition: all 0.3s;
}

.search-select:hover,
.search-input:hover {
  border-color: #2196F3;
}

.search-select:focus,
.search-input:focus {
  outline: none;
  border-color: #2196F3;
  box-shadow: 0 0 0 3px rgba(33, 150, 243, 0.1);
}

.search-btn {
  width: 100%;
  padding: 10px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.search-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
}

.search-btn:active {
  transform: translateY(0);
}

.loading {
  text-align: center;
  padding: 20px;
  color: #666;
  font-size: 16px;
}

.no-history {
  text-align: center;
  padding: 20px;
  color: #999;
  font-size: 16px;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
  overflow-y: auto;
  flex: 1;
  min-height: 0;
}

.batch-actions {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
  padding: 15px;
  background: linear-gradient(135deg, #E3F2FD 0%, #BBDEFB 100%);
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(33, 150, 243, 0.15);
  flex-shrink: 0;
}

.select-all-btn {
  padding: 12px 20px;
  background: linear-gradient(135deg, #2196F3 0%, #1976D2 100%);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 15px;
  font-weight: 600;
  transition: all 0.3s;
  box-shadow: 0 2px 6px rgba(33, 150, 243, 0.2);
}

.select-all-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(33, 150, 243, 0.3);
}

.batch-download-btn {
  flex: 1;
  padding: 12px 20px;
  background: linear-gradient(135deg, #4CAF50 0%, #45A049 100%);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 15px;
  font-weight: 600;
  transition: all 0.3s;
  box-shadow: 0 2px 6px rgba(76, 175, 80, 0.2);
}

.batch-download-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(76, 175, 80, 0.3);
}

.batch-delete-btn {
  flex: 1;
  padding: 12px 20px;
  background: linear-gradient(135deg, #f44336 0%, #d32f2f 100%);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 15px;
  font-weight: 600;
  transition: all 0.3s;
  box-shadow: 0 2px 6px rgba(244, 67, 54, 0.2);
}

.batch-delete-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(244, 67, 54, 0.3);
}

.cancel-select-btn {
  flex: 1;
  padding: 12px 20px;
  background: linear-gradient(135deg, #FF9800 0%, #F57C00 100%);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 15px;
  font-weight: 600;
  transition: all 0.3s;
  box-shadow: 0 2px 6px rgba(255, 152, 0, 0.2);
}

.cancel-select-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(255, 152, 0, 0.3);
}

.history-item {
  display: flex;
  background: rgba(255, 255, 255, 0.7);
  backdrop-filter: blur(5px);
  -webkit-backdrop-filter: blur(5px);
  padding: 15px;
  border-radius: 8px;
  border-left: 4px solid #2196F3;
  transition: all 0.3s;
  cursor: pointer;
}

.history-item:hover {
  background: rgba(255, 255, 255, 0.9);
  transform: translateX(5px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.history-item.selected {
  background: linear-gradient(135deg, #E8EAF6 0%, #C5CAE9 100%);
  border-left: 4px solid #1976D2;
  box-shadow: 0 4px 12px rgba(25, 118, 210, 0.2);
}

.history-item-wrapper {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.question-detail {
  background: linear-gradient(135deg, #ffffff 0%, #f5f7fa 100%);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  padding: 25px;
  border-radius: 12px;
  border: 1px solid rgba(76, 175, 80, 0.3);
  margin-top: 10px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
  animation: slideDown 0.3s ease-out;
}

@keyframes slideDown {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.detail-section {
  margin-bottom: 20px;
  padding: 15px;
  background: rgba(255, 255, 255, 0.8);
  border-radius: 8px;
  border-left: 3px solid #2196F3;
}

.detail-section:last-child {
  margin-bottom: 0;
}

.detail-section h4 {
  color: #1976D2;
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 12px;
  padding-bottom: 8px;
  border-bottom: 2px solid #E3F2FD;
  display: flex;
  align-items: center;
  gap: 8px;
}

.detail-section h4::before {
  content: '';
  width: 4px;
  height: 18px;
  background: linear-gradient(135deg, #2196F3 0%, #1976D2 100%);
  border-radius: 2px;
}

.detail-section > div:not(.detail-option) {
  font-size: 16px;
  line-height: 1.8;
  color: #333;
}

.detail-option {
  padding: 12px 16px;
  margin: 8px 0;
  background: linear-gradient(135deg, #E3F2FD 0%, #BBDEFB 100%);
  border-radius: 6px;
  font-size: 15px;
  color: #333;
  border-left: 3px solid #2196F3;
  transition: all 0.2s;
}

.detail-option:hover {
  background: linear-gradient(135deg, #BBDEFB 0%, #90CAF9 100%);
  transform: translateX(5px);
}

.history-checkbox {
  display: flex;
  align-items: center;
  margin-right: 12px;
}

.history-checkbox input[type="checkbox"] {
  width: 20px;
  height: 20px;
  cursor: pointer;
  accent-color: #2196F3;
}

.history-content {
  flex: 1;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.history-meta {
  font-weight: 600;
  color: #333;
  font-size: 16px;
}

.history-date {
  color: #666;
  font-size: 14px;
}

.history-knowledge {
  color: #1976D2;
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 10px;
  padding: 6px 12px;
  background: linear-gradient(135deg, #E3F2FD 0%, #BBDEFB 100%);
  border-radius: 6px;
  display: inline-block;
  box-shadow: 0 2px 4px rgba(33, 150, 243, 0.1);
}

.history-question {
  color: #555;
  margin-bottom: 10px;
  line-height: 1.6;
  font-size: 15px;
}

.history-actions {
  display: flex;
  gap: 8px;
}

.view-btn {
  padding: 6px 12px;
  background: #4CAF50;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 13px;
}

.view-btn:hover {
  background: #45a049;
}

.edit-btn {
  padding: 6px 12px;
  background: #2196F3;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 13px;
  transition: all 0.3s;
}

.edit-btn:hover {
  background: #1976D2;
  transform: translateY(-1px);
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.delete-btn {
  padding: 6px 12px;
  background: #f44336;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
}

.delete-btn:hover {
  background: #d32f2f;
}

.source-selector {
  display: flex;
  gap: 10px;
  margin-bottom: 15px;
}

.source-btn {
  flex: 1;
  padding: 12px 16px;
  background: linear-gradient(135deg, #f5f5f5 0%, #e0e0e0 100%);
  color: #333;
  border: 2px solid transparent;
  border-radius: 8px;
  cursor: pointer;
  font-size: 15px;
  font-weight: 600;
  transition: all 0.3s;
}

.source-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.source-btn.active {
  background: linear-gradient(135deg, #2196F3 0%, #1976D2 100%);
  color: white;
  border-color: #2196F3;
  box-shadow: 0 4px 12px rgba(33, 150, 243, 0.3);
}

.form-section textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 8px;
  font-size: 15px;
  font-family: inherit;
  resize: vertical;
  background: rgba(255, 255, 255, 0.9);
  transition: all 0.3s;
}

.form-section textarea:focus {
  outline: none;
  border-color: #2196F3;
  box-shadow: 0 0 0 3px rgba(33, 150, 243, 0.1);
}

.form-section textarea:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.original-question-card {
  background: rgba(255, 255, 255, 0.95);
  border-radius: 12px;
  padding: 20px;
  margin-top: 10px;
  border: 2px solid #e0e0e0;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.original-question-card .question-section {
  margin-bottom: 20px;
}

.original-question-card .question-section:last-child {
  margin-bottom: 0;
}

.original-question-card .question-section h4 {
  margin: 0 0 10px 0;
  font-size: 16px;
  font-weight: 600;
  color: #424242;
  display: flex;
  align-items: center;
  gap: 8px;
}

.original-question-card .question-section h4::before {
  content: '';
  display: inline-block;
  width: 4px;
  height: 18px;
  background: linear-gradient(135deg, #9C27B0 0%, #7B1FA2 100%);
  border-radius: 2px;
}

.original-question-card .question-content,
.original-question-card .answer-content,
.original-question-card .explanation-content {
  padding: 12px 16px;
  background: #fafafa;
  border-radius: 8px;
  line-height: 1.8;
  color: #424242;
}

.original-question-card .options-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.original-question-card .option-item {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 12px 16px;
  background: #fafafa;
  border-radius: 8px;
  border-left: 4px solid #2196F3;
  transition: all 0.3s;
}

.original-question-card .option-item:hover {
  background: #f0f8ff;
  transform: translateX(4px);
}

.original-question-card .option-letter {
  font-weight: 700;
  color: #2196F3;
  font-size: 16px;
  min-width: 24px;
}

.edit-count-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 4px 12px;
  background: linear-gradient(135deg, #FF9800 0%, #F57C00 100%);
  color: white;
  border-radius: 16px;
  font-size: 13px;
  font-weight: 600;
  margin-left: 10px;
  box-shadow: 0 2px 6px rgba(255, 152, 0, 0.3);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
    transform: scale(1);
  }
  50% {
    opacity: 0.8;
    transform: scale(1.05);
  }
}

@media (max-width: 1024px) {
  .main-layout {
    flex-direction: column;
  }

  .left-panel {
    flex: none;
    width: 100%;
    min-width: auto;
  }

  .right-panel {
    flex: none;
    width: 100%;
    min-width: auto;
  }
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 16px;
  width: 90%;
  max-width: 500px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  animation: modalFadeIn 0.3s ease;
}

@keyframes modalFadeIn {
  from {
    opacity: 0;
    transform: scale(0.9);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid #e0e0e0;
}

.modal-header h2 {
  margin: 0;
  font-size: 22px;
  color: #333;
}

.close-btn {
  background: none;
  border: none;
  font-size: 28px;
  cursor: pointer;
  color: #666;
  padding: 0;
  line-height: 1;
}

.close-btn:hover {
  color: #333;
}

.modal-body {
  padding: 24px;
}

.api-key-hint {
  color: #666;
  font-size: 14px;
  line-height: 1.8;
  margin-bottom: 20px;
  padding: 16px;
  background: #f5f5f5;
  border-radius: 8px;
}

.api-key-hint a {
  color: #2196F3;
  text-decoration: none;
}

.api-key-hint a:hover {
  text-decoration: underline;
}

.api-key-input {
  width: 100%;
  padding: 14px 16px;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 16px;
  transition: all 0.3s;
  box-sizing: border-box;
}

.api-key-input:focus {
  outline: none;
  border-color: #2196F3;
  box-shadow: 0 0 0 3px rgba(33, 150, 243, 0.1);
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid #e0e0e0;
}

.btn-cancel {
  padding: 12px 24px;
  background: #f5f5f5;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-cancel:hover {
  background: #e0e0e0;
}

.btn-save {
  padding: 12px 24px;
  background: linear-gradient(135deg, #2196F3 0%, #1976D2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 16px;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-save:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(33, 150, 243, 0.3);
}

.btn-save:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.error-message {
  color: #d32f2f;
  font-size: 14px;
  margin-top: 12px;
  padding: 10px;
  background: #ffebee;
  border-radius: 6px;
}

.success-message {
  color: #388e3c;
  font-size: 14px;
  margin-top: 12px;
  padding: 10px;
  background: #e8f5e9;
  border-radius: 6px;
}
</style>
