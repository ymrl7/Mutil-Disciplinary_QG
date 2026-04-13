#!/bin/bash

# 停止后端服务

echo "正在停止后端服务..."

if [ -f "backend.pid" ]; then
    BACKEND_PID=$(cat backend.pid)
    if kill -0 $BACKEND_PID 2>/dev/null; then
        kill $BACKEND_PID
        echo "[OK] 后端服务已停止"
    else
        echo "[警告] 后端服务未运行"
    fi
    rm -f backend.pid
else
    echo "[警告] 未找到PID文件"
fi

# 清理日志
if [ -f "backend.log" ]; then
    rm -f backend.log
fi

echo ""
echo "========================================"
echo "  服务已停止"
echo "========================================"
