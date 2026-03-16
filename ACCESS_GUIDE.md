# 代谢组学数据处理平台 - 访问指南

## 服务状态

✅ 后端服务运行中
- 端口：5001
- 状态：正常运行
- 进程ID：已启动

## 访问方式

### 方式1：命令行测试（推荐先使用此方式验证）

```bash
# 测试API健康状态
curl http://localhost:5001/api/health

# 测试数据预处理
curl -X POST http://localhost:5001/api/preprocess \
  -H "Content-Type: application/json" \
  -d '{"params":{"missingValue":"mean","normalization":"auto","filterThreshold":0.5,"transform":"none"},"fileName":"test_data.csv"}'

# 测试数据分析
curl -X POST http://localhost:5001/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"params":{"pca":true,"diff":true,"pvalue":0.05,"fc":2},"fileName":"test_data.csv"}'
```

### 方式2：Web界面访问

**注意**：如果您在沙箱环境中，请使用沙箱的预览功能。

访问URL：
```
http://localhost:5001/static/metabolomics.html
```

或者：
```
http://0.0.0.0:5001/static/metabolomics.html
```

## 故障排查

### 问题1：localhost 拒绝连接

**可能原因**：
1. 服务未启动
2. 端口被占用
3. 防火墙阻止

**解决方案**：

1. 检查服务是否运行：
```bash
ps aux | grep metabolomics_api.py
```

2. 检查端口是否监听：
```bash
lsof -i :5001
```

3. 如果服务未运行，重新启动：
```bash
cd /workspace/projects
nohup python3 backend/metabolomics_api.py > /tmp/metabolomics_api.log 2>&1 &
```

### 问题2：无法访问Web界面

**可能原因**：
1. 浏览器访问受限
2. 前端文件路径错误
3. 静态文件挂载失败

**解决方案**：

1. 检查前端文件是否存在：
```bash
ls -la canvas/metabolomics.html
```

2. 测试前端页面是否可访问：
```bash
curl -I http://localhost:5001/static/metabolomics.html
```

3. 如果返回404，检查后端代码中的静态文件挂载

### 问题3：API返回错误

**解决方案**：

查看日志文件：
```bash
tail -f /tmp/metabolomics_api.log
```

## 完整重启流程

如果遇到任何问题，请执行以下完整重启流程：

```bash
#!/bin/bash

# 1. 停止现有服务
pkill -f "python3 backend/metabolomics_api.py"
sleep 2

# 2. 确认服务已停止
lsof -i :5001

# 3. 重新启动服务
cd /workspace/projects
nohup python3 backend/metabolomics_api.py > /tmp/metabolomics_api.log 2>&1 &

# 4. 等待服务启动
sleep 3

# 5. 验证服务状态
curl http://localhost:5001/api/health

# 6. 测试API功能
curl -X POST http://localhost:5001/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"params":{"pca":true,"diff":true,"pvalue":0.05,"fc":2},"fileName":"test_data.csv"}'

echo "服务重启完成"
```

## 服务端口说明

- **5001端口**：代谢组学数据处理平台（Python FastAPI）
- **5000端口**：OpenClaw Gateway（不要使用此端口）

## 当前服务状态

后端服务运行在：
- 地址：0.0.0.0:5001
- 本地访问：http://localhost:5001
- Web界面：http://localhost:5001/static/metabolomics.html

## 快速验证

运行以下命令验证所有功能：

```bash
bash /tmp/final_test.sh
```

这将自动运行所有测试并显示结果。
