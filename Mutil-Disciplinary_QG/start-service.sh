#!/bin/bash

# 多学科题目生成系统 - Linux/Mac启动脚本

echo "========================================"
echo "  多学科题目生成系统 - 服务启动"
echo "========================================"
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null
then
    echo "[错误] 未找到Python3，请先安装Python 3.8+"
    exit 1
fi
echo "[OK] Python已安装"
python3 --version

echo ""
echo "[1/4] 检查后端依赖..."
cd backend
if [ ! -d "venv" ]; then
    echo "[信息] 首次运行，正在创建虚拟环境..."
    python3 -m venv venv
fi
source venv/bin/activate
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

echo ""
echo "[2/4] 检查前端依赖..."
cd ../frontend
if [ ! -d "node_modules" ]; then
    echo "[信息] 首次运行，正在安装前端依赖..."
    npm install
fi

echo ""
echo "[3/4] 启动后端服务..."
cd ../backend
source venv/bin/activate
nohup python3 -m uvicorn routes:app --host 0.0.0.0 --port 8000 > ../backend.log 2>&1 &
BACKEND_PID=$!
echo "[OK] 后端服务已启动 (PID: $BACKEND_PID)"
echo $BACKEND_PID > ../backend.pid

echo ""
echo "[4/4] 等待后端启动..."
sleep 3

echo ""
echo "[OK] 后端服务已启动在 http://127.0.0.1:8000"
echo ""
echo "[启动] 前端服务..."
echo "[OK] 前端服务将启动在 http://127.0.0.1:5173"
echo ""
echo "========================================"
echo "  服务启动完成！"
echo ""
echo "  后端API: http://127.0.0.1:8000"
echo "  前端页面: http://127.0.0.1:5173"
echo ""
echo "  停止服务请运行: ./stop-service.sh"
echo "========================================"
echo ""

cd ../frontend
npm run dev
