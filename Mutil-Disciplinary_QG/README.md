# 多学科问题生成系统

基于 Vue 3 + FastAPI + 通义千问/文心一言的多学科问题生成系统。

## 项目结构

```
Mutil-Disciplinary_QG/
├── backend/                 # 后端服务
│   ├── main.py             # FastAPI 主应用
│   ├── config.py           # 配置管理
│   ├── llm_service.py      # 大模型服务
│   ├── routes.py           # API 路由
│   ├── requirements.txt    # Python 依赖
│   └── .env.example        # 环境变量模板
└── frontend/               # 前端应用
    ├── src/
    │   ├── App.vue        # 根组件
    │   ├── main.js        # 入口文件
    │   ├── style.css      # 全局样式
    │   └── components/
    │       └── QuestionGenerator.vue  # 问题生成组件
    ├── index.html         # HTML 模板
    ├── package.json       # 项目配置
    └── vite.config.js     # Vite 配置
```

## 功能特性

- 支持多学科选择（数学、语文、英语、物理、化学、生物、历史、地理、政治）
- 支持多种难度级别（简单、中等、困难）
- 支持多种题型（选择题、填空题、简答题、计算题）
- 集成通义千问/文心一言大模型 API
- 响应式界面设计

## 快速开始

### 后端设置

1. 进入后端目录：
```bash
cd backend
```

2. 创建虚拟环境并激活：
```bash
python -m venv venv
venv\Scripts\activate
```

3. 安装依赖：
```bash
pip install -r requirements.txt
```

4. 配置环境变量：
```bash
copy .env.example .env
```

编辑 `.env` 文件，填入你的 API 密钥：
```
QWEN_API_KEY=your_qwen_api_key_here
```

或使用文心一言：
```
LLM_PROVIDER=wenxin
WENXIN_API_KEY=your_wenxin_api_key_here
WENXIN_SECRET_KEY=your_wenxin_secret_key_here
```

5. 启动后端服务：
```bash
python main.py
```

后端服务将在 `http://localhost:8000` 启动。

### 前端设置

1. 进入前端目录：
```bash
cd frontend
```

2. 安装依赖：
```bash
npm install
```

3. 启动开发服务器：
```bash
npm run dev
```

前端应用将在 `http://localhost:5173` 启动。

## API 文档

启动后端服务后，访问 `http://localhost:8000/docs` 查看 Swagger API 文档。

### 主要 API 端点

- `POST /api/generate-question` - 生成问题
- `GET /api/subjects` - 获取学科列表
- `GET /api/difficulties` - 获取难度列表
- `GET /api/question-types` - 获取题型列表

## 技术栈

### 后端
- FastAPI - 现代化的 Python Web 框架
- Pydantic - 数据验证
- httpx - 异步 HTTP 客户端
- 通义千问/文心一言 API - 大模型服务

### 前端
- Vue 3 - 渐进式 JavaScript 框架
- Vite - 下一代前端构建工具
- Axios - HTTP 客户端

## 开发说明

### 添加新的学科

在 `backend/routes.py` 中的 `get_subjects()` 函数中添加新的学科。

### 添加新的题型

在 `backend/routes.py` 中的 `get_question_types()` 函数中添加新的题型。

### 自定义大模型提示词

在 `backend/llm_service.py` 中的 `_build_prompt()` 方法中自定义提示词。

## 许可证

MIT
