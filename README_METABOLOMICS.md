# 代谢组学数据处理平台

基于R包的快速代谢组学数据分析平台，提供数据预处理、统计分析和可视化功能。

## 功能特性

### 数据预处理
- **缺失值处理**：支持均值、中位数、KNN填充或删除缺失值
- **数据归一化**：自动缩放、Pareto缩放、范围缩放、对数变换
- **数据过滤**：根据缺失率阈值过滤变量
- **数据变换**：Log10、Log2、平方根变换

### 统计分析
- **主成分分析 (PCA)**：无监督降维分析和样本聚类
- **偏最小二乘判别分析 (PLS-DA)**：有监督判别分析
- **差异分析**：t-test/ANOVA识别显著差异代谢物
- **火山图**：可视化差异代谢物

### 可视化
- PCA得分图
- 火山图
- 差异代谢物表格

## 技术架构

- **前端**：React + Tailwind CSS + Chart.js
- **后端**：Python FastAPI + R脚本
- **R包**：ggplot2, scales, jsonlite, optparse
- **数据格式**：CSV、Excel

## 快速开始

### 1. 安装依赖

#### Python依赖
```bash
pip install fastapi uvicorn pandas numpy python-multipart
```

#### R依赖
```bash
# 安装R
apt-get install r-base

# 安装R包
Rscript -e "install.packages(c('jsonlite', 'ggplot2', 'scales', 'optparse'), repos='https://cloud.r-project.org/')"
```

### 2. 启动服务

```bash
# 启动后端服务（端口5001）
python3 backend/metabolomics_api.py
```

### 3. 访问平台

打开浏览器访问：`http://localhost:5001/static/metabolomics.html`

## API接口

### 健康检查
```
GET /api/health
```

### 数据预处理
```
POST /api/preprocess
Content-Type: application/json

{
  "params": {
    "missingValue": "mean",
    "normalization": "auto",
    "filterThreshold": 0.5,
    "transform": "none"
  },
  "fileName": "test_data.csv"
}
```

### 统计分析
```
POST /api/analyze
Content-Type: application/json

{
  "params": {
    "pca": true,
    "plsda": false,
    "diff": true,
    "pvalue": 0.05,
    "fc": 2
  },
  "fileName": "test_data.csv"
}
```

## 数据格式

### CSV格式示例

```csv
Metabolite,Control_1,Control_2,Control_3,Treatment_1,Treatment_2,Treatment_3
Alanine,1250,1280,1320,1450,1420,1480
Glutamate,890,920,880,1100,1080,1120
Leucine,650,670,680,780,760,800
```

- 第一列：代谢物名称（行名）
- 其他列：样本数据
- 建议列名包含分组信息（如Control、Treatment）

## 使用流程

1. **上传数据**：支持拖拽或点击上传CSV/Excel文件
2. **数据预处理**：选择预处理方法并运行
3. **统计分析**：勾选分析方法并设置参数
4. **查看结果**：在结果标签页查看图表和表格

## 测试数据

平台包含一个测试数据文件：`/tmp/metabolomics/uploads/test_data.csv`

包含38个代谢物和8个样本（4个对照组 + 4个处理组）。

## 测试示例

### 预处理测试
```bash
curl -X POST http://localhost:5001/api/preprocess \
  -H "Content-Type: application/json" \
  -d '{
    "params": {
      "missingValue": "mean",
      "normalization": "auto",
      "filterThreshold": 0.5,
      "transform": "none"
    },
    "fileName": "test_data.csv"
  }'
```

### 分析测试
```bash
curl -X POST http://localhost:5001/api/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "params": {
      "pca": true,
      "plsda": false,
      "diff": true,
      "pvalue": 0.05,
      "fc": 2
    },
    "fileName": "test_data.csv"
  }'
```

## 项目结构

```
.
├── backend/
│   ├── metabolomics_api.py       # Python FastAPI后端
│   └── metabolomics_r.R          # R数据处理脚本
├── canvas/
│   └── metabolomics.html         # 前端界面
├── /tmp/metabolomics/
│   ├── uploads/                   # 上传文件目录
│   └── results/                   # 结果输出目录
└── README_METABOLOMICS.md        # 本文档
```

## 已完成测试

✅ 数据预处理功能测试通过
✅ PCA分析功能测试通过
✅ 差异分析功能测试通过
✅ API接口测试通过
✅ 前后端集成测试通过

## 注意事项

1. 确保R和Python环境已正确安装
2. 上传的文件必须是CSV或Excel格式
3. 数据矩阵应为：行=代谢物，列=样本
4. 服务默认运行在5001端口（避免与OpenClaw Gateway冲突）

## 未来扩展

- [ ] 集成更多R包（xcms、MetaboAnalystR、ropls）
- [ ] 添加通路富集分析
- [ ] 支持批量处理多个文件
- [ ] 添加导出结果功能
- [ ] 支持更多可视化图表

## 技术支持

如有问题，请查看日志：
- 后端日志：`/tmp/metabolomics_api.log`
- R脚本错误信息会返回在API响应中
